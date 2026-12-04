"""Patch the freshly generated Capacitor Android project: permissions, launcher icon, colours, version."""
import os, re, sys, shutil
from PIL import Image

A = 'android/app/src/main'
build = sys.argv[1] if len(sys.argv) > 1 else '1'

# 1. Manifest: microphone permission + speech-recognition service visibility (Android 11+)
mp = os.path.join(A, 'AndroidManifest.xml')
m = open(mp, encoding='utf-8').read()
if 'RECORD_AUDIO' not in m:
    m = m.replace('<application', '<uses-permission android:name="android.permission.RECORD_AUDIO" />\n    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />\n    <queries><intent><action android:name="android.speech.RecognitionService" /></intent></queries>\n    <application', 1)
open(mp, 'w', encoding='utf-8').write(m)

# 2. Launcher icon: replace adaptive XML icons with generated PNGs
src = Image.open('www/icon-512.png')
res = os.path.join(A, 'res')
shutil.rmtree(os.path.join(res, 'mipmap-anydpi-v26'), ignore_errors=True)
for d, px in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]:
    p = os.path.join(res, 'mipmap-' + d)
    os.makedirs(p, exist_ok=True)
    for n in ('ic_launcher.png', 'ic_launcher_round.png', 'ic_launcher_foreground.png'):
        src.resize((px, px), Image.LANCZOS).save(os.path.join(p, n))

# 3. Dark splash / launcher background
for f in ('values/ic_launcher_background.xml',):
    fp = os.path.join(res, f)
    if os.path.exists(fp):
        t = open(fp).read()
        t = re.sub(r'(<color name="ic_launcher_background">)[^<]*', r'\1#050A14', t)
        open(fp, 'w').write(t)

# 4. Version
gp = 'android/app/build.gradle'
g = open(gp).read()
g = re.sub(r'versionCode\s+\d+', 'versionCode ' + build, g)
g = re.sub(r'versionName\s+"[^"]*"', 'versionName "1.0.' + build + '"', g)
open(gp, 'w').write(g)
print('android project patched, build', build)
