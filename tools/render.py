"""카드뉴스 첫 화면(.wrap) 이미지를 만든다.
사용: python3 tools/render.py <page.html> <out.jpg> <jeju|food>
- 글꼴은 npm @fontsource 패키지로 로컬 설치해 쓴다(구글 웹폰트는 샌드박스에서 못 받음).
- 폭 560px(카드 520px)로 2배 렌더 후 폭 590px JPEG로 줄인다(기존 메일 이미지와 같은 폭).
- 표준출력 첫 줄: updated=<cards-data의 updated 값>
"""
import os, re, sys, subprocess
from PIL import Image
from playwright.sync_api import sync_playwright

src, out, kind = sys.argv[1], sys.argv[2], sys.argv[3]
FONTS = {
    'jeju': [('noto-serif-kr', 900), ('noto-sans-kr', 400), ('noto-sans-kr', 500), ('noto-sans-kr', 700), ('noto-sans-kr', 900)],
    'food': [('black-han-sans', 400), ('ibm-plex-sans-kr', 400), ('ibm-plex-sans-kr', 500), ('ibm-plex-sans-kr', 700), ('ibm-plex-mono', 500)],
}[kind]
NEED = {'jeju': ['Noto Serif KR', 'Noto Sans KR'], 'food': ['Black Han Sans', 'IBM Plex Sans KR', 'IBM Plex Mono']}[kind]
WORK = '/tmp/cardnews-render'
os.makedirs(WORK, exist_ok=True)
FD = os.path.join(WORK, 'node_modules', '@fontsource')
pkgs = sorted({n for n, _ in FONTS})
if not all(os.path.isdir(os.path.join(FD, n)) for n in pkgs):
    subprocess.run(['npm', 'i', '--silent', '--prefix', WORK] + ['@fontsource/' + n for n in pkgs], check=True)

s = open(src, encoding='utf-8').read()
m = re.search(r'"updated"\s*:\s*"([^"]+)"', s)
print('updated=' + (m.group(1) if m else ''))
s = re.sub(r'<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>', '', s)
links = ''.join(f'<link rel="stylesheet" href="file://{FD}/{n}/{w}.css">' for n, w in FONTS)
s = re.sub(r'(<head[^>]*>)', lambda mm: mm.group(1) + links, s, count=1) if re.search(r'<head[^>]*>', s[:3000]) else links + s
tmp = os.path.join(WORK, '_page.html')
open(tmp, 'w', encoding='utf-8').write(s)

png = os.path.join(WORK, '_shot.png')
with sync_playwright() as p:
    exe = '/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None
    b = p.chromium.launch(args=['--allow-file-access-from-files'], **({'executable_path': exe} if exe and os.path.isfile(exe) else {}))
    pg = b.new_page(viewport={'width': 560, 'height': 1000}, device_scale_factor=2, color_scheme='light', reduced_motion='reduce')
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + tmp)
    pg.wait_for_timeout(2500)
    fams = pg.evaluate("[...new Set([...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family))]")
    bb = pg.locator('.wrap').bounding_box()
    mg = 20
    pg.screenshot(path=png, clip={'x': max(0, bb['x'] - mg), 'y': max(0, bb['y'] - mg), 'width': bb['width'] + 2 * mg, 'height': bb['height'] + 2 * mg})
    b.close()
missing = [f for f in NEED if f not in fams]
print('fonts_missing=' + ','.join(missing))
print('js_errors=' + ' | '.join(errs))
im = Image.open(png).convert('RGB')
w = 590
im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
im.save(out, 'JPEG', quality=90, optimize=True)
print('saved=' + out, im.size)
if missing:
    sys.exit(2)
