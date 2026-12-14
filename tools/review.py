"""Local subset renderer for the generated XML. Review fixtures only, never shipped as data."""

import ast
from zoneinfo import ZoneInfo
from datetime import datetime
import re
import xml.etree.ElementTree as ET
from functools import lru_cache
from PIL import ImageChops
from art import font, out
from PIL import Image, ImageDraw, ImageOps
from pathlib import Path
from catalog import faces, collections, motion, moods

folder = Path("review")


@lru_cache(None)
def asset(key, frame=0):
    im = Image.open(out / (key + (".gif" if key.startswith("motion_") else ".png")))
    if frame:
        im.seek(frame)
    return im.convert("RGBA")


@lru_cache(None)
def expression(src):
    src = re.sub(r"\[([\w.]+)\]", lambda m: m[1].replace(".", "_"), src)
    src = src.replace("&&", " and ").replace("||", " or ").replace("!(", "not (")
    tree = ast.parse(src, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(
            node,
            (
                ast.Expression,
                ast.Load,
                ast.Name,
                ast.Constant,
                ast.BoolOp,
                ast.And,
                ast.Or,
                ast.UnaryOp,
                ast.Not,
                ast.Compare,
                ast.Eq,
                ast.NotEq,
                ast.Lt,
                ast.LtE,
                ast.Gt,
                ast.GtE,
                ast.BinOp,
                ast.Mult,
                ast.Div,
                ast.Add,
                ast.Call,
            ),
        ):
            raise ValueError(src)
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) != "clamp":
            raise ValueError(src)
    return compile(tree, "watchface.xml", "eval")


