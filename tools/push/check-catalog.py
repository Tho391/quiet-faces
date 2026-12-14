"""Check every built package, its default selection and validation token."""
from pathlib import Path
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, "tools")
from catalog import faces

directory = Path("bridge/src/main/assets/faces")
aapt = Path.home() / "Library/Android/sdk/build-tools/36.0.0/aapt"
assert len(faces) == 30 and len({item[1] for item in faces}) == 30
for idx, name, *_ in faces:
    for suffix, ink, font in [("", "0", "0"), ("_gold", "2", "1"), ("_ice", "3", "3")]:
        style = name.lower() + suffix
        apk = directory / f"{style}.apk"
        token = directory / f"{style}.token"
        assert apk.is_file() and apk.stat().st_size > 0, apk
        assert token.is_file() and token.read_text().strip(), token
        output = subprocess.check_output([str(aapt), "dump", "badging", str(apk)], text=True)
        with zipfile.ZipFile(apk) as archive:
            preview = archive.read("res/drawable-nodpi-v4/preview.png")
            phone_preview = (Path("phone/src/main/assets/looks") / f"{style}.png").read_bytes()
            assert preview == phone_preview, f"Preview mismatch: {style}"
            root = ET.fromstring(archive.read("res/raw/watchface.xml"))
            assert root.find("./UserConfigurations/ListConfiguration[@id='style']") is None, style
            assert root.find("./Scene/ListConfiguration[@id='style']") is None, style
            assert root.find(f"./Scene/Group[@name='{name}']") is not None, style
            assert all("[CONFIGURATION.style]" not in (expr.text or "") for expr in root.iter("Expression")), style
            assert root.find("./UserConfigurations/ColorConfiguration[@id='ink']").get("defaultValue") == ink, style
            assert root.find("./UserConfigurations/ListConfiguration[@id='typeface']").get("defaultValue") == font, style
        assert f"application-label:'Quiet Faces · {name}'" in output, style
        assert f"package: name='dev.quietfaces.phone.watchfacepush.{style}'" in output, style
print("Checked 90 signed packages, labels, selections, colors, fonts and validation tokens")
