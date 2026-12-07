import sys, os, json, math, wave, struct, base64, shutil, pathlib

KEYSTORE_B64 = """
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
"""


def die(msg):
    print('ERROR: ' + msg)
    sys.exit(1)


def prepare():
    for name, tail in (('index.html', '</html>'), ('native.js', '})();')):
        if not os.path.exists(name):
            die('الملف ' + name + ' مش موجود في الـ Repository')
        text = open(name, encoding='utf-8').read().rstrip()
        if not text.endswith(tail):
            die('الملف ' + name + ' ناقص أو اتقطع في الآخر. ارفعه تاني.')
    pathlib.Path('www').mkdir(exist_ok=True)
    shutil.copy('index.html', 'www/index.html')
    shutil.copy('native.js', 'www/native.js')
    pkg = {
        'name': 'study-planner', 'version': '1.0.0', 'private': True,
        'dependencies': {
            '@capacitor/android': '^6.2.0',
            '@capacitor/core': '^6.2.0',
            '@capacitor/local-notifications': '^6.1.0',
        },
        'devDependencies': {'@capacitor/cli': '^6.2.0'},
    }
    json.dump(pkg, open('package.json', 'w'), indent=2)
    cfg = {'appId': 'com.studyplanner.app', 'appName': 'منظم المذاكرة',
           'webDir': 'www', 'backgroundColor': '#EEF1F6'}
    json.dump(cfg, open('capacitor.config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('prepare ok')


def android():
    from PIL import Image, ImageDraw
    BLUE = (36, 71, 200); NAVY = (22, 33, 58); AMBER = (242, 184, 75); WHITE = (255, 255, 255)
    res = pathlib.Path('android/app/src/main/res')

    def glyph(size, bg=None, shape='none'):
        S = size * 4
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if bg:
            if shape == 'round':
                d.ellipse([0, 0, S - 1, S - 1], fill=bg)
            elif shape == 'square':
                d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=bg)
            else:
                d.rectangle([0, 0, S, S], fill=bg)
        g = S * 0.56
        x0 = (S - g) / 2; y0 = (S - g) / 2 + S * 0.01
        x1 = x0 + g; y1 = y0 + g * 0.94
        r = g * 0.14
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=WHITE)
        d.rounded_rectangle([x0, y0, x1, y0 + g * 0.26], radius=r, fill=AMBER)
        d.rectangle([x0, y0 + g * 0.16, x1, y0 + g * 0.26], fill=AMBER)
        for fx in (0.28, 0.72):
            cx = x0 + g * fx
            d.rounded_rectangle([cx - g * 0.04, y0 - g * 0.08, cx + g * 0.04, y0 + g * 0.12], radius=g * 0.04, fill=NAVY)
        w = max(2, int(g * 0.085))
        pts = [(x0 + g * 0.26, y0 + g * 0.62), (x0 + g * 0.43, y0 + g * 0.78), (x0 + g * 0.76, y0 + g * 0.45)]
        d.line(pts, fill=BLUE, width=w, joint='curve')
        for p in (pts[0], pts[2]):
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=BLUE)
        return im.resize((size, size), Image.LANCZOS)

    dens = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}
    for name, (leg, fg) in dens.items():
        out = res / ('mipmap-' + name)
        out.mkdir(parents=True, exist_ok=True)
        glyph(leg, BLUE + (255,), 'square').save(out / 'ic_launcher.png')
        glyph(leg, BLUE + (255,), 'round').save(out / 'ic_launcher_round.png')
        glyph(fg).save(out / 'ic_launcher_foreground.png')
    (res / 'values' / 'ic_launcher_background.xml').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#2447C8</color>\n</resources>\n',
        encoding='utf-8')

    for p in sorted(res.glob('drawable*/splash.png')):
        w, h = Image.open(p).size
        im = Image.new('RGB', (w, h), NAVY)
        s = int(min(w, h) * 0.32)
        ic = glyph(s, BLUE + (255,), 'square')
        im.paste(ic, ((w - s) // 2, (h - s) // 2), ic)
        im.save(p)

    sr = 44100
    buf = [0.0] * int(sr * 8.0)
    for rnd in range(5):
        t0 = rnd * 1.6
        for f, off in [(784, 0.0), (988, 0.22), (1175, 0.44), (1568, 0.66)]:
            start = int((t0 + off) * sr)
            for i in range(int(0.9 * sr)):
                if start + i >= len(buf):
                    break
                t = i / sr
                env = math.exp(-4.5 * t) * min(1.0, i / (0.01 * sr))
                buf[start + i] += 0.42 * env * (math.sin(2 * math.pi * f * t) + 0.35 * math.sin(4 * math.pi * f * t))
    peak = max(abs(x) for x in buf)
    scale = 0.8 / peak if peak > 0.8 else 1.0
    raw = res / 'raw'
    raw.mkdir(parents=True, exist_ok=True)
    with wave.open(str(raw / 'alarm.wav'), 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, x * scale)) * 32767)) for x in buf))

    mf = pathlib.Path('android/app/src/main/AndroidManifest.xml')
    s = mf.read_text(encoding='utf-8')
    perms = ['POST_NOTIFICATIONS', 'SCHEDULE_EXACT_ALARM', 'USE_EXACT_ALARM', 'RECEIVE_BOOT_COMPLETED', 'VIBRATE', 'WAKE_LOCK']
    add = ''.join('    <uses-permission android:name="android.permission.%s" />\n' % p
                  for p in perms if 'android.permission.' + p not in s)
    mf.write_text(s.replace('</manifest>', add + '</manifest>'), encoding='utf-8')

    kd = pathlib.Path.home() / '.android'
    kd.mkdir(exist_ok=True)
    (kd / 'debug.keystore').write_bytes(base64.b64decode(''.join(KEYSTORE_B64.split())))
    print('android ok')


if __name__ == '__main__':
    {'prepare': prepare, 'android': android}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: die('use: prepare | android'))()