class Review:
    def __init__(self):
        root = ET.parse(out.parent / "raw/watchface.xml")
        self.scene = root.find("Scene")
        self.defaults = {
            e.get("id"): e.get("defaultValue") for e in root.find("UserConfigurations")
        }
        self.inks = [
            e.get("colors").split()
            for e in root.find("UserConfigurations/ColorConfiguration")
        ]
        self.glyphs = {
            e.get("name"): e.get("resource") for e in root.findall(".//Character")
        }

    def render(
        self,
        idx,
        hour=10,
        minute=8,
        battery=71,
        ambient=False,
        frame=0,
        sides=("", ""),
        heart=68,
        charging=False,
        art=True,
        **options,
    ):
        cfg = dict(self.defaults, style=str(idx))
        cfg.update({k: str(v) for k, v in options.items()})
        env = {"CONFIGURATION_" + k: v for k, v in cfg.items()}
        env.update(
            HOUR_0_23=hour,
            HOUR_0_11=hour % 12,
            MINUTE=minute,
            BATTERY_PERCENT=battery,
            BATTERY_CHARGING_STATUS=charging,
            HEART_RATE=heart,
            YEAR=2026,
            MONTH_F="December",
            DAY=14,
            DAY_OF_WEEK_S="Mon",
            STEP_COUNT=6240,
            STEP_PERCENT=62.4,
            MOON_PHASE_TYPE_STRING="Waxing crescent",
            clamp=lambda v, a, b: max(a, min(b, v)),
        )

        def val(expr):
            return eval(expression(expr), {"__builtins__": {}}, env)

        def color(c):
            return self.inks[int(cfg["ink"])][int(c[-2])] if c.startswith("[") else c

        im = Image.new("RGB", (450, 450))
        self.bounds = []

        def draw(e, alpha=255, ox=0, oy=0, tint="#FFFFFF"):
            t = e.tag
            if t == "Condition":
                test = val(e[0][0].text)
                if test or len(e) > 2:
                    draw(e[1 if test else 2], alpha, ox, oy, tint)
                return
            if t == "ListConfiguration":
                draw(
                    e.find(f"ListOption[@id='{cfg[e.get('id')]}']"), alpha, ox, oy, tint
                )
                return
            a = int(e.get("alpha", 255))
            if ambient:
                for variant in e.findall("Variant"):
                    a = int(variant.get("value"))
            alpha = round(alpha * a / 255)
            if not alpha:
                return
            tint = color(e.get("tintColor", tint))
            x, y, w, h = [int(e.get(k, 0)) for k in ["x", "y", "width", "height"]]
            x += ox
            y += oy
            if t == "ComplicationSlot":
                env["COMPLICATION_TEXT"] = ("Mon 14", str(battery) + "%", *sides)[
                    int(e.get("slotId")) - 1
                ]
                if env["COMPLICATION_TEXT"]:
                    draw(e.find("Complication[@type='SHORT_TEXT']"), alpha, x, y, tint)
                return
            if t == "DigitalClock":
                zone = e.find("Localization")
                for child in e.findall("TimeText"):
                    local = datetime(
                        2026, 12, 14, hour, minute, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh")
                    )
                    if zone is not None:
                        local = local.astimezone(ZoneInfo(zone.get("timeZone")))
                    env["clock"] = local
                    draw(child, alpha, x, y, tint)
                return
            if t in [
                "Scene",
                "ListOption",
                "Compare",
                "Default",
                "Group",
                "DigitalClock",
                "AnalogClock",
                "Complication",
                "PartDraw",
            ]:
                for child in e:
                    draw(child, alpha, x, y, tint)
                return
            if t in ["Variant", "Launch", "Transform"]:
                return
            layer = Image.new("RGBA", im.size)
            pen = ImageDraw.Draw(layer)
            attr = dict(e.attrib)
            for change in e.findall("Transform"):
                attr[change.get("target")] = val(change.get("value"))
            if t in ("TimeText", "PartText"):
                f = e[-1] if t == "TimeText" else e.find("Text/Font")
                size = int(f.get("size"))
                if t == "TimeText":
                    value = (
                        e.get("format")
                        .replace("hh", f"{env['clock'].hour:02}")
                        .replace("mm", f"{minute:02}")
                    )
                elif len(f):
                    value = f[0].text % tuple(val(p.get("expression")) for p in f[0])
                else:
                    value = f.text
                c = color(f.get("color"))
                if f.tag == "BitmapFont":
                    glyphs = [asset(self.glyphs[ch]) for ch in value]
                    strip = Image.new("RGBA", (sum(g.width for g in glyphs), 100))
                    pos = 0
                    for gl in glyphs:
                        strip.paste(gl, (pos, 0))
                        pos += gl.width
                    strip = strip.resize((int(strip.width * size / 100), size))
                    layer.paste(
                        c,
                        (
                            x + (w - strip.width) // 2,
                            y + (h - size) // 2,
                            x + (w - strip.width) // 2 + strip.width,
                            y + (h - size) // 2 + size,
                        ),
                        strip,
                    )
                else:
                    family = {"monospace": "mono", "serif": "serif"}.get(
                        f.get("family"),
                        "compact"
                        if f.get("width") == "CONDENSED"
                        else "bold"
                        if f.get("weight") == "BOLD"
                        else "normal",
                    )
                    pen.text(
                        (x + w / 2, y + h / 2),
                        value,
                        c,
                        font=font(size, family),
                        anchor="mm",
                    )
                self.bounds.append((value, layer.getbbox()))
            elif t in ("PartImage", "HourHand", "MinuteHand", "PartAnimatedImage"):
                if t == "PartImage":
                    key = e.find("Image").get("resource")
                    if not art and key not in ("slot_ground", "tap_zone"):
                        return
                    img = asset(key)
                elif t == "PartAnimatedImage":
                    img = asset(e.find("AnimatedImage").get("resource"), frame)
                else:
                    img = asset(e.get("resource"))
                    attr["angle"] = (
                        hour * 30 + minute / 2 if t == "HourHand" else minute * 6
                    )
                img = img.resize((w, h))
                if "angle" in attr:
                    img = img.rotate(
                        -float(attr["angle"]), Image.Resampling.BICUBIC, expand=True
                    )
                    x -= (img.width - w) // 2
                    y -= (img.height - h) // 2
                layer.paste(img, (x, y))
            elif t == "Rectangle":
                if float(attr["width"]) <= 0:
                    return
                pen.rectangle(
                    (x, y, x + float(attr["width"]) - 1, y + h - 1),
                    color(e.find("Fill").get("color")),
                )
            elif t == "Arc":
                if float(attr["endAngle"]) <= 35:
                    return
                pen.arc(
                    (225 - w / 2, 225 - h / 2, 225 + w / 2, 225 + h / 2),
                    -55,
                    float(attr["endAngle"]) - 90,
                    e.find("Stroke").get("color"),
                    int(e.find("Stroke").get("thickness")),
                )
            else:
                raise ValueError(t)
            if tint != "#FFFFFF":
                layer = ImageChops.multiply(layer, Image.new("RGBA", im.size, tint))
            im.paste(
                layer, (0, 0), layer.getchannel("A").point(lambda v: v * alpha / 255)
            )

        draw(self.scene)
        return im


