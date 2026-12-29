# -*- coding: ascii -*-
"""ohmpilot.py -- OHMPILOT_V1 (22.12.2026): ein Fronius Ohmpilot direkt ueber Modbus TCP, ohne Home Assistant (die Entities stehen in ohmpilot_ha.py).

Modbus   kleiner asyncio-Client: eine Verbindung, Zeitgrenzen, nur private Adressen.
Regler   die Zustandsmaschine (rein, ohne Netz und Uhr): darf geschrieben werden, und was.
Ohmpilot verbindet beide: ein Zyklus = lesen, pruefen, (vielleicht) Uhrzeit und Sollwert schreiben.

Nie zwei Regler: geschrieben wird nur mit Schalter an und nach RUHE_S reinem Lesen ohne fremde Hand. Vor jedem Schreiben wird der Sollwert
zurueckgelesen; steht dort etwas anderes als unser Wert, hoert der Regler sofort auf (auch keine 0) und beobachtet neu, nach jeder Sperre doppelt so lange.

Heizen erlauben und sperren (HEIZEN_ERLAUBT_V1, 28.12.2026) geht daneben und ohne Sollwert: Der Wechselrichter regelt weiter, gesperrt wird ueber die
Temperaturgrenze im Geraet (40445 Schalter, 40446 Grad mal 10). Die Grenze von vorher wird vor dem Schreiben dauerhaft gemerkt und beim Erlauben zurueckgestellt.
GEMESSEN am 28.12.2026: sie laesst sich setzen, der Wechselrichter schreibt sie nicht. ANNAHME: Werte unter 45 Grad nimmt es auch (sonst gilt der zweite Wert).

Fronius dokumentiert die Register nicht. BELEGT aus einem oeffentlichen Mitschnitt GEN24 <-> Ohmpilot (RS485, 2023): 40799..40808 in einem Rutsch
lesbar, Status 0 auch beim Heizen, der Wechselrichter schreibt den Sollwert alle 2 s (auch negativ), die Uhrzeit nur einmal je Stunde (5 Register).
ANNAHMEN, am Geraet zu messen: Modbus TCP verhaelt sich gleich; Sollwert und Uhrzeit sind zuruecklesbar; die Status-Woerter (aus der Solar API von
Fronius); wie viele Verbindungen es annimmt; was es ohne neuen Sollwert tut. Jede darf falsch sein: dann stellt der Regler nicht.
"""
import asyncio
import ipaddress
import re
import struct
import time

VERSION = 'OHMPILOT_V1'
PORT = 502
UNIT = 1

R_MODELL, R_NENN, R_MODUS, R_UHR, R_SOLL, R_STATUS, R_W, R_WH, R_TEMP = 40009, 40408, 40444, 40399, 40599, 40799, 40800, 40804, 40808

R_GRENZE = R_MODUS + 1   # [Schalter, Grad * 10]

VERBINDEN_S = 5.0
ANTWORT_S = 3.0
TAKT_S = 5.0            # beim Regeln
TAKT_BEOBACHTEN_S = 1.5   # Schalter an, vor dem Regeln: so dicht, dass eine laufende Uhr von einer geschriebenen zu unterscheiden ist
TAKT_LESEN_S = 30.0     # Schalter aus: kurz verbinden, lesen, trennen (das Geraet nimmt vielleicht nur eine Verbindung an)
RUHE_S = 90.0
RUHE_BLIND_S = 3700.0   # Sollwert nicht lesbar: laenger als eine Stunde, denn der Wechselrichter schreibt die Uhrzeit nur stuendlich
RUHE_MAX_S = RUHE_BLIND_S   # nach mehreren Sperren: auch wer nur stuendlich die Uhrzeit schreibt, faellt in der Ruhe auf
RUHE_LESUNGEN = 4
ABLAUF_S = 180.0
LUECKE_S = 15.0         # so lange gilt eine Unterbrechung als Aussetzer
FREI_W = 50.0
NACHLAUF_S = 30.0       # so lange darf die Leistung unserem Wert nachlaufen
STUMM_N = 3
SPERR_C = (20, 45)      # so tief geht die Temperaturgrenze zum Sperren; der zweite Wert nur, wenn das Geraet den ersten nicht nimmt und das Wasser waermer ist
SPERR_ABSTAND_K = 2.0
GRENZE_PAUSE_S = 600.0   # hat das Geraet die Grenze nicht genommen, so lange nicht noch einmal schreiben: wie viele Schreibvorgaenge sein Speicher vertraegt, ist nicht bekannt
GRENZE_WARTE_S = 0.5
GRENZE_OFFEN_S = 300.0  # so lange kann ein unbestaetigter Wert noch ankommen: der Merker bleibt, auch wenn noch die alte Grenze dasteht
NENN_BEREICH = (100, 20000)
STATUS = {0: 'In Betrieb', 1: 'H\u00e4lt die Mindesttemperatur', 2: 'Legionellenschutz', 3: 'Schwere St\u00f6rung', 4: 'St\u00f6rung', 5: 'Boost'}   # ANNAHME: wie Solar API
STATUS_EIGEN = (1, 2, 5)   # das Geraet heizt von sich aus

