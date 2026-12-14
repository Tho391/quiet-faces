"""Build static dial layers at design resolution. No runtime geometry generation."""

from math import sin, cos, pi, radians
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

out = Path("app/src/main/res/drawable-nodpi")


def font(size, family="normal"):
    file = {
        "serif": "Georgia",
        "mono": "Courier New Bold",
        "bold": "Arial Bold",
        "compact": "Arial Narrow Bold",
    }.get(family, "Arial")
    return ImageFont.truetype(
        "/System/Library/Fonts/Supplemental/" + file + ".ttf", size
    )


def polar(r, a, x=225, y=225):
    return x + r * sin(radians(a)), y - r * cos(radians(a))


class ScaledDraw:
    """Draw at higher resolution using coordinates from the 450-pixel design."""
    def __init__(self, image, scale):
        self.draw = ImageDraw.Draw(image)
        self.scale = scale

    def _coords(self, value):
        if isinstance(value, (tuple, list)):
            return [self._coords(v) for v in value]
        return value * self.scale

    def __getattr__(self, name):
        target = getattr(self.draw, name)
        def render(coords, *args, **kwargs):
            if "width" in kwargs:
                kwargs["width"] *= self.scale
            if name in ("line", "arc") and len(args) >= 2 and isinstance(args[1], int):
                args = (args[0], args[1] * self.scale, *args[2:])
            if "font" in kwargs:
                original = kwargs["font"]
                kwargs["font"] = ImageFont.truetype(original.path, original.size * self.scale)
            return target(self._coords(coords), *args, **kwargs)
        return render


