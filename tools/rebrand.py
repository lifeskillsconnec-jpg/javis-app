"""TITUN identity, applied after the verified JAVIS file is assembled. Fails loudly if a required pattern is missing."""
import json, os
from PIL import Image
W = 'www'
p = os.path.join(W, 'index.html')
t = open(p, encoding='utf-8').read()

def sub(a, b, must=False):
    global t
    if must and a not in t:
        raise SystemExit('rebrand: pattern missing: ' + a)
    t = t.replace(a, b)

for a, b in [('#19e3ff', '#ff6a00'), ('#2b7bff', '#ffb000'), ('#050a14', '#090b10'), ('#0a1424', '#171b22'),
             ('#0a1a2c', '#1d222b'), ('#0b2347', '#3a2308'), ('#12394d', '#3a2a1c'), ('#d8f6ff', '#f5f3ef'),
             ('#6f93a8', '#a39a8c'), ('#0b2038', '#1f1408'), ('#02060c', '#050506'), ('#3dffb0', '#ffd166')]:
    sub(a, b, a == '#19e3ff')
sub('(?:javis|jarvis|jarvas|javes)', '(?:titun|tytan|titan|javis|jarvis|jarvas|javes)', True)
sub('JAVIS // CORE', 'TITUN // JAVIS')
sub('<title>JAVIS</title>', '<title>TITUN</title>', True)
sub('JAVIS CORE ........ ONLINE', 'TITUN CORE ....... ONLINE')
sub('Hey Javis', 'Hey Titun')
sub('Javis online.', 'Titun online.')
open(p, 'w', encoding='utf-8').write(t)

mp = os.path.join(W, 'manifest.json')
m = json.load(open(mp))
m.update(name='TITUN', short_name='TITUN', description='TITUN - voice-first AI operating system (JAVIS core)', background_color='#090B10', theme_color='#090B10')
json.dump(m, open(mp, 'w'), indent=1)

cp = 'capacitor.config.json'
c = json.load(open(cp))
c.update(appName='TITUN', backgroundColor='#090B10')
json.dump(c, open(cp, 'w'), indent=1)

for f in ('icon-192.png', 'icon-512.png', 'icon-maskable-512.png'):  # cyan 187deg -> orange 26deg
    fp = os.path.join(W, f)
    h, s, v = Image.open(fp).convert('RGB').convert('HSV').split()
    Image.merge('HSV', (h.point(lambda x: (x + 141) % 256), s, v)).convert('RGB').save(fp)
print('TITUN identity applied')
exec(open('tools/providers.py', encoding='utf-8').read())
