#!/usr/bin/env python3
"""Draws the dot-display pictures in assets/dots (look "Instrument").

They are drawings of what each app does, not screenshots. Run from the site folder:

    python3 tools/dots.py
"""
import os

W, H = 78, 54
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "dots")

# 5 x 7 letters, one five-bit number per row.
FONT = {
    "A": "0E 11 11 1F 11 11 11", "B": "1E 11 11 1E 11 11 1E", "C": "0E 11 10 10 10 11 0E",
    "D": "1E 11 11 11 11 11 1E", "E": "1F 10 10 1E 10 10 1F", "F": "1F 10 10 1E 10 10 10",
    "G": "0E 11 10 17 11 11 0F", "H": "11 11 11 1F 11 11 11", "I": "0E 04 04 04 04 04 0E",
    "J": "07 02 02 02 02 12 0C", "K": "11 12 14 18 14 12 11", "L": "10 10 10 10 10 10 1F",
    "M": "11 1B 15 15 11 11 11", "N": "11 11 19 15 13 11 11", "O": "0E 11 11 11 11 11 0E",
    "P": "1E 11 11 1E 10 10 10", "Q": "0E 11 11 11 15 12 0D", "R": "1E 11 11 1E 14 12 11",
    "S": "0F 10 10 0E 01 01 1E", "T": "1F 04 04 04 04 04 04", "U": "11 11 11 11 11 11 0E",
    "V": "11 11 11 11 11 0A 04", "W": "11 11 11 15 15 1B 11", "X": "11 11 0A 04 0A 11 11",
    "Y": "11 11 0A 04 04 04 04", "Z": "1F 01 02 04 08 10 1F", "Ñ": "0E 00 11 19 15 13 11",
    "Б": "1F 10 10 1E 11 11 1E", "Г": "1F 10 10 10 10 10 10", "Д": "06 0A 0A 0A 0A 1F 11",
    "Ж": "15 15 0E 04 0E 15 15", "З": "0E 11 01 06 01 11 0E", "И": "11 11 13 15 19 11 11",
    "Й": "0A 04 11 13 15 19 11", "Л": "07 09 09 09 09 09 11", "П": "1F 11 11 11 11 11 11",
    "У": "11 11 11 0F 01 01 0E", "Ф": "04 0E 15 15 0E 04 04", "Ц": "12 12 12 12 12 1F 01",
    "Ч": "11 11 11 0F 01 01 01", "Ш": "15 15 15 15 15 15 1F", "Щ": "15 15 15 15 15 1F 01",
    "Ъ": "18 08 08 0E 09 09 0E", "Ы": "11 11 11 19 15 15 19", "Ь": "10 10 10 1E 11 11 1E",
    "Э": "0E 11 01 07 01 11 0E", "Ю": "12 15 15 1D 15 15 12", "Я": "0F 11 11 0F 05 09 11",
    "Ё": "0A 00 1F 10 1E 10 1F",
    "0": "0E 11 13 15 19 11 0E", "1": "04 0C 04 04 04 04 0E", "2": "0E 11 01 02 04 08 1F",
    "3": "1F 02 04 02 01 11 0E", "4": "02 06 0A 12 1F 02 02", "5": "1F 10 1E 01 01 11 0E",
    "6": "06 08 10 1E 11 11 0E", "7": "1F 01 02 04 08 08 08", "8": "0E 11 11 0E 11 11 0E",
    "9": "0E 11 11 0F 01 02 0C",
    " ": "00 00 00 00 00 00 00", ".": "00 00 00 00 00 0C 0C", ",": "00 00 00 00 0C 04 08",
    "!": "04 04 04 04 04 00 04", "?": "0E 11 01 02 04 00 04", ":": "00 0C 0C 00 0C 0C 00",
    "+": "00 04 04 1F 04 04 00", "-": "00 00 00 1F 00 00 00", "'": "0C 04 08 00 00 00 00",
    "×": "00 11 0A 04 0A 11 00", "✓": "00 01 01 02 12 0A 04",
}
for cyr, lat in zip("АВЕКМНОРСТХ", "ABEKMHOPCTX"):
    FONT[cyr] = FONT[lat]


