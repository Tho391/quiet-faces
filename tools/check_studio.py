"""Run after generation. These are XML simulation checks, not Wear OS instrumentation."""

from itertools import combinations
from review import Review, out, ET, Image
from catalog import faces, collections, motion

r = Review()
assert len(faces) == len(set(f[0] for f in faces)) == len(collections) * 3 == 30
xml = ET.parse(out.parent / "raw/watchface.xml")
assert len(xml.findall("Scene/ComplicationSlot")) == 4
assert not xml.findall(".//Launch")
assert len(xml.findall(".//AnimationController")) == len(motion)
assert not xml.findall(".//SecondHand")
for item in xml.iter():
    for key in ["resource", "icon"]:
        name = item.get(key)
        if name and not name.startswith("["):
            assert any(out.glob(name + ".*")), name
    if item.tag == "AnimationController":
        assert item.get("repeat") == "FALSE" and item.get("play") == "ON_VISIBLE"
for n in motion:
    im = Image.open(out / ("motion_" + n.lower() + ".gif"))
    assert "loop" not in im.info
    ms = 0
    for frame in range(im.n_frames):
        im.seek(frame)
        ms += im.info["duration"]
    assert 300 <= ms <= 1200
for idx, n, *_ in faces:
    for hour, minute in [
        (0, 0),
        (1, 11),
        (8, 8),
        (10, 8),
        (11, 11),
        (12, 59),
        (20, 8),
        (23, 59),
    ]:
        im = r.render(idx, hour, minute, charging=True, sides=("12345", "12345"))
        for value, (x, y, a, b) in r.bounds:
            assert y > 52 and all(
                (i - 225) ** 2 + (j - 225) ** 2 < 225**2 for i in (x, a) for j in (y, b)
            ), (n, value)
        for (v, (x, y, a, b)), (u, (i, j, k, l)) in combinations(r.bounds, 2):
            assert min(a, k) <= max(i, x) or min(b, l) <= max(j, y), (n, v, u)
    for b in (100, 71, 20, 5, 0):
        r.render(idx, battery=b, heart=0)
        if n == "Pulse":
            assert "— bpm" in [v for v, _ in r.bounds]
        if b <= 15:
            assert (
                r.render(idx, battery=b).tobytes()
                == r.render(idx, battery=b, power=1).tobytes()
            )
    for a in range(3):
        im = r.render(idx, ambient=True, aod=a)
        assert (
            im.getbbox()
            and im.tobytes()
            == r.render(idx, ambient=True, aod=a, motion=1, frame=5).tobytes()
        )
    for f in range(4):
        assert r.render(idx, typeface=f).getbbox()
    assert r.render(idx, ride="TRUE").getbbox()
    if n in motion:
        assert r.render(idx, motion=1, frame=5).tobytes() != r.render(idx).tobytes()
        assert (
            r.render(idx, motion=1, power=1, frame=5).tobytes()
            == r.render(idx, power=1).tobytes()
        )
print("30 styles passed XML simulation checks")