T_FREMD = 'Der Wechselrichter regelt noch (oder eine andere Steuerung). Trenne den Ohmpilot dort, dann geht es hier von selbst weiter, sp\u00e4testens nach gut einer Stunde.'
T_REST = 'Der Heizstab steht noch auf einem Wert von hier und lie\u00df sich noch nicht ausschalten. Es wird weiter versucht.'
T_AUS = '\u201eLeistung stellen\u201c ist aus. Es wird nur gelesen.'
T_WARTET = 'Pr\u00fcft gerade, ob noch jemand anders regelt. Das dauert etwa %d Minuten.'
T_SELBST = 'Der Ohmpilot heizt gerade von sich aus (zum Beispiel Boost oder Legionellenschutz). Danach geht es von selbst weiter.'
T_BLIND = 'Der Ohmpilot zeigt weder Sollwert noch Leistung. So l\u00e4sst sich nicht erkennen, ob noch jemand anders regelt, darum wird nicht gestellt.'
T_WEG = 'Der Ohmpilot ist nicht erreichbar.'
T_NEIN = 'Der Ohmpilot nimmt keine Vorgabe an (Code %s).'
T_GRENZE_LESEN = 'Die Temperaturgrenze im Ohmpiloten l\u00e4sst sich gerade nicht lesen.'
T_GRENZE_NEIN = 'Der Ohmpilot hat die Temperaturgrenze nicht angenommen.'
T_OHNE_FUEHLER = 'Der Ohmpilot meldet keine Temperatur. Ohne Temperaturf\u00fchler l\u00e4sst er sich nicht sperren.'
T_REGELT = 'Die Leistung wird von hier gestellt.'


class VerbindungsFehler(Exception):
    """art: form | nicht_privat | weg | belegt"""

    def __init__(self, art, text=''):
        super().__init__('%s %s' % (art, text))
        self.art = art


class ModbusFehler(Exception):
    """Das Geraet hat geantwortet, aber mit einem Fehlercode."""

    def __init__(self, code):
        super().__init__('Modbus-Fehlercode %s' % code)
        self.code = code


class Gesperrt(Exception):
    """Stellen ist gerade nicht erlaubt; der Text ist fuer den Menschen."""


# ---------------------------------------------------------------- Rahmen und Zahlen (rein)
def rahmen_lesen(tid, unit, adr, n):
    return struct.pack('>HHHBBHH', tid, 0, 6, unit, 3, adr, n)


def rahmen_schreiben(tid, unit, adr, regs):
    b = struct.pack('>%dH' % len(regs), *regs)
    return struct.pack('>HHHBBHHB', tid, 0, 7 + len(b), unit, 16, adr, len(regs), len(b)) + b


