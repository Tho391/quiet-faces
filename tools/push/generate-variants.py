"""Create deterministic WFF resource trees with a different initial style."""
import shutil
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from catalog import faces
from review import Review

review = Review()

source = Path("app/src/main/res")
target = Path(sys.argv[1])
requested = sys.argv[2] if len(sys.argv) > 2 else None
base, _, preset = (requested or "").partition("_")
presets = {"": (0, 0), "gold": (2, 1), "ice": (3, 3)}
if requested and preset not in presets:
    raise ValueError("Unknown appearance preset")

target.mkdir(parents=True, exist_ok=True)
for style_id, name, *_ in faces:
    if requested and name.lower() != base:
        continue
    variant = target / (requested or name.lower())
    shutil.copytree(source, variant, dirs_exist_ok=True)
    path = variant / "raw/watchface.xml"
    tree = ET.parse(path)
    # Samsung can omit a one-option configuration from saved state. A pushed
    # package is already one face, so bake the style into its scene and rules.
    user_config = tree.find("./UserConfigurations")
    option = user_config.find("./ListConfiguration[@id='style']")
    user_config.remove(option)
    ink, typeface = presets[preset]
    user_config.find("./ColorConfiguration[@id='ink']").set("defaultValue", str(ink))
    user_config.find("./ListConfiguration[@id='typeface']").set("defaultValue", str(typeface))
    scene = tree.find("./Scene")
    styles = scene.find("./ListConfiguration[@id='style']")
    selected = next(child for child in styles if child.get("id") == str(style_id))
    index = list(scene).index(styles)
    scene.remove(styles)
    for child in list(selected):
        selected.remove(child)
        scene.insert(index, child)
        index += 1
    pattern = re.compile(r'\[CONFIGURATION\.style\]\s*(==|!=)\s*"([^"]+)"')
    for expr in tree.iter("Expression"):
        if expr.text:
            def replace(match):
                equal = match.group(2) == str(style_id)
                if match.group(1) == "!=":
                    equal = not equal
                return "(1 == 1)" if equal else "(1 == 0)"
            expr.text = pattern.sub(replace, expr.text)
    strings = variant / "values/strings.xml"
    labels = ET.parse(strings)
    labels.find("./string[@name='app_name']").text = "Quiet Faces · " + name
    labels.write(strings, encoding="unicode")
    review.render(style_id, ink=ink, typeface=typeface).save(variant / "drawable-nodpi/preview.png")
    ET.indent(tree, space="  ")
    tree.write(path, encoding="unicode")
print(f"Created {len(faces)} style resource trees in {target}")
