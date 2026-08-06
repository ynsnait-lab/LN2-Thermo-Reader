#!/usr/bin/env python3
"""Couche haut niveau au-dessus de schlib : place un symbole PUIS raccorde ses
broches en calculant leur position RÉELLE depuis la bibliothèque.

Motivation : en V4 chaque fil était écrit avec des coordonnées saisies à la
main ; la moindre faute de frappe crée un fil qui n'atteint pas la broche
(net cassé, invisible tant qu'on n'ouvre pas KiCad). Ici on lit
LN2_libs/LN2_Actuator.kicad_sym, on applique exactement la même
transformation que le validateur (validate_pcb.rot_screen), et le stub part
forcément du point de connexion, dans l'axe de la broche.

API :
    b = Builder(sheet)
    u = b.part("U3", "MCP73831", "MCP73831T-2ACI/OT", x, y, footprint=..., mpn=..., note=...)
    b.label(u, "4", "VCHG", 5)      # stub de 5 mm + label global
    b.gnd(u, "2", 4)                # stub + symbole GND
    b.rail(u, "1", "+5V", 4)        # stub + symbole d'alimentation
    b.nc(u, "6")                    # marqueur no-connect
"""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))
SYMLIB = os.path.join(PRJ, "LN2_libs", "LN2_Actuator.kicad_sym")

# ---------------------------------------------------------------------
# Lecture des broches de la bibliothèque projet
# ---------------------------------------------------------------------
_PIN_RE = re.compile(
    r'\(pin\s+(\S+)\s+\S+\s*\(at\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\)'
    r'\s*\(length\s+([\d.]+)\)', re.S)


def _load_lib():
    src = open(SYMLIB).read()
    out = {}
    for m in re.finditer(r'\n  \(symbol "([^"]+)"', src):
        name = m.group(1)
        i = m.start() + 3
        depth, j = 0, i
        while True:
            c = src[j]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        blk = src[i:j]
        pins = {}
        for p in _PIN_RE.finditer(blk):
            _kind, px, py, ang, ln = p.groups()
            num = re.search(r'\(number\s+"([^"]+)"', blk[p.end():p.end() + 220])
            if num:
                pins[num.group(1)] = (float(px), float(py), float(ang), float(ln))
        out[name] = pins
    return out


LIB = _load_lib()


def rot_screen(px, py, theta, mirror):
    """lib (y vers le haut) -> écran (y vers le bas).  Copie conforme de
    validate_pcb.rot_screen : générateur et validateur partagent la même
    convention, donc ce que l'on dessine est ce qui sera relu."""
    vy = -py
    if mirror == 'x':
        vy = py
    vx = px
    if mirror == 'y':
        vx = -px
    t = math.radians(theta)
    c, s = round(math.cos(t)), round(math.sin(t))
    return (vx * c + vy * s, -vx * s + vy * c)


class Part:
    """Instance placée : mémorise ce qu'il faut pour retrouver ses broches."""

    def __init__(self, ref, lib, x, y, angle, mirror):
        self.ref, self.lib = ref, lib
        self.x, self.y, self.angle, self.mirror = x, y, angle, mirror

    def pin(self, num):
        """Point de connexion (écran) de la broche `num`."""
        px, py, _ang, _ln = LIB[self.lib][num]
        dx, dy = rot_screen(px, py, self.angle, self.mirror)
        return (round(self.x + dx, 4), round(self.y + dy, 4))

    def out(self, num, dist):
        """Point situé à `dist` mm de la broche, dans l'axe, VERS L'EXTÉRIEUR
        (à l'opposé du corps du symbole)."""
        px, py, ang, _ln = LIB[self.lib][num]
        a = math.radians(ang + 180.0)
        qx, qy = px + dist * math.cos(a), py + dist * math.sin(a)
        dx, dy = rot_screen(qx, qy, self.angle, self.mirror)
        return (round(self.x + dx, 4), round(self.y + dy, 4))


class Builder:
    def __init__(self, sheet):
        self.s = sheet
        self._n = 0

    def _uid(self, pfx):
        self._n += 1
        return f"#{pfx}{self._n:03d}"

    # ---------------- placement ----------------
    def part(self, ref, lib, value, x, y, footprint="", mpn=None, note=None,
             angle=0, mirror=None, refdx=0.0, refdy=-6.5, valdx=0.0, valdy=6.5,
             hide_value=False, in_bom="yes"):
        extra = {}
        if mpn:
            extra["MPN"] = mpn
        if note:
            extra["Note_Montage"] = note
        self.s.symbol(f"LN2_Actuator:{lib}", ref, value, x, y,
                      props={"refpos": (round(x + refdx, 3), round(y + refdy, 3)),
                             "valpos": (round(x + valdx, 3), round(y + valdy, 3))},
                      footprint=footprint, extra_fields=extra or None,
                      angle=angle, mirror=mirror, hide_value=hide_value,
                      in_bom=in_bom)
        return Part(ref, lib, x, y, angle, mirror)

    # ---------------- raccordements ----------------
    def label(self, part, pin, net, dist=5.08):
        """Stub dans l'axe de la broche + label global orienté correctement."""
        a = part.pin(pin)
        b = part.out(pin, dist)
        if a != b:
            self.s.wire(a[0], a[1], b[0], b[1])
        ang = 0 if b[0] >= a[0] else 180
        if abs(b[0] - a[0]) < 0.01:          # broche verticale
            ang = 90 if b[1] < a[1] else 270
        self.s.glabel(net, b[0], b[1], ang)
        return b

    def gnd(self, part, pin, dist=3.81):
        b = self._stub(part, pin, dist)
        self.s.power("LN2_power:GND", self._uid("PWR"), b[0], b[1])
        return b

    def rail(self, part, pin, rail, dist=3.81):
        b = self._stub(part, pin, dist)
        self.s.power(f"LN2_power:{rail}", self._uid("PWR"), b[0], b[1])
        return b

    def _stub(self, part, pin, dist):
        a = part.pin(pin)
        b = part.out(pin, dist)
        if a != b:
            self.s.wire(a[0], a[1], b[0], b[1])
        return b

    def nc(self, part, *pins):
        for p in pins:
            x, y = part.pin(p)
            self.s.no_connect(x, y)

    def flag(self, x, y, net=None, rail=None):
        """PWR_FLAG isolé + label/rail : déclare le net comme alimenté (ERC)."""
        self.s.power("LN2_power:PWR_FLAG", self._uid("FLG"), x, y)
        self.s.wire(x, y, x, y + 3.81)
        if rail:
            self.s.power(f"LN2_power:{rail}", self._uid("PWR"), x, y + 3.81)
        else:
            self.s.glabel(net, x, y + 3.81, 0)

    def gnd_flag(self, x, y):
        """PWR_FLAG sur GND (obligatoire : GND ne vient d'aucune sortie)."""
        self.s.power("LN2_power:PWR_FLAG", self._uid("FLG"), x, y)
        self.s.wire(x, y, x, y + 3.81)
        self.s.power("LN2_power:GND", self._uid("PWR"), x, y + 3.81)

    # ---------------- réseaux 2 broches en série ----------------
    def series(self, p_from, pin_from, p_to, pin_to):
        """Relie deux broches alignées (H ou V) par un fil direct."""
        a, b = p_from.pin(pin_from), p_to.pin(pin_to)
        self.s.wire(a[0], a[1], b[0], b[1])