def dial(n):
    scale = 3
    im = Image.new("RGB", (450 * scale, 450 * scale))
    p = ScaledDraw(im, scale)

    def ring(r, c, w=1, x=225, y=225, start=0, end=360):
        p.arc((x - r, y - r, x + r, y + r), start - 90, end - 90, c, w)

    def ticks(count, r, c, step=5):
        for j in range(count):
            a = j * 360 / count
            if min(a, 360 - a) < 12:
                continue
            p.line(
                [polar(r, a), polar(r - (14 if j % step == 0 else 5), a)],
                c,
                3 if j % step == 0 else 1,
            )

    def label(x, y, t, c="#9BB0B8", size=16):
        p.text((x, y), t, c, font(size, "mono"), anchor="mm")

    def box(coords, r, fill, edge=None):
        p.rounded_rectangle(coords, r, fill, edge, 2)

    if n in ("Apex", "Beacon"):
        im = Image.open(Path("tools/legacy") / (n.lower() + ".png")).convert("RGB").resize((450 * scale, 450 * scale), Image.Resampling.LANCZOS)
        p = ScaledDraw(im, scale)
        p.rectangle((208, 180, 242, 254), "black")
        if n == "Apex":
            p.rectangle((65, 215, 385, 317), "black")
    if n == "Noir":
        for y in (145, 298):
            p.line((192, y, 258, y), "#AA9977", 2)
        for x in (34, 416):
            p.ellipse((x - 3, 222, x + 3, 228), "#D8C8A8")
    elif n == "Stack":
        for x in (131, 319):
            p.line((x, 140, x, 304), "#253642", 2)
    elif n == "Agenda":
        box((82, 238, 368, 309), 18, "#10202D")
        p.line((101, 256, 101, 291), "#82DCFF", 5)
    elif n == "Endurance":
        ring(215, "#20353C", 14, start=34, end=326)
        label(225, 303, "P O W E R")
    elif n == "Reserve":
        for j in range(20):
            p.rectangle((86 + j * 14, 241, 96 + j * 14, 268), "#393327")
        label(125, 294, "CELL", "#FFCB55")
    elif n == "Mint":
        ticks(80, 208, "#6F8740")
        ring(219, "#222B16", 7, start=35, end=325)
    elif n == "Pulse":
        for j in range(4):
            ring(
                34 + j * 9, ["#FF826F", "#914838", "#452020", "#291312"][j], 2, 116, 261
            )
        p.polygon(
            [(116, 272), (100, 257), (106, 249), (116, 254), (126, 249), (132, 257)],
            "#FF8875",
        )
    elif n == "Momentum":
        for y, t, c in [(244, "STEP", "#A6F7BF"), (284, "CELL", "#82CCFF")]:
            label(112, y, t, c)
            box((148, y - 5, 364, y + 5), 4, "#243039")
    elif n == "Apex":
        for j in range(5):
            p.line(
                [
                    (
                        x,
                        185
                        + 6 * j
                        - 50 * max(0, 1 - abs(x - 260) / 67)
                        - 24 * max(0, 1 - abs(x - 170) / 60),
                    )
                    for x in range(69, 381)
                ],
                "#957957",
                2,
            )
    elif n == "Atmos":
        for j in range(62, 0, -1):
            ring(j, (int(244 - j * 2), int(233 - j * 2), 175), 2, 289, 173)
        for j in range(9):
            p.line(
                [
                    (x, 179 + j * 4 + 8 * sin(x / 34 + j / 5))
                    for x in range(58 + j * 7, 390 - j * 6)
                ],
                "#577589",
                2,
            )
        p.rectangle((70, 214, 372, 300), "black")
    elif n == "Meridian":
        for k in range(1, 6):
            p.ellipse((225 - 30 * k, 75, 225 + 30 * k, 375), outline="#20495A")
            p.ellipse((75, 225 - 30 * k, 375, 225 + 30 * k), outline="#20495A")
        p.rectangle((54, 168, 396, 257), "black")
        p.rectangle((125, 255, 330, 301), "black")
    elif n == "Beacon":
        for y in (205, 231):
            p.rectangle((221, y, 229, y + 8), "#98E3FF")
    elif n == "Terminal":
        label(166, 147, "> local.time()", "#96BD7A", 20)
        p.rectangle((349, 237, 373, 244), "#ABFF70")
        label(152, 284, "$ power", "#78A86F", 19)
    elif n == "Matrix":
        for x, y, w in [
            (225, 92, 184),
            (112, 332, 108),
            (338, 332, 108),
            (225, 355, 108),
        ]:
            box((x - w // 2, y - 32, x + w // 2, y + 32), 19, "#162127", "#304653")
        for x in (146, 225, 304):
            p.line((x - 28, 280, x + 28, 280), "#78DBFF", 3)
    elif n == "Canvas":
        for j in range(88):
            p.line(
                [
                    (
                        x,
                        159
                        + 55 * sin(x / 66 + j / 32)
                        + j * 0.8
                        + 19 * cos(x / 42 + j / 11),
                    )
                    for x in range(450)
                ],
                (82 + j, 185 - j, 237 - j),
                1,
            )
        for row in range(200, 304):
            strip = im.crop((0, row * scale, 450 * scale, (row + 1) * scale))
            im.paste(
                ImageEnhance.Brightness(strip).enhance(max(0.07, 1 - (row - 200) / 45)),
                (0, row * scale),
            )
    elif n == "Heritage":
        for j in range(72):
            a = j * pi / 36
            p.line(
                [
                    (
                        225 + 148 * sin(t) * cos(a) + 36 * cos(t) * sin(a),
                        225 + 148 * sin(t) * sin(a) - 36 * cos(t) * cos(a),
                    )
                    for t in [i * pi / 90 for i in range(181)]
                ],
                "#231F16",
            )
        ring(218, "#AD9561", 2, start=14, end=346)
        ticks(60, 211, "#E3CB9C")
        for j, t in enumerate("I II III IV V VI VII VIII IX X XI".split(), 1):
            p.text(polar(173, j * 30), t, "#DBC490", font(19, "serif"), anchor="mm")
    elif n == "Retro":
        box((43, 137, 407, 296), 24, "#111E18", "#526A55")
        box((56, 152, 394, 280), 12, "#07140E", "#29382E")
        label(225, 313, "Q U A R T Z", "#91B89F")
    elif n == "Solace":
        for j in range(11):
            p.ellipse(
                (58 + j * 14, 279 + j * 3, 392 - j * 14, 365 - j * 5), outline="#517584"
            )
        for j in range(19):
            ring(
                150 - j,
                (98 + j * 5, 121 + j * 4, 124 + j * 4),
                2,
                226 + j // 3,
                204,
                34 + j * 2,
                322 - j,
            )
        box((175, 338, 275, 372), 16, "black")
    elif n == "Eclipse":
        for j in range(74, 0, -1):
            k = (1 - j / 75) ** 4
            ring(
                125 + j,
                (int(243 * k), int(201 * k), int(149 * k)),
                2,
                225,
                254,
                280,
                440,
            )
        ring(126, "#FFF2CF", 3, 225, 254, 314, 406)
        ring(124, "#50463B", 1, 225, 254)
    elif n in ("Reverie", "Chronicle"):
        for y in range(104, 271):
            k = (y - 104) / 167
            p.line((45, y, 405, y), (int(138 * k), int(75 * k + 21), int(85 * k + 44)))
        p.ellipse((255, 130, 313, 188), "#FFE7AB")
        if n == "Chronicle":
            p.rectangle((105, 105, 345, 236), "#593F48")
            for j in range(126):
                p.line((105, 110 + j, 345, 110 + j), (72 + j, 49 + j, 65 + j // 3))
            p.ellipse((144, 131, 193, 180), "#FFEBBD")
        for j in range(4):
            pts = [
                (x, 186 + 19 * j + 17 * sin(x / 36 + j * 2) + 11 * cos(x / 21 + j))
                for x in range(45, 406)
            ]
            p.polygon(
                pts + [(405, 310), (45, 310)], (54 - 17 * j, 66 - 20 * j, 91 - 25 * j)
            )
        if n == "Reverie":
            p.polygon([(135, 162), (218, 162), (177, 199)], "#101726")
            for x, h in [(161, 21), (187, 43), (198, 15)]:
                p.polygon([(x - 8, 162), (x, 162 - h), (x + 8, 162)], "#0D1820")
        else:
            p.rectangle((0, 0, 108, 450), "black")
            p.rectangle((342, 0, 449, 449), "black")
            p.rectangle((100, 235, 352, 310), "black")
            box((106, 107, 344, 237), 3, None, "#DFC7AA")
    elif n == "Monolith":
        p.rectangle((49, 125, 224, 290), "#22252A")
        p.rectangle((238, 160, 386, 307), outline="#9D8853", width=3)
    elif n == "Kinetic":
        ring(78, "#30291E", 2, 148, 226)
        p.polygon([(143, 136), (153, 136), (148, 146)], "#FFD85A")
    elif n == "Fragment":
        for pts, c in [
            ([(66, 227), (74, 122), (283, 122), (202, 227)], "#103A4A"),
            ([(183, 320), (262, 211), (397, 211), (365, 320)], "#24262A"),
        ]:
            p.polygon(pts, c)
        p.line((143, 335, 307, 104), "#9BD8EE", 3)
    elif n == "Focus":
        ring(155, "#625339", 3, start=47, end=313)
        for j in range(-2, 3):
            p.line((225 + 14 * j, 290, 225 + 14 * j, 300), "#FFE09A", 2)
    elif n == "Rhythm":
        for x in range(69, 382):
            y = 277 + 25 * cos((x - 69) * pi / 156)
            p.line((x, y, x, 307), (25, 45 + int(25 * sin(x / 59)), 58))
        for x, t in [(94, "00"), (225, "12"), (355, "24")]:
            label(x, 272 if x != 225 else 237, t)
    elif n == "Titan":
        for j in range(33):
            v = round(74 + 34 * sin(j * 2.4) + 33 * cos(j / 6))
            ring(215 - j, (v, v + 6, v + 12), 2, start=14, end=346)
        for a in (52, 128, 232, 308):
            x, y = polar(198, a)
            ring(10, "#CBD1D7", 3, x, y)
            p.line((x - 6, y + 4, x + 6, y - 4), "black", 5)
        for y in (148, 296):
            p.line((89, y, 361, y), "#78818B", 2)
    elif n == "Prism":
        for j in range(65):
            a = j * pi / 85
            pts = [
                (
                    225 + 135 * cos(a + k * 2 * pi / 3),
                    166 + 66 * sin(a + k * 2 * pi / 3),
                )
                for k in range(3)
            ]
            p.line(pts + [pts[0]], (70 + 2 * j, 225 - 2 * j, 245), 2)
    elif n == "Astral":
        for j in range(91):
            x, y = polar(125 + j % 9 * 10, j * 137.5)
            p.ellipse((x - 1, y - 1, x + 1, y + 1), "#D9BD8E")
        for a in (0.48, -0.48):
            p.line(
                [
                    (
                        225 + 204 * cos(t) * cos(a) - 79 * sin(t) * sin(a),
                        225 + 204 * cos(t) * sin(a) + 79 * sin(t) * cos(a),
                    )
                    for t in [i * pi / 180 for i in range(361)]
                ],
                "#675640",
                2,
            )
        ring(216, "#504535", 1, start=19, end=341)
    # Delicate, face-specific finish in areas outside the primary time and slots.
    if n in ("Noir", "Stack", "Agenda", "Reserve", "Pulse", "Momentum",
             "Terminal", "Matrix", "Retro", "Monolith", "Fragment", "Rhythm"):
        accent = {
            "Noir": "#665A43", "Stack": "#33505A", "Agenda": "#3A6574",
            "Reserve": "#695633", "Pulse": "#6C3C39", "Momentum": "#3D635C",
            "Terminal": "#426140", "Matrix": "#315563", "Retro": "#486454",
            "Monolith": "#665D4B", "Fragment": "#426777", "Rhythm": "#365965",
        }[n]
        # Short engraved radial strokes retain clear space for the system indicator.
        for side in (-1, 1):
            for j in range(7):
                y = 180 + j * 15
                x = 30 + abs(j - 3) * 2 if side < 0 else 420 - abs(j - 3) * 2
                p.line((x, y, x + side * 7, y), fill=accent, width=1 if j % 3 else 2)
    if n == "Prism":
        # Facet edges make the optical object feel solid at watch scale.
        p.polygon([(98, 158), (194, 104), (347, 151), (276, 215), (157, 209)],
                  outline="#A0E5F0", width=2)
        for point in [(194, 104), (347, 151), (276, 215), (157, 209), (98, 158)]:
            p.line((225, 159, *point), fill="#628C9E", width=1)
    if n == "Apex":
        for j in range(3):
            p.line([(55 + k, 178 + 8*j - 14*sin(k/37+j/2)) for k in range(340)],
                   fill="#524634", width=1)
    if n == "Astral":
        for angle in (45, 135, 225, 315):
            a = polar(207, angle)
            b = polar(216, angle)
            p.line((a, b), fill="#AD956A", width=2)
    if n == "Heritage":
        ring(190, "#65563E", 1, start=14, end=346)
    if n == "Titan":
        ring(174, "#3E4951", 1, start=20, end=340)
    p.rectangle((180, 0, 270, 52), "black")
    return im.resize((450, 450), Image.Resampling.LANCZOS)


def build_assets():
    for name, length in [("hour", 77), ("minute", 112)]:
        im = Image.new("RGBA", (24, 240))
        p = ImageDraw.Draw(im)
        p.polygon(
            [(12, 120 - length), (20, 108), (12, 137), (4, 108)],
            "#FFF4CD" if name == "hour" else "#FFFFFF",
            outline="black",
            width=2,
        )
        p.ellipse((6, 114, 18, 126), "#EABD64")
        im.save(out / ("lance_" + name + ".png"))
    im = Image.new("RGBA", (152, 152))
    p = ImageDraw.Draw(im)
    for j in range(12):
        p.line(
            [polar(74, j * 30, 76, 76), polar(60 if j == 0 else 66, j * 30, 76, 76)],
            "#FFCB55" if j == 0 else "#A5A5A5",
            5 if j == 0 else 2,
        )
    im.save(out / "scale_hour.png")
    for i, segments in enumerate(
        [
            "abcdef",
            "bc",
            "abged",
            "abgcd",
            "fgbc",
            "afgcd",
            "afgecd",
            "abc",
            "abcdefg",
            "abcdfg",
            ":",
        ]
    ):
        im = Image.new("RGBA", (22 if i == 10 else 60, 100))
        p = ImageDraw.Draw(im)
        for j, (x, y) in enumerate(
            [(29, 6), (50, 28), (50, 72), (29, 94), (8, 72), (8, 28), (29, 50)]
        ):
            if "abcdefg"[j] in segments:
                a, b = (19, 5) if j in (0, 3, 6) else (5, 19)
                p.rounded_rectangle((x - a, y - b, x + a, y + b), 3, "white")
        if i == 10:
            for y in (29, 71):
                p.rectangle((6, y - 5, 16, y + 5), "white")
        im.save(out / f"segment_{i}.png")


def animate(n):
    frames = []
    for i in range(11):
        im = Image.new("P", (160, 90), 0)
        im.putpalette([0, 0, 0, 185, 215, 227, 109, 147, 164] + [0] * 759)
        p = ImageDraw.Draw(im)
        t = i / 10
        k = sin(t * pi)
        if 0 < i < 10:
            if n == "Solace":
                p.ellipse(
                    (35 - 29 * k, 40 - 10 * k, 125 + 29 * k, 56 + 10 * k),
                    outline=2,
                    width=2,
                )
            elif n == "Eclipse":
                p.arc((-45, 34, 205, 284), 270 - 36 * k, 270 + 36 * k, 1, 3)
            elif n == "Reverie":
                for j in range(3):
                    p.line(
                        (
                            18 + j * 34 + 27 * t,
                            39 + j * 10,
                            46 + j * 34 + 27 * t,
                            39 + j * 10,
                        ),
                        2,
                        2,
                    )
            elif n == "Kinetic":
                p.arc((4, 7, 156, 159), 184 + 75 * t, 210 + 75 * t, 1, 3)
            elif n == "Fragment":
                for s in (-1, 1):
                    p.line(
                        (80 + s * (70 - 45 * t), 25, 80 + s * (52 - 45 * t), 49), 1, 3
                    )
            else:
                p.line((135 * t, 73, 135 * t + 24, 15), 1, 3)
        frames.append(im)
    key = "motion_" + n.lower()
    frames[0].save(
        out / (key + ".gif"),
        save_all=True,
        append_images=frames[1:],
        duration=100 if n == "Solace" else 70,
        disposal=2,
        transparency=0,
        optimize=False,
    )
    return (
        (68, 143)
        if n == "Kinetic"
        else (145, 268 if n == "Solace" else 94 if n == "Eclipse" else 120)
    )
