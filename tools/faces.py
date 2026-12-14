"""Generate the WFF v1 package and local review images from one catalog."""

from copy import deepcopy
from itertools import count
import xml.etree.ElementTree as ET
from catalog import faces, motion, moods
from art import out, dial, build_assets, animate
from PIL import Image, ImageOps, ImageEnhance, ImageDraw, ImageFont
from pathlib import Path

E = ET.SubElement
res = out.parent
root = ET.parse("tools/base.xml").getroot()
settings, scene = root
slots = scene.findall("ComplicationSlot")
del scene[:]
strings = ET.Element("resources")


def label(key, value):
    E(strings, "string", name=key).text = value
    return key


for key, value in zip(
    "app_name style_label font_label font_0 font_1 font_2 font_3 time_color_label ride_setting night_setting slot_0 slot_1 slot_2 slot_3".split(),
    [
        "Quiet Faces",
        "Studio · style",
        "Time font",
        "Original",
        "Bold",
        "Light",
        "Compact",
        "Time color",
        "Motorcycle mode",
        "Amber 18–06",
        "Top · date",
        "Bottom · battery",
        "Left",
        "Right",
    ],
):
    label(key, value)
for j, value in enumerate(
    ["Style colors", "White", "Gold", "Ice blue", "Lime", "Coral", "Pink"]
):
    label("palette_" + str(j), value)
settings[4].set("defaultValue", "FALSE")
for key, title, choices in [
    ("power", "Power", ["Balanced", "Eco", "Expressive"]),
    ("density", "Information", ["Balanced", "Essential", "Detailed"]),
    ("aod", "Always on", ["Time only", "Essential", "Signature"]),
    ("light", "Lighting", ["Day cycle", "Fixed"]),
    (
        "city",
        "Meridian · city",
        ["London", "New York", "Tokyo", "Ho Chi Minh City", "Sydney"],
    ),
    ("gallery", "Canvas art", ["Flow", "Hex", "Ink", "Fold", "Horizon", "Rift"]),
    ("motion", "Motion", ["Still", "Signature"]),
]:
    menu_icon = "setting_" + key
    menu = E(
        settings,
        "ListConfiguration",
        id=key,
        displayName=label(key + "_title", title),
        defaultValue="0",
        icon=menu_icon,
    )
    for j, name in enumerate(choices):
        icon = menu_icon + "_" + str(j)
        E(menu, "ListOption", id=str(j), displayName=label(key + str(j), name), screenReaderText=key + str(j), icon=icon)
        img = Image.new("RGB", (180, 180), "#10181d")
        draw = ImageDraw.Draw(img)
        draw.ellipse((5, 5, 175, 175), outline="#85ddd5", width=4)
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 24 if len(name) > 12 else 30)
        words = name.split()
        lines = [" ".join(words[:2]), " ".join(words[2:])] if len(name) > 14 and len(words) > 2 else [name]
        for line_no, line in enumerate(lines):
            draw.text((90, 90 + (line_no - (len(lines)-1)/2)*34), line, fill="white", font=font, anchor="mm")
        img.save(out / (icon + ".png"))
        if j == 0:
            img.save(out / (menu_icon + ".png"))
E(
    settings,
    "BooleanConfiguration",
    id="low",
    displayName=label("low_title", "Eco at 15 percent"),
    defaultValue="TRUE",
    icon="setting_low",
)
Image.open(out / "setting_power_1.png").save(out / "setting_low.png")
bitmap = ET.Element("BitmapFonts")
root.insert(1, bitmap)
lcd = E(bitmap, "BitmapFont", name="Quartz")
for i, char in enumerate("0123456789:"):
    E(
        lcd,
        "Character",
        name=char,
        resource=f"segment_{i}",
        width="22" if i == 10 else "60",
        height="100",
    )


def rect(x=0, y=0, w=450, h=450):
    return dict(x=str(x), y=str(y), width=str(w), height=str(h))


def ambient(e, v=0):
    E(e, "Variant", mode="AMBIENT", target="alpha", value=str(v))


def group(parent, alpha=255, dim=0):
    g = E(parent, "Group", alpha=str(alpha), **rect())
    ambient(g, dim)
    return g


def image(parent, key, box=None, **attrs):
    part = E(parent, "PartImage", **(box or rect()), **attrs)
    E(part, "Image", resource=key)
    return part


serial = count()


