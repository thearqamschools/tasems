#!/bin/sh
# Builds TASEMS-Staff.apk with Ubuntu's Android tools (apt: aapt apksigner android-sdk-platform-23 dalvik-exchange
# zipalign) and a JDK. Usage: sh build_apk.sh <keystore> <store password> [out.apk]
# Keep the keystore safe: every later version must be signed with the same key, or phones refuse the update.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
KEYSTORE=$1; PASS=$2; OUT=${3:-$HERE/build/TASEMS-Staff.apk}
JAR=/usr/lib/android-sdk/platforms/android-23/android.jar
B=$HERE/build; rm -rf "$B"; mkdir -p "$B/gen" "$B/classes" "$B/res/drawable-mdpi" "$B/res/drawable-hdpi" "$B/res/drawable-xhdpi" "$B/res/drawable-xxhdpi" "$B/res/drawable-xxxhdpi"
cp -r "$HERE/res/values" "$B/res/"
python3 - "$HERE/../../static/img/arqam-logo-512.png" "$B/res" <<'PY'
import sys
from PIL import Image
src = Image.open(sys.argv[1]).convert("RGBA")
for folder, size in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(src.resize((size, size), Image.LANCZOS), (0, 0))
    canvas.save(f"{sys.argv[2]}/drawable-{folder}/ic_launcher.png")
# R74: the small white notification icon (Android shows only its shape): a bell
from PIL import ImageDraw
for folder, size in (("mdpi", 24), ("hdpi", 36), ("xhdpi", 48), ("xxhdpi", 72), ("xxxhdpi", 96)):
    big = size * 4
    icon = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(icon)
    w = (255, 255, 255, 255)
    d.ellipse((big * 0.44, big * 0.06, big * 0.56, big * 0.18), fill=w)
    d.pieslice((big * 0.2, big * 0.12, big * 0.8, big * 0.72), 180, 360, fill=w)
    d.rectangle((big * 0.2, big * 0.42, big * 0.8, big * 0.70), fill=w)
    d.polygon([(big * 0.1, big * 0.78), (big * 0.2, big * 0.66), (big * 0.8, big * 0.66), (big * 0.9, big * 0.78)], fill=w)
    d.ellipse((big * 0.4, big * 0.78, big * 0.6, big * 0.94), fill=w)
    icon.resize((size, size), Image.LANCZOS).save(f"{sys.argv[2]}/drawable-{folder}/ic_notify.png")
PY
aapt package -f -m -J "$B/gen" -M "$HERE/AndroidManifest.xml" -S "$B/res" -A "$HERE/assets" -I "$JAR" -F "$B/unsigned.apk"
javac -nowarn -source 8 -target 8 -bootclasspath "$JAR" -d "$B/classes" $(find "$HERE/src" "$B/gen" -name '*.java') 2>&1 | grep -v "^warning" || true
dalvik-exchange --dex --output="$B/classes.dex" "$B/classes"
(cd "$B" && aapt add unsigned.apk classes.dex >/dev/null)
zipalign -f -p 4 "$B/unsigned.apk" "$B/aligned.apk"
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$PASS" --key-pass "pass:$PASS" --out "$OUT" "$B/aligned.apk"
apksigner verify --print-certs "$OUT" | head -3
echo "Built: $OUT"
