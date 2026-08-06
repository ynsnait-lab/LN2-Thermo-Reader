#!/usr/bin/env python3
"""Mini-framework de génération de schémas KiCad HIÉRARCHIQUES (V8).
Chaque feuille (Sheet) accumule symboles/fils/labels puis se sérialise en
.kicad_sch ; la racine référence les feuilles par des blocs (sheet).
La connectivité inter-feuilles passe par les labels GLOBAUX et les symboles
d'alimentation (GND/+3V3/+5V) — aucun pin hiérarchique nécessaire."""
import uuid

NS = uuid.UUID("a7e31856-0008-4e32-9000-1a2000000008")
ROOT = str(uuid.uuid5(NS, "root-sheet-v8"))
PROJECT = "LN2_Actuator_V8"


class Sheet:
    """Une feuille de schéma. name/file = nom et fichier ; page = numéro."""

    def __init__(self, name, filename, page, paper="A4", title="", comments=()):
        self.name = name
        self.filename = filename
        self.page = str(page)
        self.paper = paper
        self.title = title
        self.comments = comments
        self.uuid = str(uuid.uuid5(NS, f"sheetsym-{name}"))       # uuid du bloc (sheet) dans la racine
        self.file_uuid = str(uuid.uuid5(NS, f"sheetfile-{name}")) # uuid racine du fichier
        self.out = []

    # ---------- helpers uuid ----------
    def U(self, tag):
        return str(uuid.uuid5(NS, f"{self.name}-{tag}"))

    # ---------- primitives ----------
    def wire(self, x1, y1, x2, y2):
        self.out.append(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2}))\n'
                        f'    (stroke (width 0) (type default))\n'
                        f'    (uuid "{self.U(f"w-{x1}-{y1}-{x2}-{y2}")}")\n  )')

    def junction(self, x, y):
        self.out.append(f'  (junction (at {x} {y}) (diameter 0) (color 0 0 0 0)\n'
                        f'    (uuid "{self.U(f"j-{x}-{y}")}")\n  )')

    def no_connect(self, x, y):
        self.out.append(f'  (no_connect (at {x} {y}) (uuid "{self.U(f"nc-{x}-{y}")}"))')

    def glabel(self, name, x, y, angle):
        justify = "right" if angle == 180 else "left"
        self.out.append(f'''  (global_label "{name}" (shape bidirectional) (at {x} {y} {angle}) (fields_autoplaced yes)
    (effects (font (size 1.27 1.27)) (justify {justify}))
    (uuid "{self.U(f"gl-{name}-{x}-{y}")}")
    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
  )''')

    def text(self, s, x, y, size=1.5, bold=False):
        b = " (bold yes)" if bold else ""
        s_esc = s.replace('"', '\\"').replace("\n", "\\n")
        self.out.append(f'''  (text "{s_esc}" (exclude_from_sim no) (at {x} {y} 0)
    (effects (font (size {size} {size}){b}) (justify left bottom))
    (uuid "{self.U(f"t-{x}-{y}")}")
  )''')

    def line(self, x1, y1, x2, y2, width=0.2, style="default"):
        self.out.append(f'''  (polyline (pts (xy {x1} {y1}) (xy {x2} {y2}))
    (stroke (width {width}) (type {style}))
    (uuid "{self.U(f"pl-{x1}-{y1}-{x2}-{y2}")}")
  )''')

    def frame(self, x0, y0, x1, y1, label, size=1.6):
        """Cadre décoratif en tirets + titre en gras (organisation visuelle)."""
        for a, b, c, d in [(x0, y0, x1, y0), (x1, y0, x1, y1),
                           (x1, y1, x0, y1), (x0, y1, x0, y0)]:
            self.line(a, b, c, d, width=0.15, style="dash")
        self.text(label, x0 + 1.5, y0 - 1.0, size=size, bold=True)

    def arrow(self, x1, y1, x2, y2, width=0.3):
        """Flèche synoptique (racine) : trait + pointe."""
        self.line(x1, y1, x2, y2, width=width)
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        for da in (2.6, -2.6):
            self.line(x2, y2,
                      round(x2 - 2.0 * math.cos(ang + da), 3),
                      round(y2 - 2.0 * math.sin(ang + da), 3), width=width)

    def box(self, x0, y0, x1, y1, label, size=1.4, bold=True, width=0.3):
        """Boîte synoptique avec libellé centré (multi-lignes ok)."""
        for a, b, c, d in [(x0, y0, x1, y0), (x1, y0, x1, y1),
                           (x1, y1, x0, y1), (x0, y1, x0, y0)]:
            self.line(a, b, c, d, width=width)
        lines = label.split("\n")
        cy = (y0 + y1) / 2 + (len(lines) - 1) * size * 0.9 - size * 0.2
        for i, ln in enumerate(lines):
            cx = (x0 + x1) / 2 - len(ln) * size * 0.46
            self.text(ln, round(cx, 2), round(cy - (len(lines) - 1 - i) * size * 1.8, 2),
                      size=size, bold=bold)

    def symbol(self, lib_id, ref, value, x, y, props=None, extra_fields=None,
               hide_value=False, footprint=None, mirror=None, in_bom="yes",
               angle=0, dnp="no"):
        uid = self.U(f"sym-{ref}")
        fp = footprint or ""
        hv = " hide" if hide_value else ""
        fields = ""
        if extra_fields:
            for k, v in extra_fields.items():
                fields += f'''
    (property "{k}" "{v}" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))'''
        refpos = props.get("refpos", (x, y - 5.08)) if props else (x, y - 5.08)
        valpos = props.get("valpos", (x, y + 5.08)) if props else (x, y + 5.08)
        mir = f' (mirror {mirror})' if mirror else ''
        self.out.append(f'''  (symbol (lib_id "{lib_id}") (at {x} {y} {angle}){mir} (unit 1)
    (exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (dnp {dnp}) (fields_autoplaced no)
    (uuid "{uid}")
    (property "Reference" "{ref}" (at {refpos[0]} {refpos[1]} 0)
      (effects (font (size 1.27 1.27))))
    (property "Value" "{value}" (at {valpos[0]} {valpos[1]} 0)
      (effects (font (size 1.27 1.27)){hv}))
    (property "Footprint" "{fp}" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide)){fields}
    (instances
      (project "{PROJECT}"
        (path "/{ROOT}/{self.uuid}" (reference "{ref}") (unit 1))
      )
    )
  )''')

    def power(self, kind, ref, x, y):
        val = kind.split(":")[1]
        vy = y + 3.81 if val == "GND" else y - 3.556
        self.out.append(f'''  (symbol (lib_id "{kind}") (at {x} {y} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced no)
    (uuid "{self.U(f"pwr-{ref}")}")
    (property "Reference" "{ref}" (at {x} {vy + 2.54} 0)
      (effects (font (size 1.27 1.27)) hide))
    (property "Value" "{val}" (at {x} {vy} 0)
      (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
    (instances
      (project "{PROJECT}"
        (path "/{ROOT}/{self.uuid}" (reference "{ref}") (unit 1))
      )
    )
  )''')

    # ---------- sérialisation ----------
    def render(self, lib_symbols, date, rev, company, extra_comments=(), child=False):
        """child=True supprime le bloc (sheet_instances ...).

        NB : la V4, qui s'ouvre correctement dans KiCad, en porte un dans ses
        feuilles filles. Ce n'etait donc PAS la cause du probleme de hierarchie
        et l'option reste a False par defaut, pour coller a une configuration
        connue comme fonctionnelle.
        """
        comments = list(self.comments) + list(extra_comments)
        cblock = "\n".join(f'    (comment {i + 1} "{c}")' for i, c in enumerate(comments[:9]))
        return f'''(kicad_sch (version 20231120) (generator "claude_ln2")
  (uuid "{self.file_uuid}")
  (paper "{self.paper}")
  (title_block
    (title "{self.title}")
    (date "{date}")
    (rev "{rev}")
    (company "{company}")
{cblock}
  )
  (lib_symbols
{lib_symbols}
  )
{chr(10).join(self.out)}
{'' if child else f'  (sheet_instances{chr(10)}    (path "/" (page "{self.page}")){chr(10)}  ){chr(10)}'})
'''