def when(parent, expr):
    c = E(parent, "Condition")
    key = "rule" + str(next(serial))
    E(E(c, "Expressions"), "Expression", name=key).text = expr
    return E(c, "Compare", expression=key)


def otherwise(parent):
    return E(parent[-1], "Default")


def cfg(key, value):
    return f'[CONFIGURATION.{key}] == "{value}"'


def text(parent, x, y, w, size, format_, expr=None, color="#D2DDE2"):
    part = E(parent, "PartText", **rect(x - w // 2, y - size, w, size * 2))
    f = E(
        E(part, "Text", align="CENTER"),
        "Font",
        family="SYNC_TO_DEVICE",
        size=str(size),
        color=color,
    )
    if expr:
        t = E(f, "Template")
        t.text = format_
        for param in expr.split(","):
            E(t, "Parameter", expression=param)
    else:
        f.text = format_


def transform(e, target, value):
    E(e, "Transform", target=target, value=value)


def bar(parent, x, y, w, h, c, value):
    r = E(E(parent, "PartDraw", **rect()), "Rectangle", **rect(x, y, w, h))
    E(r, "Fill", color=c)
    transform(r, "width", value)


def data(parent, n):
    bat = "[BATTERY_PERCENT]"
    steps = "clamp([STEP_PERCENT], 0, 100)"
    if n in ("Endurance", "Mint"):
        mint = n == "Mint"
        a = E(
            E(parent, "PartDraw", **rect()),
            "Arc",
            centerX="225",
            centerY="225",
            width="430",
            height="430",
            startAngle="35",
            endAngle="325",
        )
        E(
            a,
            "Stroke",
            color="#DEFF69" if mint else "#74E3DD",
            thickness="7" if mint else "14",
        )
        transform(a, "endAngle", "35 + 2.9 * " + (steps if mint else bat))
        if mint:
            text(parent, 225, 285, 260, 25, "%d steps", "[STEP_COUNT]")
        else:
            text(parent, 225, 245, 300, 73, "%d%%", bat, "#86E9DD")
    if n == "Agenda":
        text(parent, 225, 273, 230, 24, "%s  %d", "[MONTH_F],[YEAR]")
    if n == "Reserve":
        for j in range(20):
            bar(
                when(parent, f"{bat} >= {(j + 1) * 5}"),
                86 + j * 14,
                241,
                11,
                28,
                "#FFD06B",
                "11",
            )
        text(parent, 224, 293, 108, 25, "%d%%", bat)
        text(when(parent, "[BATTERY_CHARGING_STATUS]"), 313, 293, 94, 16, "Charging")
    if n == "Pulse":
        text(
            when(parent, "[HEART_RATE] > 0"),
            262,
            258,
            208,
            36,
            "%d bpm",
            "[HEART_RATE]",
            "#FFA191",
        )
        text(otherwise(parent), 260, 258, 180, 27, "— bpm")
    if n == "Momentum":
        bar(parent, 148, 239, 216, 10, "#A6F7BF", "2.16 * " + steps)
        bar(parent, 148, 279, 216, 10, "#82CCFF", "2.16 * " + bat)
        text(parent, 226, 212, 200, 19, "%d steps", "[STEP_COUNT]")
    if n == "Meridian":
        for j, (label_, zone) in enumerate(
            [
                ("LON", "Europe/London"),
                ("NYC", "America/New_York"),
                ("TYO", "Asia/Tokyo"),
                ("SGN", "Asia/Ho_Chi_Minh"),
                ("SYD", "Australia/Sydney"),
            ]
        ):
            foreign = when(parent, cfg("city", j))
            text(foreign, 175, 278, 74, 22, label_, color="#92E2F8")
            clock = E(foreign, "DigitalClock", **rect())
            E(clock, "Localization", timeZone=zone)
            t = E(
                clock,
                "TimeText",
                format="hh:mm",
                hourFormat="24",
                align="CENTER",
                **rect(212, 252, 112, 52),
            )
            E(t, "Font", family="SYNC_TO_DEVICE", size="31", color="#FFFFFF")
    if n == "Terminal":
        text(parent, 284, 283, 130, 25, "%d%%", bat, "#A5F796")
    if n == "Kinetic":
        part = image(parent, "scale_hour", rect(72, 150, 152, 152))
        transform(part, "angle", "30 * [HOUR_0_11]")
    if n == "Rhythm":
        bar(
            parent,
            69,
            306,
            312,
            4,
            "#8DE3EB",
            "312 * ([HOUR_0_23] * 60 + [MINUTE]) / 1440",
        )
    if n == "Astral":
        text(parent, 225, 274, 255, 20, "%s", "[MOON_PHASE_TYPE_STRING]", "#ECD298")


def clock(parent, n, rows, style, option):
    if style == "hands":
        analog = E(parent, "AnalogClock", **rect())
        ambient(analog, 86)
        for hand in ["Hour", "Minute"]:
            E(
                analog,
                hand + "Hand",
                resource="lance_" + hand.lower(),
                tintColor="[CONFIGURATION.ink.0]",
                **rect(213, 105, 24, 240),
                pivotX="0.5",
                pivotY="0.5",
            )
        return
    clock = E(parent, "DigitalClock", **rect())
    for fmt, x, y, size, ch in rows:
        width = 2 * min(x, 450 - x) if ":" in fmt else int(size * 1.4)
        if option == 3:
            size = int(0.86 * size)
        tt = E(
            clock,
            "TimeText",
            format=fmt,
            align="CENTER",
            **rect(x - width // 2, y - size * 3 // 4, width, size * 3 // 2),
        )
        ambient(tt, 68)
        if style == "lcd" and not option:
            E(
                tt,
                "BitmapFont",
                family="Quartz",
                size=str(size),
                color=f"[CONFIGURATION.ink.{ch}]",
            )
        else:
            family = (
                {"serif": "serif", "mono": "monospace"}.get(style, "SYNC_TO_DEVICE")
                if not option
                else "SYNC_TO_DEVICE"
            )
            weight = [
                "BOLD"
                if style == "bold"
                else "LIGHT"
                if style == "light"
                else "NORMAL",
                "BOLD",
                "LIGHT",
                "BOLD",
            ][option]
            E(
                tt,
                "Font",
                family=family,
                weight=weight,
                width="CONDENSED" if option == 3 else "NORMAL",
                size=str(size),
                color=f"[CONFIGURATION.ink.{ch}]",
            )


eco = f"({cfg('power', 1)} || ({cfg('low', 'TRUE')} && [BATTERY_PERCENT] <= 15))"
ride = cfg("ride", "TRUE")
regular = cfg("ride", "FALSE")
tints = ["#8396E7", "#FFB99A", "#D8F5EF", "#B4EBFF", "#FFAD65", "#D69BFF"]
gallery = ["studio_canvas", "hex", "ink", "fold", "horizon", "rift"]


def art(g, n, key):
    if n == "Canvas":
        for j, k in enumerate(gallery):
            image(when(g, cfg("gallery", j)), k)
    elif n in moods:
        cycle = when(g, cfg("light", 0))
        for h, end, tint in zip([0, 5, 9, 12, 16, 19], [5, 9, 12, 16, 19, 24], tints):
            image(
                when(cycle, f"[HOUR_0_23] >= {h} && [HOUR_0_23] < {end}"),
                key,
                tintColor=tint,
            )
        image(otherwise(g), key)
    else:
        image(g, key)


def build(personal=False):
    build_assets()
    styles = E(scene, "ListConfiguration", id="style")
    for i, (idx, n, rows, style, _) in enumerate(faces):
        name = n.lower()
        title = label(name + "_label", f"{i + 1:02} · {n}")
        E(
            settings[0],
            "ListOption",
            id=str(idx),
            displayName=title,
            screenReaderText=title,
            icon="icon_" + name,
        )
        base = E(E(styles, "ListOption", id=str(idx)), "Group", name=n, **rect())
        body = group(when(base, regular))
        key = "studio_" + name
        if n != "Stealth":
            background = dial(n)
            photo = Path("private") / (name + ".jpg")
            if personal and photo.exists() and n in ["Chronicle", "Canvas"]:
                bounds = (109, 109, 342, 235) if n == "Chronicle" else (0, 54, 450, 220)
                x, y, r, b = bounds
                crop = ImageOps.fit(
                    ImageOps.exif_transpose(Image.open(photo)).convert("RGB"),
                    (r - x, b - y),
                )
                background.paste(ImageEnhance.Brightness(crop).enhance(0.65), (x, y))
            background.save(out / (key + ".png"))
            # Skip dense illustration and changing tints in Eco. Retain instrument scales.
            economical = group(when(body, eco), 80)
            image(
                economical,
                key
                if n
                in [
                    "Endurance",
                    "Mint",
                    "Momentum",
                    "Reserve",
                    "Heritage",
                    "Kinetic",
                    "Rhythm",
                    "Matrix",
                    "Retro",
                    "Terminal",
                ]
                else "tap_zone",
            )
            normal = otherwise(body)
            art(group(when(normal, cfg("power", 2))), n, key)
            art(group(otherwise(normal), 192), n, key)
            if n in motion:
                x, y = animate(n)
                anim = E(
                    when(normal, cfg("motion", 1)),
                    "PartAnimatedImage",
                    **rect(x, y, 160, 90),
                )
                ambient(anim)
                E(anim, "AnimationController", play="ON_VISIBLE", repeat="FALSE")
                E(anim, "AnimatedImage", resource="motion_" + name, format="AGIF")
                E(anim, "Thumbnail", resource="tap_zone")
        data(body, n)
        # AOD-only accent. Keep time visible even with every complication empty.
        sig = group(when(base, cfg("aod", 2)), 0, 72)
        if n == "Heritage":
            for x, y in [(222, 62), (222, 382), (62, 222), (382, 222)]:
                marker = E(
                    E(sig, "PartDraw", **rect()), "Rectangle", **rect(x, y, 6, 6)
                )
                E(marker, "Fill", color="#E6CE94")
        elif n != "Stealth":
            text(
                sig, 225, 391, 172, 17, n.upper(), color=f"[CONFIGURATION.ink.{i % 5}]"
            )
    fonts = E(scene, "ListConfiguration", id="typeface")
    for j in range(4):
        opt = E(fonts, "ListOption", id=str(j))
        for condition, warm in [
            (cfg("night", "TRUE") + " && ([HOUR_0_23] >= 18 || [HOUR_0_23] < 6)", True),
            (None, False),
        ]:
            block = when(opt, condition) if warm else otherwise(opt)
            layer = E(block, "Group", **rect())
            if warm:
                layer.set("tintColor", "#FFAE75")
            clock(when(layer, ride), "Ride", [("hh:mm", 225, 221, 122, 0)], "bold", j)
            normal = otherwise(layer)
            for idx, n, rows, style, _ in faces:
                clock(when(normal, cfg("style", idx)), n, rows, style, j)
    for j, slot in enumerate(slots):
        slot.set("y", str([59, 322, 299, 299][j]))
        for comp in slot.findall("Complication"):
            if not len(comp):
                continue
            original = comp[0]
            comp.remove(original)
            visible = (
                cfg("density", 2)
                + " || ("
                + cfg("density", 0)
                + ' && [CONFIGURATION.style] != "62")'
            )
            if j < 2:
                visible += (
                    " || " + cfg("density", 1) + ' && [CONFIGURATION.style] != "62"'
                )
            else:
                visible = f"({visible}) && !{eco} && {regular}"
            if j == 1:
                visible = f'({visible}) && ({cfg("density", 2)} || {ride} || ([CONFIGURATION.style] != "61" && [CONFIGURATION.style] != "21" && [CONFIGURATION.style] != "30"))'
            if j < 2:
                original.remove(original[0])
                original.remove(original[0])
                ambient(original, 65)
                visible_parent = when(comp, visible)
                only_active = group(when(visible_parent, cfg("aod", 0)))
                only_active.attrib.update(rect(0, 0, int(slot.get("width")), 66))
                only_active.append(deepcopy(original))
                otherwise(visible_parent).append(original)
            else:
                original.remove(original[1])
                for image_ in original.iter("PartImage"):
                    image_.attrib.update(rect(37, 16, 34, 34))
                when(comp, visible).append(original)
            for f in comp.iter("Font"):
                f.set("size", "21" if j else "24")
        scene.append(slot)
    for i, g in enumerate(root.iter("Group")):
        if not g.get("name") or g.get("name").startswith("slot"):
            g.set("name", "layer" + str(i))
    for node, path in [(root, "raw/watchface.xml"), (strings, "values/strings.xml")]:
        ET.indent(node, space="  ")
        for temp in node.iter("Template"):
            for p in temp:
                p.tail = None
        ET.ElementTree(node).write(res / path, encoding="unicode")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--personal",
        action="store_true",
        help="Embed private/*.jpg into APK resources, thumbnails and review images. Never distribute those outputs.",
    )
    build(parser.parse_args().personal)
    from review import generate

    generate()