class Display:
    """Dots in warm white (w), dim (d) and orange (o). W and O are solid plates of touching dots."""

    def __init__(self):
        self.dots = {}

    def put(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            if color is None:
                self.dots.pop((x, y), None)
            else:
                self.dots[(x, y)] = color

    def text(self, x, y, s, color="w"):
        for ch in s:
            rows = [int(v, 16) for v in FONT[ch].split()]
            for dy, row in enumerate(rows):
                for dx in range(5):
                    if row & (16 >> dx):
                        self.put(x + dx, y + dy, color)
            x += 6
        return x

    def inverse(self, x, y, s, color):
        """A filled plate with the letters left dark."""
        self.fill(x - 2, y - 2, 6 * len(s) + 3, 11, color)
        self.text(x, y, s, None)

    def fill(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, color)

    def box(self, x, y, w, h, color, dash=0):
        for i in range(w):
            if not dash or (i // dash) % 2 == 0:
                self.put(x + i, y, color)
                self.put(x + i, y + h - 1, color)
        for i in range(h):
            if not dash or (i // dash) % 2 == 0:
                self.put(x, y + i, color)
                self.put(x + w - 1, y + i, color)

    def ellipse(self, cx, cy, rx, ry, color, clip=H):
        for y in range(H):
            for x in range(W):
                if y < clip and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.put(x, y, color)

    def save(self, name, title):
        colors = {"w": ("#EDEBE4", .82), "d": ("#8B8A82", .82), "o": ("#FF5A14", .82), "O": ("#FF5A14", 1.04), "W": ("#EDEBE4", 1.04)}
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 %d %d" role="img">' % (W + 1, H + 1),
               "<title>%s</title>" % title,
               '<defs><pattern id="g" width="1" height="1" patternUnits="userSpaceOnUse" x="-.5" y="-.5">'
               '<circle cx=".5" cy=".5" r=".3" fill="#262723"/></pattern></defs>',
               '<rect x="-.5" y="-.5" width="%d" height="%d" fill="url(#g)"/>' % (W, H)]
        for key, (color, size) in colors.items():
            points = sorted((y, x) for (x, y), c in self.dots.items() if c == key)
            if points:
                path = "".join("M%d %dh.01" % (x, y) for y, x in points)
                out.append('<path d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" fill="none"/>' % (path, color, size))
        out.append("</svg>")
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")


WORDS = {
    "en": dict(meaning="WAITER", deck="ADD TO DECK", again="AGAIN", good="GOOD",
               inbox="INBOX", t1="REPORT 1.5H", t2="CALL MOM", t3="SLIDES 45M", b1="REPORT", miss="DIDN'T FIT 1",
               checks=["SIZE", "TILT", "LIGHT", "WALL"], ready="READY"),
    "ru": dict(meaning="ОФИЦИАНТ", deck="В КОЛОДУ", again="СНОВА", good="ЛЕГКО",
               inbox="ВХОДЯЩИЕ", t1="ОТЧЁТ 1.5Ч", t2="МАМЕ 15М", t3="СЛАЙДЫ", b1="ОТЧЁТ", miss="НЕ ВЛЕЗЛО 1",
               checks=["РАЗМЕР", "НАКЛОН", "СВЕТ", "ФОН"], ready="ГОТОВО"),
}


def center(s):
    return (W - 6 * len(s) + 1) // 2


def pliego(lang):
    t = WORDS[lang]
    d = Display()
    d.text(5, 6, "EL")
    d.inverse(24, 6, "CAMARERO", "O")
    d.text(5, 19, "ME CONOCE")
    d.text(5, 30, "DESDE HACE")
    d.text(5, 41, "AÑOS.")
    d.save("pliego-l-" + lang, "El camarero me conoce desde hace años")
    d = Display()
    d.text(5, 6, "CAMARERO", "o")
    for x in range(5, W - 5, 2):
        d.put(x, 17, "d")
    d.text(5, 22, t["meaning"])
    d.box(3, 35, W - 6, 13, "w")
    d.text(center(t["deck"]), 38, t["deck"])
    d.save("pliego-r-" + lang, t["meaning"].capitalize())


def minuto(lang):
    t = WORDS[lang]
    d = Display()
    d.text(5, 4, t["inbox"], "d")
    for i, (s, c) in enumerate([(t["t1"], "w"), (t["t2"], "o"), (t["t3"], "w")]):
        y = 17 + i * 12
        for (x, yy) in [(6, 0), (7, 0), (5, 1), (8, 1), (5, 2), (8, 2), (6, 3), (7, 3)]:
            d.put(x, y + 1 + yy, c)
        d.text(12, y, s, c)
    d.save("minuto-l-" + lang, t["inbox"].capitalize())
    d = Display()
    for hour, y in [("9", 3), ("10", 15), ("11", 27)]:
        d.text(4 if len(hour) == 2 else 10, y, hour, "d")
    d.fill(19, 3, 55, 11, "W")
    d.text(22, 5, t["b1"], None)
    d.box(19, 16, 55, 11, "o", 2)
    d.text(22, 18, t["t2"].split(" 15")[0], "o")
    # a meeting: hatched
    for y in range(29, 38):
        for x in range(19, 74):
            if (x + y) % 4 == 0:
                d.put(x, y, "d")
    d.box(19, 29, 55, 10, "d")
    d.text(center(t["miss"]), 44, t["miss"], "w")
    d.save("minuto-r-" + lang, t["miss"].capitalize())


def carnet(lang):
    t = WORDS[lang]
    d = Display()
    cx = 39
    d.ellipse(cx, 57, 19, 17, "d", 50)
    d.fill(cx - 4, 33, 9, 9, "d")
    d.ellipse(cx, 23, 10, 13, None)
    d.ellipse(cx, 23, 9, 12.2, "w")
    for x0, x1 in [(16, 22), (56, 62)]:
        for x in range(x0, x1):
            d.put(x, 11, "o")
            d.put(x, 36, "o")
    for (x, y, sx, sy) in [(13, 3, 1, 1), (65, 3, -1, 1), (13, 50, 1, -1), (65, 50, -1, -1)]:
        for i in range(7):
            d.put(x + i * sx, y, "w")
            d.put(x, y + i * sy, "w")
    d.save("carnet-l-" + lang, "ID photo")
    d = Display()
    for i, s in enumerate(t["checks"]):
        d.text(8, 3 + i * 9, s)
        d.text(W - 14, 3 + i * 9, "✓", "o")
    d.inverse(center(t["ready"]), 43, t["ready"], "O")
    d.save("carnet-r-" + lang, t["ready"].capitalize())


for lang in WORDS:
    pliego(lang)
    minuto(lang)
    carnet(lang)