class Off:
    """Proxy décalant toutes les coordonnées d'un bloc (dx, dy) — permet de
    transplanter du contenu validé sans retoucher chaque coordonnée."""

    def __init__(self, sheet, dx, dy):
        self.s, self.dx, self.dy = sheet, dx, dy

    def wire(self, x1, y1, x2, y2):
        self.s.wire(round(x1 + self.dx, 4), round(y1 + self.dy, 4),
                    round(x2 + self.dx, 4), round(y2 + self.dy, 4))

    def junction(self, x, y):
        self.s.junction(round(x + self.dx, 4), round(y + self.dy, 4))

    def no_connect(self, x, y):
        self.s.no_connect(round(x + self.dx, 4), round(y + self.dy, 4))

    def glabel(self, name, x, y, angle):
        self.s.glabel(name, round(x + self.dx, 4), round(y + self.dy, 4), angle)

    def text(self, t, x, y, size=1.5, bold=False):
        self.s.text(t, round(x + self.dx, 4), round(y + self.dy, 4), size, bold)

    def power(self, kind, ref, x, y):
        self.s.power(kind, ref, round(x + self.dx, 4), round(y + self.dy, 4))

    def symbol(self, lib_id, ref, value, x, y, props=None, **kw):
        if props:
            props = dict(props)
            for k in ("refpos", "valpos"):
                if k in props:
                    props[k] = (round(props[k][0] + self.dx, 4),
                                round(props[k][1] + self.dy, 4))
        self.s.symbol(lib_id, ref, value, round(x + self.dx, 4),
                      round(y + self.dy, 4), props=props, **kw)

    def frame(self, x0, y0, x1, y1, label, size=1.6):
        self.s.frame(round(x0 + self.dx, 4), round(y0 + self.dy, 4),
                     round(x1 + self.dx, 4), round(y1 + self.dy, 4), label, size)