def sheet(cells, cols, size=250, title="Quiet Faces   /   03"):
    result = Image.new(
        "RGB",
        (cols * (size + 24) + 24, 84 + ((len(cells) + cols - 1) // cols) * (size + 65)),
        "#14181C",
    )
    p = ImageDraw.Draw(result)
    p.text((24, 19), title, "#E6EAEC", font(24, "bold"))
    p.text(
        (24, 49),
        "XML layout preview   /   sample data   /   simulated fonts",
        "#9FACB7",
        font(15),
    )
    mask = Image.new("L", (size, size))
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), 255)
    for i, (name, img) in enumerate(cells):
        x = 24 + i % cols * (size + 24)
        y = 84 + i // cols * (size + 65)
        result.paste(img.resize((size, size), Image.Resampling.LANCZOS), (x, y), mask)
        p.text(
            (x + size // 2, y + size + 24),
            name,
            "#E6EAEC",
            font(18, "bold"),
            anchor="mm",
        )
    return result


def generate():
    folder.mkdir(exist_ok=True)
    review = Review()
    master = []
    mono = []
    story = []
    dynamic = []
    compare = []
    for i, (idx, n, *_) in enumerate(faces):
        base = review.render(idx)
        base.resize((160, 160), Image.Resampling.LANCZOS).save(
            out / ("icon_" + n.lower() + ".png")
        )
        if n == "Mint":
            base.save(out / "preview.png")
        name = f"{i + 1:02}   {n}"
        master.append((name, base))
        mono.append((name, ImageOps.grayscale(review.render(idx, ink=1))))
        cells = [
            ("Default", base),
            ("Gold · Bold", review.render(idx, ink=2, typeface=1)),
            ("Ice · Compact", review.render(idx, ink=3, typeface=3)),
            ("Expressive", review.render(idx, power=2, ink=6)),
            ("Time only", review.render(idx, ambient=True)),
            ("AOD Essential", review.render(idx, ambient=True, aod=1)),
            ("AOD Signature", review.render(idx, ambient=True, aod=2)),
            ("Eco", review.render(idx, power=1)),
            ("Low · 5%", review.render(idx, battery=5)),
        ]
        sheet(cells, 3, 300, collections[i // 3] + "   /   " + name).save(
            folder / (n + ".png")
        )
        if n in motion:
            story.extend(
                (n + " · " + str(j), review.render(idx, motion=1, frame=j))
                for j in (0, 2, 5, 8, 10)
            )
        if n in moods:
            dynamic.extend(
                (n + f"  {h:02}:08", review.render(idx, hour=h))
                for h in (0, 6, 10, 13, 17, 20, 23)
            )
        if n in (
            "Canvas",
            "Solace",
            "Eclipse",
            "Reverie",
            "Chronicle",
            "Titan",
            "Prism",
        ):
            compare.extend(
                [
                    (n + " · type", review.render(idx, art=False)),
                    (n + " · art", asset("studio_" + n.lower())),
                    (n + " · hybrid", base),
                ]
            )
    for key, data, cols, size in [
        ("Studio", master, 3, 326),
        ("Monochrome", mono, 3, 260),
        ("Motion", story, 5, 210),
        ("Lighting", dynamic, 7, 190),
        ("Layers", compare, 3, 250),
    ]:
        sheet(data, cols, size, "Quiet Faces   /   " + key).save(
            folder / (key + ".png")
        )
    sheet(master, 6, 207, "Quiet Faces    /    30 signature faces").save(
        folder / "Overview.png"
    )