def antwort_pruefen(pdu, fc):
    """PDU ohne Unit -> Nutzdaten; ModbusFehler bei Fehlercode, ValueError bei Unsinn"""
    if len(pdu) >= 2 and pdu[0] == fc | 0x80:
        raise ModbusFehler(pdu[1])
    if len(pdu) < 2 or pdu[0] != fc:
        raise ValueError('Funktion')
    if fc == 3:
        if len(pdu) != 2 + pdu[1] or pdu[1] % 2:
            raise ValueError('Laenge')
        return list(struct.unpack('>%dH' % (pdu[1] // 2), pdu[2:]))
    if len(pdu) != 5:
        raise ValueError('Laenge')
    return struct.unpack('>HH', pdu[1:])


def zahl(regs, vz=False):   # hoechstes Wort zuerst
    return int.from_bytes(struct.pack('>%dH' % len(regs), *regs), 'big', signed=vz)


def worte(v, n):
    return list(struct.unpack('>%dH' % n, int(v).to_bytes(2 * n, 'big', signed=v < 0)))


def text(regs):
    b = struct.pack('>%dH' % len(regs), *regs).split(b'\0')[0]
    return ''.join(c for c in b.decode('latin-1') if c.isprintable()).strip()


def im_bereich(v, lo, hi):
    return v if v is not None and lo <= v <= hi else None


def status_text(code):
    return None if code is None else STATUS.get(code, 'Unbekannt (Code %d)' % code)


def adresse_teilen(s):
    """'host' oder 'host:port' -> (host, port); eine oeffentliche IP faellt sofort auf, ein Name erst beim Aufloesen"""
    s = str(s or '').strip()
    m = re.fullmatch(r'([A-Za-z0-9]([A-Za-z0-9_.-]{0,251}[A-Za-z0-9])?)(?::(\d{1,5}))?', s)
    if not m or not 1 <= int(m[3] or PORT) <= 65535:
        raise VerbindungsFehler('form')
    if re.fullmatch(r'[0-9.]+', m[1]):
        try:
            ip = ipaddress.IPv4Address(m[1])
        except ValueError:
            raise VerbindungsFehler('form') from None
        if not privat(ip):
            raise VerbindungsFehler('nicht_privat')
    return m[1], int(m[3] or PORT)


def privat(ip):
    ip = ipaddress.ip_address(ip)
    return ip.is_private and not (ip.is_unspecified or ip.is_multicast or ip.is_reserved)


# ---------------------------------------------------------------- Modbus TCP
class Modbus:
    """Eine Verbindung, eine Anfrage zur Zeit (der Aufrufer reiht). Jeder Abbruch schliesst sie: eine verspaetete Antwort trifft nie die naechste Frage."""

    def __init__(self, host, port=PORT, unit=UNIT):
        self.host, self.port, self.unit = host, port, unit
        self._r = self._w = None
        self._tid = 0
        self._sprach = False   # hat auf dieser Verbindung schon geantwortet

    @property
    def da(self):
        return self._w is not None

    async def verbinde(self):
        try:
            async with asyncio.timeout(VERBINDEN_S):
                try:
                    ziel = sorted({a[4][0] for a in await asyncio.get_running_loop().getaddrinfo(self.host, self.port, type=1)}, key=lambda x: ':' in x)
                except UnicodeError:   # kein moeglicher Name (leerer oder zu langer Teil)
                    raise VerbindungsFehler('form') from None
                except OSError:
                    raise VerbindungsFehler('weg', 'Name') from None
                if not ziel or not all(privat(x.split('%')[0]) for x in ziel):
                    raise VerbindungsFehler('nicht_privat')
                self._r, self._w = await asyncio.open_connection(ziel[0], self.port)
        except ConnectionRefusedError:
            raise VerbindungsFehler('belegt', 'abgewiesen') from None
        except (OSError, TimeoutError) as x:
            raise VerbindungsFehler('weg', type(x).__name__) from None
        self._sprach = False

    async def trenne(self):
        w, self._r, self._w = self._w, None, None
        if w is not None:
            w.close()
            try:
                async with asyncio.timeout(1):
                    await w.wait_closed()
            except (OSError, TimeoutError):
                pass

    async def _frage(self, rahmen, fc):
        if self._w is None:
            raise VerbindungsFehler('weg', 'getrennt')
        gut = False
        try:
            async with asyncio.timeout(ANTWORT_S):
                self._w.write(rahmen)
                await self._w.drain()
                k = await self._r.readexactly(7)
                tid, proto, n, unit = struct.unpack('>HHHB', k)
                if tid != self._tid or proto != 0 or unit != self.unit or not 3 <= n <= 254:
                    raise ValueError('Kopf')
                pdu = await self._r.readexactly(n - 1)
            try:
                erg = antwort_pruefen(pdu, fc)
            except ModbusFehler:
                gut = self._sprach = True
                raise
            gut = self._sprach = True
            return erg
        except (OSError, EOFError, TimeoutError, ValueError) as x:
            raise VerbindungsFehler('weg' if self._sprach else 'belegt', type(x).__name__) from None
        finally:
            if not gut:   # auch beim Abbruch der Aufgabe
                w, self._r, self._w = self._w, None, None
                w.close()

    def _naechste(self):
        self._tid = self._tid % 65535 + 1
        return self._tid

    async def lies(self, adr, n):
        regs = await self._frage(rahmen_lesen(self._naechste(), self.unit, adr, n), 3)
        if len(regs) != n:
            await self.trenne()
            raise VerbindungsFehler('weg', 'Laenge')
        return regs

    async def schreibe(self, adr, regs):
        if await self._frage(rahmen_schreiben(self._naechste(), self.unit, adr, regs), 16) != (adr, len(regs)):
            await self.trenne()
            raise VerbindungsFehler('weg', 'Echo')


def grenze_gleich(a, b):
    """[Schalter, Grad*10]: ist sie auf beiden Seiten aus, zaehlt die Zahl daneben nicht"""
    return a == b or bool(a and b) and not a[0] and not b[0]


def sperre_gueltig(s):
    """gespeicherter Merker {'alt': [Schalter, Grad*10], 'neu': ...} oder None"""
    if isinstance(s, dict) and all(isinstance(s.get(k), list) and len(s[k]) == 2 and all(type(x) is int and 0 <= x <= 65535 for x in s[k]) for k in ('alt', 'neu')):
        return {k: list(s[k]) for k in ('alt', 'neu')}
    return None


# ---------------------------------------------------------------- Regler (rein)
class Regler:
    """lage: beobachtet | fremd | selbst | blind | still | regelt. t ist eine laufende Uhr in Sekunden (monoton)."""

    def __init__(self, nenn_w, rest=()):
        self.nenn_w = int(nenn_w)
        self.rest = {int(x) for x in rest if int(x) > 0}   # Werte von uns ueber 0, von denen einer im Geraet stehen kann (auch von vor einem Absturz): genau die zaehlen
        # nicht als fremd und werden nach der Ruhe auch bei Schalter aus auf 0 gestellt. Leer erst, wenn dort 0 oder ein Wert steht, der nicht von uns ist
        self.null_ok = False       # wir haben seit dem Laden eine 0 bestaetigt bekommen
        self._starr = None         # (seit wann weder Sollwert noch Uhrzeit geschrieben wurde, Sollwert, Uhrzeit, wann gelesen)
        self.schalter = False
        self.erreichbar = None
        self.lage = 'beobachtet'
        self.wunsch, self.gesetzt_um = 0, None
        self.sperren = 0
        self.nein = None
        self.fremd_an = None   # woran die fremde Hand erkannt wurde
        self.luecke_seit = None
        self._vor = None
        self._gnade_bis = None
        self._regel_neu()
        self._ruhe_neu(None)

    # -- Hilfen
    def _regel_neu(self):
        self.geschrieben = None    # unser letzter bestaetigter Wert
        self._moeglich = set()     # was von uns dort stehen kann (eine Sendung ohne Antwort zaehlt mit)
        self._verlauf = []         # [(t, W)] fuer den Nachlauf der Leistung
        self._uhr_gesendet = []    # [(Uhrzeit, wann nach unserer laufenden Uhr)]: die letzte bestaetigte und was danach ohne Antwort blieb
        self._uhr_steht = False    # die Uhr im Geraet laeuft nicht von selbst: jede andere Uhrzeit ist geschrieben
        self._soll_da = None
        self._ohne = 0
        self._drueber_seit = None
        self._pause = False
        self.abgang = None

    def _ruhe_neu(self, t):
        self._still_seit, self._n, self._uhren = t, 0, []

    @property
    def marke(self):
        return bool(self.rest)

    @property
    def regelt(self):
        return self.lage == 'regelt'

    @property
    def darf(self):
        return bool(self.regelt and self.schalter and self.erreichbar and not self.abgang)

    @property
    def fremd(self):
        """True, False oder None (noch nicht bekannt)"""
        if not self.erreichbar or self.lage in ('beobachtet', 'blind'):
            return None
        return self.lage == 'fremd'

    def ruhe_s(self, blind=False):
        r = min(RUHE_S * 2 ** min(self.sperren, 10), RUHE_MAX_S)
        return max(r, RUHE_BLIND_S) if blind else r

    def klartext(self):
        if self.erreichbar is False:
            return T_WEG
        if self.lage == 'fremd':
            return T_FREMD
        if self.marke and not self.darf and (not self.schalter or self.nein is not None):
            return T_REST
        if not self.schalter:
            return T_AUS
        if self.lage in ('selbst', 'blind'):
            return T_SELBST if self.lage == 'selbst' else T_BLIND
        if self.nein is not None:
            return T_NEIN % self.nein
        if self.darf:
            return T_REGELT
        return T_WARTET % max(2, round(self.ruhe_s(bool(self._vor and self._vor['soll'] is None)) / 60 + 0.4))

    # -- Mensch und App
    def schalte(self, an, t):
        an = bool(an)
        if an == self.schalter:
            return
        self.schalter, self.sperren, self.nein, self.wunsch = an, 0, None, 0
        if self.regelt:
            self._weg('aus', t)
        else:
            if self.lage == 'still':
                self.lage = 'beobachtet'
            self._ruhe_neu(None)   # ab jetzt nur lesen

    def setze(self, w, t):
        if not self.darf:
            raise Gesperrt(self.klartext())
        self.wunsch, self.gesetzt_um = int(max(0, min(float(w), self.nenn_w))), t

    def faellig(self, t):
        """Ablauf: ohne neuen Befehl geht der Sollwert auf 0"""
        if self.wunsch and t - self.gesetzt_um >= ABLAUF_S:
            self.wunsch = 0
            return True
        return False

    # -- Uebergaenge
    def _weg(self, grund, t):
        """Loslassen: noch eine 0, wenn wir je etwas geschrieben haben; danach wieder beobachten"""
        self.wunsch = 0
        if self._moeglich:
            self.abgang = grund
        else:
            self._los(grund, t)

    def _los(self, grund, t):
        self._regel_neu()
        self.lage = 'selbst' if grund == 'selbst' else 'beobachtet'
        self._gnade_bis = t + NACHLAUF_S
        self._ruhe_neu(None)

    def _sperren(self, woran, t):
        if self.regelt:
            self.sperren += 1
            self._starr = None   # beim Regeln nicht mitgefuehrt
        self.wunsch, self.fremd_an = 0, woran
        if woran == 'Sollwert':   # sonst kann unser Wert noch dort stehen
            self.rest = set()
        self._regel_neu()
        self.lage = 'fremd'
        self._ruhe_neu(t)

    def abgelehnt(self, code, t):
        self.nein = code
        self.sperren += 1
        self.wunsch, self._vor = 0, None
        self._los('nein', t)

    def verloren(self, t):
        """kein Kontakt in diesem Zyklus"""
        if self.luecke_seit is None:
            self.luecke_seit = t
        if self.erreichbar is None or t - self.luecke_seit >= LUECKE_S:
            self.erreichbar = False
            self.wunsch = 0
        if not self.regelt:
            self._ruhe_neu(None)
            self._vor = None
            if self.lage == 'still':
                self.lage = 'beobachtet'

    # -- Lesen
    def lese(self, t, m):
        """m = {soll, uhr, w, status}, None = nicht lesbar"""
        luecke, self.luecke_seit, self.erreichbar = self.luecke_seit is not None, None, True
        if self.regelt:
            self._pruefe_regelnd(t, m, luecke)
        else:
            self._beobachte(t, m)
        self._vor = m

    def _uhr_fremd(self, t, uhr):
        """True, wenn jemand die Uhrzeit schreibt; eine Uhr, die im Geraet selbst laeuft, ist keine fremde Hand"""
        if uhr is None:
            return False
        U = self._uhren = (self._uhren + [(t, uhr)])[-120:]
        if len({c for _t, c in U}) == 1:
            return False
        if any(abs((c - U[0][1]) - (x - U[0][0])) > 2.0 for x, c in U):
            return True   # Sprung oder Stufen: geschrieben
        P = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(U, U[1:])]
        return len(P) >= 10 and sum(1 for dt, dc in P if dt >= 1.2 and dc == 0) > len(P) / 10.0

    def _beobachte(self, t, m):
        v, soll, w = self._vor, m['soll'], m['w']
        neu = None
        if soll is not None and soll not in self.rest:
            self.rest = set()   # 0 oder ein Wert, der nicht von uns ist
        s = self._starr
        if s is None or None in (soll, m['uhr']) or soll != s[1] or (m['uhr'] != s[2] and abs((m['uhr'] - s[2]) - (t - s[3])) > 2.0):
            s = (t,)   # jemand hat geschrieben, oder es ist nicht zu sehen
        self._starr = None if None in (soll, m['uhr']) else (s[0], soll, m['uhr'], t)
        uhr = self._uhr_fremd(t, m['uhr'])
        if v is not None and None not in (soll, v['soll']) and soll != v['soll']:
            neu = 'fremd', 'Sollwert'
        elif uhr:
            neu = 'fremd', 'Uhrzeit'
        elif soll and not self.rest:   # ein Sollwert, der nicht von uns ist, auch wenn gerade nichts fliesst (Speicher heiss)
            if self.schalter and self._starr and t - self._starr[0] >= RUHE_BLIND_S * 2 ** min(self.sperren, 5):
                self._uebernimm(soll)   # ein alter Wert, den niemand mehr pflegt: laenger als eine Stunde weder Sollwert noch Uhrzeit geschrieben
                return
            neu = 'fremd', 'Sollwert'
        elif soll is None and self.rest and w is not None and (w > max(self.rest) + max(300.0, 0.2 * max(self.rest)) or (v and v['w'] is not None and w > v['w'] + 300.0)):
            neu = 'fremd', 'Leistung'   # mehr, als unser Wert erklaert, oder es geht auf und ab
        elif w is not None and w > FREI_W and not self.rest:
            if self._gnade_bis is not None and t < self._gnade_bis:
                self._ruhe_neu(t)   # unser letzter Wert laeuft noch aus
                return
            if soll is not None:
                neu = 'selbst', None
            else:
                neu = ('selbst', None) if m['status'] in STATUS_EIGEN else ('fremd', 'Leistung')
        if neu is not None:
            if neu[0] == 'fremd':
                self._sperren(neu[1], t)
            else:
                self.lage = 'selbst'
                self._ruhe_neu(t)
            return
        if soll is None and w is None:
            self.lage = 'blind'
            self._ruhe_neu(None)
            return
        if self.lage == 'blind':
            self.lage = 'beobachtet'
        if self._still_seit is None:
            self._still_seit, self._n = t, 0
        self._n += 1
        if t - self._still_seit >= self.ruhe_s(soll is None) and self._n >= RUHE_LESUNGEN:
            if self.schalter:
                self._uebernimm(soll)
            elif self.rest:   # ausgeschaltet oder nach einem Absturz: unseren stehengebliebenen Wert abraeumen, dann wieder nur lesen
                self._uebernimm(soll)
                self._weg('rest', t)
            else:
                self.lage = 'still'

    def _uebernimm(self, soll):
        self._regel_neu()
        self._moeglich = self.rest | ({soll} if soll else set())   # was jetzt noch dort steht, ist beim naechsten Lesen keine fremde Hand
        self.lage, self.wunsch, self.nein = 'regelt', 0, None

    def _uhr_von_uns(self, t, uhr):
        """steht dort unsere Uhrzeit (oder, wenn die Uhr im Geraet laeuft, das, was daraus geworden ist)?"""
        if uhr is None or not self._uhr_gesendet:
            return True
        for u, um in self._uhr_gesendet:
            if uhr == u:
                self._uhr_steht = self._uhr_steht or t - um >= 2.5
                return True
        return not self._uhr_steht and any(-2 <= uhr - u <= t - um + 3 for u, um in self._uhr_gesendet)

    def _pruefe_regelnd(self, t, m, luecke):
        soll, w, uhr = m['soll'], m['w'], m['uhr']
        self._pause = False
        if not self._moeglich:   # noch nichts geschrieben: weiter wie beim Beobachten
            v = self._vor
            if v is not None and None not in (soll, v['soll']) and soll != v['soll']:
                self._sperren('Sollwert', t)
            return
        if soll is not None:
            if soll not in self._moeglich:
                if luecke and soll == 0:
                    self.rest = set()
                    self._los('neustart', t)   # nach einer Unterbrechung auf 0: das Geraet hat neu begonnen, keine fremde Hand
                else:
                    self._sperren('Sollwert', t)
                return
            self.geschrieben, self._moeglich, self._soll_da, self._ohne = soll, {soll}, True, 0
            self.rest = {soll} if soll > 0 else set()
        else:
            stumm = self._soll_da or (w is None and uhr is None) or luecke
            if stumm:   # bisher lesbar bzw. gar nichts mehr lesbar: nicht blind weiterstellen
                self._ohne += 1
                self._pause = True
                if self._ohne >= STUMM_N or luecke:
                    self._weg('stumm', t)
                    return
            else:
                self._ohne = 0
        if not self._uhr_von_uns(t, uhr):
            if luecke and soll == 0:
                self._los('neustart', t)   # auch seine Uhr hat neu begonnen
            else:
                self._sperren('Uhrzeit', t)
            return
        self._verlauf = [x for i, x in enumerate(self._verlauf) if t - x[0] <= NACHLAUF_S or i == len(self._verlauf) - 1]
        oben = max([x[1] for x in self._verlauf] + list(self._moeglich))
        if w is None or w <= max(FREI_W, oben + max(300.0, 0.2 * oben) if oben else FREI_W):
            self._drueber_seit = None
        elif self._drueber_seit is None:
            self._drueber_seit = t
        elif t - self._drueber_seit >= NACHLAUF_S:
            if soll is not None or m['status'] in STATUS_EIGEN:
                self._weg('selbst', t)
            else:
                self._sperren('Leistung', t)

    # -- Schreiben
    def auftrag(self):
        """-> W, die jetzt zu schreiben sind, oder None = nichts schreiben"""
        if not self.regelt or self.luecke_seit is not None:
            return None
        if self.abgang:
            return 0
        return None if self._pause or not self.schalter else self.wunsch

    def sparsam(self, t):
        """nur kurz verbinden: es wird nur gelesen, oder ein anderer regelt und braucht die Verbindung vielleicht selbst. Erst gegen Ende der Ruhe wieder dicht lesen."""
        if self.regelt:
            return False
        return not self.schalter or (self.lage == 'fremd' and (self._still_seit is None or t - self._still_seit < self.ruhe_s() / 2.0))

    def sende_uhr(self, uhr, t):
        if not self._uhr_gesendet and self._vor and self._vor['uhr'] is not None:
            self._uhr_gesendet = [(self._vor['uhr'], t)]   # kommt unsere nicht an, steht dort noch die alte
        self._uhr_gesendet = (self._uhr_gesendet + [(uhr, t)])[-10:]

    def sende(self, w):
        """unmittelbar vor dem Schreiben: ab jetzt kann w dort stehen"""
        self._moeglich = self._moeglich | {w}
        self.rest = self.rest | ({w} if w > 0 else set())

    def bestaetigt(self, t, w, uhr):
        self.geschrieben, self._moeglich, self._uhr_gesendet = w, {w}, [(uhr, t)]
        self._verlauf.append((t, w))
        if self._vor is not None and self._vor['soll'] is not None:
            self._vor = dict(self._vor, soll=w)   # unser eigener Wert ist keine fremde Hand
        self.rest, self.null_ok = ({w} if w > 0 else set()), self.null_ok or w == 0
        if self.abgang and w == 0:   # wer waehrend unseres Schreibens ausgeschaltet hat, bekommt danach noch seine 0
            self._los(self.abgang, t)


# ---------------------------------------------------------------- Geraet = Modbus + Regler
class Ohmpilot:
    """merker(liste) ist eine Coroutine, die dauerhaft ablegt, welche Werte von uns im Geraet stehen koennen (leer: keiner).
    sperre: None = Heizen erlaubt, sonst {'alt', 'neu'} (die Temperaturgrenze von vorher und unsere); sperre_merker(sperre) legt sie dauerhaft ab."""

    def __init__(self, adresse, nenn_w, rest=(), merker=None, uhr=time.monotonic, wand=time.time, sperre=None, sperre_merker=None):
        host, port = adresse_teilen(adresse)
        self.modbus = Modbus(host, port)
        self.regler = Regler(nenn_w, rest)
        self.uhr, self.wand = uhr, wand
        self.werte = {}
        self.fehler = None   # Art des letzten Verbindungsfehlers
        self.fehl_n = 0
        self._merker, self._gemerkt = merker, set(self.regler.rest)
        self._sperre, self._befehl = asyncio.Lock(), asyncio.Lock()
        self._block, self._uhr_worte = True, 4
        self._modus_um = None
        self._nein_n = 0
        self.sperre, self._sperre_merker = sperre_gueltig(sperre), sperre_merker
        self._offen_um = None     # seit wann ein Sperren unbestaetigt ist
        self.zurueck_ok = False   # wir selbst haben an diesem Geraet eine Grenze zurueckgestellt
        self._grenze_nein_um = None

    async def _les(self, adr, n, f=zahl):
        try:
            return f(await self.modbus.lies(adr, n))
        except ModbusFehler:
            return None

    async def messen(self):
        """ein Satz Werte; der Sollwert zuletzt, damit zwischen Lesen und Schreiben nichts liegt"""
        R = None
        if self._block:
            try:
                R = await self.modbus.lies(R_STATUS, 10)
            except ModbusFehler:
                self._block = False
        if R is not None:
            st, w, wh, temp = R[0], zahl(R[1:3]), zahl(R[5:9]), zahl(R[9:10], True)
        else:
            st, w = await self._les(R_STATUS, 1), await self._les(R_W, 2)
            wh, temp = await self._les(R_WH, 4), await self._les(R_TEMP, 1, lambda r: zahl(r, True))
        t = self.uhr()
        if self._modus_um is None or t - self._modus_um >= 60:
            self._modus_um = t
            self.werte['modus'] = await self._les(R_MODUS, 1)
            tm = await self._grenze_lesen()
            if self.sperre and tm is not None and tm != self.sperre['neu'] and not self._kommt_noch(tm):
                await self._sperre_merke(None)   # jemand hat sie von Hand gestellt, oder unser Schreiben kam nie an: es gilt, was dort steht
        uhr = await self._les(R_UHR, 4)
        soll = await self._les(R_SOLL, 2, lambda r: zahl(r, True))
        self.werte.update(status=st, w=im_bereich(w, 0, 50000), kwh=None if im_bereich(wh, 0, 10 ** 9) is None else wh / 1000.0,
                          temp_c=None if im_bereich(temp, -500, 1500) is None else temp / 10.0, uhr=uhr, soll=soll)
        return {k: self.werte[k] for k in ('soll', 'uhr', 'w', 'status')}

    async def _uhrzeit(self, u):
        try:
            await self.modbus.schreibe(R_UHR, worte(u, 4) + [0] * (self._uhr_worte - 4))
        except ModbusFehler:
            n = 9 - self._uhr_worte   # 4 oder 5: der Wechselrichter schreibt 5
            await self.modbus.schreibe(R_UHR, worte(u, 4) + [0] * (n - 4))
            self._uhr_worte = n

    async def _merke(self, werte):
        if werte != self._gemerkt:
            if self._merker is not None:
                await self._merker(sorted(werte))
            self._gemerkt = set(werte)

    async def _stellen(self):
        """Uhrzeit und Sollwert schreiben; was genau, entscheidet sich unmittelbar vor dem Senden"""
        r = self.regler
        u, um = int(self.wand()), self.uhr()
        r.sende_uhr(u, um)
        try:
            await self._uhrzeit(u)
        except ModbusFehler:
            if r.auftrag() != 0:   # eine 0 geht auch ohne Uhrzeit hinaus
                raise
        while True:   # inzwischen kann jemand ausgeschaltet oder neu gesetzt haben
            w = r.auftrag()
            if w is None:
                return
            if w == 0 or r.rest | {w} <= self._gemerkt:
                break
            await self._merke(r.rest | {w})   # vor dem Senden: nach einem Absturz erkennen wir ihn wieder
        r.sende(w)
        await self.modbus.schreibe(R_SOLL, worte(w, 2))
        r.bestaetigt(self.uhr(), w, u)

    async def zyklus(self):
        """verbinden, lesen, pruefen, schreiben. Wirft nur bei Abbruch der Aufgabe."""
        async with self._sperre:
            r = self.regler
            try:
                if not self.modbus.da:
                    await self.modbus.verbinde()
                r.faellig(self.uhr())
                m = await self.messen()
                r.lese(self.uhr(), m)
                if r.auftrag() is not None:
                    try:
                        await self._stellen()
                        self._nein_n = 0
                    except ModbusFehler as x:   # einmal "beschaeftigt" ist noch keine Ablehnung
                        self._nein_n += 1
                        if self._nein_n >= STUMM_N:
                            self._nein_n = 0
                            r.abgelehnt(x.code, self.uhr())
                if not r.rest:
                    await self._merke(set())
                self.fehler, self.fehl_n = None, 0
                if r.sparsam(self.uhr()):
                    await self.modbus.trenne()
            except VerbindungsFehler as x:
                self.fehler = x.art
                self.fehl_n += 1
                r.verloren(self.uhr())
                await self.modbus.trenne()

    def pause_s(self):
        r = self.regler
        an = r.schalter or r.regelt
        grund = TAKT_S if r.regelt else (TAKT_LESEN_S if r.sparsam(self.uhr()) else TAKT_BEOBACHTEN_S)
        if self.fehl_n:
            return min(max(grund, TAKT_S) * 2 ** min(self.fehl_n - 1, 10), 60.0 if an else 300.0)
        return grund

    async def stelle(self, w):
        """vom Menschen oder der App; Gesperrt mit Klartext, wenn der Wert nicht im Geraet angekommen ist"""
        r = self.regler
        async with self._befehl:   # einer nach dem andern: sonst gilt der Fehler des einen dem Wert des anderen
            r.setze(w, self.uhr())
            await self.zyklus()
            if r.darf and r.geschrieben == r.wunsch and r.luecke_seit is None:
                return
            r.wunsch = 0
            raise Gesperrt(T_WEG if self.fehler else (r.klartext() if not r.darf else 'Der Ohmpilot hat den Wert nicht angenommen.'))

    async def schalte(self, an):
        self.regler.schalte(an, self.uhr())
        if not an and self.regler.regelt:
            await self.zyklus()

    # -- Heizen erlauben und sperren (HEIZEN_ERLAUBT_V1)
    async def _sperre_merke(self, s):
        if s != self.sperre:
            if self._sperre_merker is not None:
                await self._sperre_merker(s)
            self.sperre = s

    async def _grenze_lesen(self):
        g = await self._les(R_GRENZE, 2, list)
        self.werte['grenze'] = g
        self.werte['tmax_c'] = g[1] / 10.0 if g and g[0] else None
        return g

    def _kommt_noch(self, da):
        return self._offen_um is not None and da == self.sperre['alt'] and self.uhr() - self._offen_um < GRENZE_OFFEN_S

    async def _grenze_stellen(self, g):
        """schreiben und zuruecklesen -> True; sonst steht in sperre['neu'], was jetzt wirklich dort steht"""
        self._offen_um = None if g == self.sperre['alt'] else self.uhr()
        try:
            await self.modbus.schreibe(R_GRENZE, g)
        except ModbusFehler:
            pass
        da = await self._grenze_lesen()
        for _ in range(2):
            if grenze_gleich(da, g):
                self._offen_um = None
                return True
            await asyncio.sleep(GRENZE_WARTE_S)
            da = await self._grenze_lesen()
        if da is not None and not grenze_gleich(da, g) and da != self.sperre['alt']:   # steht noch die alte da, kann unser Wert spaeter ankommen: er bleibt gemerkt
            await self._sperre_merke({'alt': self.sperre['alt'], 'neu': da})
        return grenze_gleich(da, g)

    async def _zurueck(self):
        if await self._grenze_stellen(self.sperre['alt']):
            self.zurueck_ok = True
            await self._sperre_merke(None)
            return True
        self._grenze_nein_um = self.uhr()
        return False

    async def erlaube(self, an):
        """Heizen erlauben (die Grenze von vorher) oder sperren; Gesperrt mit Klartext, wenn es nicht geklappt hat"""
        async with self._sperre:
            try:
                if not self.modbus.da:
                    await self.modbus.verbinde()
                await self._erlaube(an)
                if self.regler.sparsam(self.uhr()):
                    await self.modbus.trenne()
            except VerbindungsFehler as x:   # ob es ankam, zeigt das naechste Lesen
                self.fehler = x.art
                self._modus_um = None
                await self.modbus.trenne()
                raise Gesperrt(T_WEG) from None

    async def _erlaube(self, an):
        da = await self._grenze_lesen()
        if da is None:
            raise Gesperrt(T_GRENZE_LESEN)
        if self.sperre and da != self.sperre['neu'] and not (an and self._kommt_noch(da)):
            await self._sperre_merke(None)
        if an == (self.sperre is None):
            return
        if self._grenze_nein_um is not None and self.uhr() - self._grenze_nein_um < GRENZE_PAUSE_S:
            raise Gesperrt(T_GRENZE_NEIN)
        self._grenze_nein_um = None
        if an:
            if not await self._zurueck():
                raise Gesperrt(T_GRENZE_NEIN)
            return
        temp = im_bereich(await self._les(R_TEMP, 1, lambda r: zahl(r, True)), -500, 1500)
        if temp is None:
            raise Gesperrt(T_OHNE_FUEHLER)
        for i, c in enumerate(SPERR_C):
            if da[0] and da[1] <= c * 10 or i and temp / 10.0 < c + SPERR_ABSTAND_K:
                continue
            await self._sperre_merke({'alt': da, 'neu': [1, c * 10]})   # vor dem Schreiben: auch nach einem Absturz findet die Grenze zurueck
            if await self._grenze_stellen([1, c * 10]):
                return
        if self.sperre:
            await self._zurueck()
        self._grenze_nein_um = self.uhr()
        raise Gesperrt(T_GRENZE_NEIN)

    async def schliesse(self):
        """Entladen, Neustart: 0 schreiben, wenn wir der Regler sind, dann trennen"""
        self.regler.schalte(False, self.uhr())
        for _ in range(STUMM_N + 1):
            if self.regler.regelt:
                await self.zyklus()
        async with self._sperre:
            await self.modbus.trenne()


async def probe(adresse):
    """Einrichtung: nur lesen -> {modell, nenn_w, temp_c, w, status}; VerbindungsFehler (dazu art anders: ein anderes Geraet)"""
    o = Ohmpilot(adresse, 1)
    try:
        await o.modbus.verbinde()
        modell = await o._les(R_MODELL, 10, text)
        nenn = im_bereich(await o._les(R_NENN, 2), *NENN_BEREICH)
        await o.messen()
    finally:
        await o.modbus.trenne()
    W = o.werte
    if modell and 'ohmpilot' not in modell.lower() or not modell and nenn is None and (W['w'] is None or W['temp_c'] is None):
        raise VerbindungsFehler('anders')
    return {'modell': modell or None, 'nenn_w': nenn, 'temp_c': W['temp_c'], 'w': W['w'], 'status': W['status']}