def sheet_block(sheet, x, y, w, h):
    """Bloc (sheet) à insérer dans la feuille RACINE."""
    return f'''  (sheet (at {x} {y}) (size {w} {h}) (fields_autoplaced yes)
    (stroke (width 0.15) (type solid))
    (fill (color 255 255 255 0.0000))
    (uuid "{sheet.uuid}")
    (property "Sheetname" "{sheet.name}" (at {x} {y - 0.72} 0)
      (effects (font (size 1.27 1.27) (bold yes)) (justify left bottom)))
    (property "Sheetfile" "{sheet.filename}" (at {x} {y + h + 0.72} 0)
      (effects (font (size 1.0 1.0) (italic yes)) (justify left top)))
    (instances
      (project "{PROJECT}"
        (path "/{ROOT}" (page "{sheet.page}"))
      )
    )
  )'''


def render_root(root_uuid, paper, title, date, rev, company, comments,
                lib_symbols, body):
    cblock = "\n".join(f'    (comment {i + 1} "{c}")' for i, c in enumerate(comments[:9]))
    return f'''(kicad_sch (version 20231120) (generator "claude_ln2")
  (uuid "{root_uuid}")
  (paper "{paper}")
  (title_block
    (title "{title}")
    (date "{date}")
    (rev "{rev}")
    (company "{company}")
{cblock}
  )
  (lib_symbols
{lib_symbols}
  )
{body}
  (sheet_instances
    (path "/" (page "1"))
  )
)
'''
