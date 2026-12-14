"""Stable style key, title, time regions (format, centre, size, ink), default treatment, function."""

collections = [
    "Everyday",
    "Energy & Endurance",
    "Health & Activity",
    "Outdoor & Lifestyle",
    "Technology & Utility",
    "Art & Personality",
    "Emotion",
    "Avant-garde",
    "Life & Time",
    "Prestige",
]


def line(y, size, ink=0, x=225):
    return [("hh:mm", x, y, min(round(size * 1.1), 120), ink)]


faces = [
    (4, "Noir", line(218, 108), "serif", "Hairline dial · date and power"),
    (
        15,
        "Stack",
        [("hh", 225, 167, 126, 0), ("mm", 225, 280, 126, 2)],
        "bold",
        "Oversized vertical readout",
    ),
    (
        60,
        "Agenda",
        line(179, 88),
        "bold",
        "Calendar card · choose next event in top slot",
    ),
    (61, "Endurance", line(163, 76), "normal", "Radial charge and large percent"),
    (62, "Stealth", line(225, 78), "light", "Bare time · Detailed restores slots"),
    (21, "Reserve", line(182, 92), "bold", "Segmented charge gauge and charging state"),
    (3, "Mint", line(208, 110, 3), "bold", "Steps and step goal arc"),
    (63, "Pulse", line(173, 82), "light", "Heart rate source when positive"),
    (
        64,
        "Momentum",
        line(167, 78),
        "bold",
        "Steps and power bars · choose activity minutes at left",
    ),
    (16, "Apex", line(253, 95), "bold", "Contour range · choose outdoor data at right"),
    (
        65,
        "Atmos",
        line(256, 82, 2, 200),
        "normal",
        "Sky illustration · choose weather at left and right",
    ),
    (
        32,
        "Meridian",
        line(213, 80),
        "light",
        "Globe · second clock with five city choices",
    ),
    (
        18,
        "Beacon",
        [("hh", 145, 218, 99, 0), ("mm", 305, 218, 99, 2)],
        "bold",
        "Telemetry brackets and charge",
    ),
    (30, "Terminal", line(215, 82, 3, 222), "mono", "Console prompt and power readout"),
    (31, "Matrix", line(208, 90), "bold", "Four provider cells"),
    (33, "Canvas", line(262, 76, 0, 210), "normal", "Curve gallery or local image"),
    (37, "Heritage", [], "hands", "Two lance hands and engraved dial"),
    (7, "Retro", line(218, 98, 3), "lcd", "Seven segment LCD"),
    (38, "Solace", line(206, 80), "serif", "Water rings and enso"),
    (50, "Eclipse", line(258, 87), "light", "Rim light and dark disc"),
    (52, "Reverie", line(275, 70), "serif", "Layered valley and floating island"),
    (
        36,
        "Monolith",
        [("hh", 143, 208, 142, 0), ("mm", 310, 236, 115, 4)],
        "bold",
        "Offset architectural blocks",
    ),
    (
        66,
        "Kinetic",
        [("hh", 148, 226, 63, 4), ("mm", 287, 220, 124, 0)],
        "bold",
        "Rotating hour index and dominant minutes",
    ),
    (
        35,
        "Fragment",
        [("hh", 154, 173, 92, 2), ("mm", 293, 269, 94, 0)],
        "bold",
        "Diagonal split",
    ),
    (
        67,
        "Chronicle",
        line(274, 64),
        "serif",
        "Memory frame · select milestone provider above",
    ),
    (
        68,
        "Focus",
        line(222, 84, 4),
        "normal",
        "Single interval dial · choose timer above",
    ),
    (0, "Rhythm", line(183, 91), "normal", "24-hour track and moving day marker"),
    (34, "Titan", line(222, 100), "bold", "Machined bezel with inset bolts"),
    (51, "Prism", line(266, 78), "light", "Faceted optical sculpture"),
    (1, "Astral", line(206, 83, 4), "serif", "Orbit chart and platform moon phase"),
]
motion = {
    "Solace": "Breathe",
    "Eclipse": "Emergence",
    "Reverie": "Awakening",
    "Kinetic": "Mechanical Shift",
    "Fragment": "Assemble",
    "Prism": "Refraction",
}
moods = {"Solace", "Eclipse", "Reverie", "Prism", "Atmos", "Rhythm"}
