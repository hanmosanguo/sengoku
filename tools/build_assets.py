#!/usr/bin/env python3
"""《戰國萬人敵－桶狹間之戰》官網素材建置：切動畫條、圖示、主視覺、截圖、開場影片、字型子集。

用法（需要 Pillow、fonttools、brotli、ffmpeg）：
  python3 tools/build_assets.py            # 全部
  python3 tools/build_assets.py sprites    # 只做某一步：sprites icons images shots video fonts

只讀本案 本案 `第一關_桶狹間之戰/素材/`（戰國版；不讀 EP1 的 huangjin_assets），輸出到 `website/assets/`。
- shots：來源是用無頭瀏覽器在本案網頁版拍的 PNG，放在 `website/_shots/game/<ja|zh-Hant>/<id>.png`（不進 git；沒有就跳過）。
- fonts：原始字型不在 repo，依序找 環境變數 NOBU_SITE_FONT_SRC、下面 FONT_DIRS 幾個資料夾；找不到會說明要放哪兩個檔。
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image

W = Path(__file__).resolve().parents[1]          # website
CASE = W.parent                                   # 本案資料夾
SRC = CASE / '第一關_桶狹間之戰' / '素材'
RD = SRC / '重畫'
OUT = W / 'assets'
LANGS = ['ja', 'zh-Hant']

# id: (來源 sheet〔相對 素材/重畫〕, 格寬, 格高, 第幾列, 每格秒)
SPRITES = {
  'refugee': ('enemies/sheets/refugee_mob_walk_4dir_6f.png', 128, 160, 0, .13),
  'swordsman': ('enemies/sheets/yellow_turban_swordsman_walk_4dir_6f.png', 128, 160, 0, .13),
  'swordsman_red': ('enemies/sheets/yellow_turban_swordsman_red_walk_4dir_6f.png', 128, 160, 0, .13),
  'swordsman_silver': ('enemies/sheets/yellow_turban_swordsman_silver_walk_4dir_6f.png', 128, 160, 0, .13),
  'swordsman_gold': ('enemies/sheets/yellow_turban_swordsman_gold_walk_4dir_6f.png', 128, 160, 0, .13),
  'archer_red': ('enemies/sheets/yellow_turban_archer_red_walk_4dir_6f.png', 128, 160, 0, .13),
  'archer_silver': ('enemies/sheets/yellow_turban_archer_silver_walk_4dir_6f.png', 128, 160, 0, .13),
  'archer_gold': ('enemies/sheets/yellow_turban_archer_gold_walk_4dir_6f.png', 128, 160, 0, .13),
  'cavalry_silver': ('enemies/sheets/yellow_turban_cavalry_silver_walk_4dir_6f.png', 128, 160, 3, .13),
  'cavalry_gold': ('enemies/sheets/yellow_turban_cavalry_gold_walk_4dir_6f.png', 128, 160, 3, .13),
  'shield': ('enemies/sheets/yellow_turban_shield_walk_4dir_6f.png', 128, 160, 0, .13),
  'chain': ('enemies/sheets/yellow_turban_chain_walk_4dir_6f.png', 128, 160, 0, .13),
  'armored': ('enemies/sheets/yellow_turban_armored_blade_walk_4dir_6f.png', 128, 160, 0, .13),
  'sorcerer': ('enemies/sheets/yellow_turban_sorcerer_walk_4dir_6f.png', 128, 160, 0, .13),
  # 大將（檔名是 EP1 的槽位名，圖是 12/10–12 重畫的戰國武將）
  'matsui': ('bosses/deng_mao_v4/animations/walk/walk_4dir.png', 256, 320, 0, .13),
  'okabe': ('bosses/gao_sheng/animations/idle/idle_4dir.png', 256, 320, 0, .2),
  'asahina': ('bosses/zhang_liang_v3/animations/idle/idle_4dir.png', 256, 320, 0, .2),
  'sessai': ('bosses/zhang_bao/animations/idle/idle_4dir.png', 256, 320, 0, .2),
  'yoshimoto': ('bosses/zhang_jiao/animations/idle/idle_4dir.png', 256, 320, 0, .2),
  'kagemusha': ('bosses/hei_hu_zang/animations/idle/idle_4dir.png', 256, 320, 0, .2),
}
# 主角：每格一張 PNG（素材/<名>/走路/S_<i>.png，12 格、每格 55ms）
HEROES = {'shinsuke': ('新介', '走路', 'S', .055), 'tadakatsu': ('忠勝', '走路', 'S', .055)}

def _strip(frames, name, sec, meta):
  frames = [f for f in frames if f.getbbox()]
  bb = None
  for f in frames:
    b = f.getbbox()
    bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
  cw, ch = frames[0].size
  x0, y0, x1, y1 = max(0, bb[0] - 2), max(0, bb[1] - 2), min(cw, bb[2] + 2), min(ch, bb[3] + 2)
  fw, fh = x1 - x0, y1 - y0
  strip = Image.new('RGBA', (fw * len(frames), fh))
  for i, f in enumerate(frames): strip.paste(f.crop((x0, y0, x1, y1)), (i * fw, 0))
  strip.save(OUT / 'sprites' / f'{name}.webp', lossless=True, quality=100, method=6)
  meta[name] = {'w': fw, 'h': fh, 'n': len(frames), 'f': sec}
  print(name, fw, fh, len(frames))

def sprites():
  meta = {}
  (OUT / 'sprites').mkdir(parents=True, exist_ok=True)
  for sid, (p, cw, ch, row, sec) in SPRITES.items():
    im = Image.open(RD / p).convert('RGBA')
    _strip([im.crop((i * cw, row * ch, (i + 1) * cw, (row + 1) * ch)) for i in range(im.width // cw)], sid, sec, meta)
  for sid, (folder, act, d, sec) in HEROES.items():
    fs = sorted((SRC / folder / act).glob(f'{d}_*.png'), key=lambda p: int(p.stem.split('_')[1]))
    _strip([Image.open(f).convert('RGBA') for f in fs], sid, sec, meta)
  (OUT / 'sprites' / 'sprites.json').write_text(json.dumps(meta, indent=1))

# 圖示：只收已經重畫成戰國版的（素材/重畫/、素材/熱田神宮/）。id: 來源
ICONS = {
  # 毛利新介武技（桶狹怒濤的圖示還是舊圖，不收，網頁用文字方塊）
  'guren': 'hud/skill_icons_v2/feilong_64.png', 'kuruma': 'hud/skill_icons_v2/kanglong_64.png',
  'happo': '_comfy_candidates/_finished_preview/icons_skills_a/jianlong_s41000_64.png', 'jinari': 'hud/skill_icons_v2/weizhen_64.png',
  # 本多忠勝武技
  'sofu': 'zhao_yun/skill_icons/lihua_64px.png', 'kaeshi': 'zhao_yun/skill_icons/qijin_64px.png', 'tonbo': 'zhao_yun/skill_icons/fengming_64px.png',
  'gouu': 'zhao_yun/skill_icons/manqiang_64px.png', 'saiki': 'zhao_yun/skill_icons/shenglong_64px.png', 'tanegashima': 'zhao_yun/skill_icons/buwude_64px.png',
  # 砦
  'camp_infantry': 'camps_buildings/icons/infantry/camp_infantry_128px.png', 'camp_cavalry': 'camps_buildings/icons/cavalry/camp_cavalry_128px.png',
  'camp_archer': 'camps_buildings/icons/archer/camp_archer_128px.png',
  # 寶物
  'sweep': '_comfy_candidates/icons_p410/sweep_all/icon_64.png',
  'raikiri': '_comfy_candidates/_finished_preview/icons_divine_weapons_1/qinggang_s37102_64.png',
  'tonbokiri': '_comfy_candidates/_finished_preview/icons_divine_weapons_1/longdan_s37100_64.png',
  'amekirimaru': '_comfy_candidates/icons_p410/qinglong_blade/icon_64.png',
  'naginata': '_comfy_candidates/_finished_preview/icons_divine_weapons_0/fangtian_s37001_64.png',
  'gunbai': '_comfy_candidates/_finished_preview/icons_divine_weapons_2/yushan_s37200_64.png',
  'karakuri': '_comfy_candidates/_finished_preview/icons_divine_weapons_0/liannu_s37002_64.png',
  'gunin': '_comfy_candidates/_finished_preview/icons_divine_fix/yuxi_s47003_64.png',
  'mokuba': '_comfy_candidates/_finished_preview/icons_famous_horses/muniu_s33000_64.png',
  'sonshi': '_comfy_candidates/_finished_preview/icons_books_misc/book_camp_s40002_64.png',
  'hama': '_comfy_candidates/_finished_preview/icons_books_misc/book_dragon_s40002_64.png',
}

def icons():
  d = OUT / 'icons'; d.mkdir(parents=True, exist_ok=True)
  for k, p in ICONS.items():
    Image.open(RD / p).convert('RGBA').save(d / f'{k}.webp', lossless=True, method=6)
  t = Image.open(SRC / '熱田神宮/temple_levels/exterior_lv4.png').convert('RGBA'); t = t.crop(t.getbbox())
  t.thumbnail((144, 144), Image.LANCZOS); t.save(d / 'shrine.webp', quality=88, method=6)

def images():
  d = OUT / 'img'; d.mkdir(parents=True, exist_ok=True)
  ka = Image.open(SRC / '標題/key_art.jpg').convert('RGB')          # 1536×864
  ka.save(d / 'key_art.webp', quality=82, method=6)
  ka.resize((960, 540), Image.LANCZOS).save(d / 'key_art_s.webp', quality=80, method=6)
  og = ka.resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))   # og:image 1200×630
  og.save(d / 'og.jpg', quality=85)
  # 標題 logo（12/14 定案 A）：只用主標圖（副標圖的繁中「狹」被字型排成「狭」，不採用；副標照舊是網頁文字）。
  # 大張 2000×464 取定案原檔（高解析螢幕用）、小張 1000×232 取遊戲網頁版用的同一張。
  for l in LANGS:
    big = CASE / '第一關_桶狹間之戰/美術候選/logo/_定案A' / f'logo_{l}_main.png'
    small = SRC / '標題' / f'logo_{l}.webp'
    Image.open(big).convert('RGBA').save(d / f'logo.{l}.webp', quality=88, alpha_quality=100, method=6)
    (d / f'logo.{l}_s.webp').write_bytes(small.read_bytes())
  for who in ('shinsuke', 'tadakatsu'):
    p = Image.open(SRC / '頭像' / f'{who}.png').convert('RGBA')
    p.resize((176, 176), Image.LANCZOS).save(d / f'portrait_{who}.webp', quality=88, method=6)
  # favicon：毛利新介頭像
  p = Image.open(SRC / '頭像/shinsuke.png').convert('RGBA')
  for s, name in ((32, 'favicon-32.png'), (180, 'apple-touch-icon.png')):
    bg = Image.new('RGBA', p.size, (20, 14, 10, 255)); bg.alpha_composite(p)
    bg.resize((s, s), Image.LANCZOS).convert('RGB').save(d / name)
  # 工作室 Logo（原檔 assets/img/studio_logo.png 沿用 EP1 官網）
  lg = d / 'studio_logo.png'
  if lg.exists(): Image.open(lg).convert('RGBA').resize((240, 240), Image.LANCZOS).save(d / 'studio_logo.webp', quality=90, method=6)

SHOTS = ['horde', 'tadakatsu', 'yoshimoto', 'omikuji', 'shrine', 'cards']

def shots():
  d = OUT / 'img'; d.mkdir(parents=True, exist_ok=True); meta = {}
  for lang in LANGS:
    for sid in SHOTS:
      src = W / '_shots' / 'game' / lang / f'{sid}.png'
      if not src.exists(): print('（沒有截圖，跳過）', src); continue
      im = Image.open(src).convert('RGB')
      for wd, suf in ((1600, ''), (720, '_s')):
        im.resize((wd, round(im.height * wd / im.width)), Image.LANCZOS).save(d / f'shot_{sid}.{lang}{suf}.webp', quality=80, method=6)
      meta[sid] = [1600, round(im.height * 1600 / im.width)]
  (d / 'shots.json').write_text(json.dumps(meta))

def video():
  d = OUT / 'video'; d.mkdir(parents=True, exist_ok=True)
  for lang, name in (('ja', '片頭_日文.mp4'), ('zh-Hant', '片頭_中文.mp4')):
    src = SRC / '片頭' / name
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-c:v', 'libx264', '-crf', '31', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '80k', str(d / f'intro.{lang}.mp4')], check=True)
  subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '11', '-i', str(SRC / '片頭/片頭_日文.mp4'), '-frames:v', '1', '-q:v', '4', str(d / 'intro_poster.jpg')], check=True)

FONT_DIRS = [os.environ.get('NOBU_SITE_FONT_SRC'), str(W / 'tools' / 'font_src')]
FONTS = [('LXGWWenKaiTC-Medium.ttf', 'wenkai-tc-medium.woff2', 'zh-Hant'), ('KleeOne-SemiBold.ttf', 'klee-one-semibold.woff2', 'ja')]

def fonts():
  """標題字型子集：只收網站實際用到的字（四個頁面＋i18n.js）。日文用 Klee One、繁中用霞鶩文楷 TC；
  日文字型缺的漢字會退到霞鶩文楷（CSS 字型堆疊），所以兩個字型都收全站用字。"""
  from fontTools import subset
  from fontTools.ttLib import TTFont
  d = OUT / 'fonts'; d.mkdir(parents=True, exist_ok=True)
  from html.parser import HTMLParser
  VOID = {'meta', 'link', 'img', 'br', 'hr', 'input', 'source', 'track', 'wbr'}
  class P(HTMLParser):
    """依 data-lang 把頁面文字分到各語言；沒標語言的文字兩邊都算。"""
    def __init__(s): super().__init__(); s.stack = []; s.txt = {l: [] for l in LANGS}
    def handle_starttag(s, tag, attrs):
      a = dict(attrs)
      for l in LANGS:
        for k in ('content', 'alt', 'title', 'aria-label', 'placeholder'):
          if a.get(k): s.txt[l].append(a[k])
      if tag not in VOID: s.stack.append(a.get('data-lang'))
    def handle_endtag(s, tag):
      if tag not in VOID and s.stack: s.stack.pop()
    def handle_data(s, d):
      cur = next((x for x in reversed(s.stack) if x), None)
      for l in LANGS:
        if cur in (None, l): s.txt[l].append(d)
  ps = P()
  for p in sorted(W.glob('*.html')): ps.feed(p.read_text('utf-8')); ps.stack = []
  i18n = json.loads((W / 'assets/i18n.js').read_text('utf-8').split('window.HM_I18N=', 1)[1].rstrip().rstrip(';'))
  kana = ''.join(chr(c) for c in range(0x3041, 0x3097)) + ''.join(chr(c) for c in range(0x30A1, 0x30FF)) + 'ー・「」『』、。〔〕'
  names = '戰國萬人敵戦国万人敵桶狹間之戰桶狭間の戦い蒼曜遊戲工作室日本語繁體中文'
  per = {l: set(''.join(ps.txt[l])) | set(''.join(i18n[l].values())) | set(names) for l in LANGS}
  per['ja'] |= set(kana)
  for fn, out, lang in FONTS:
    chars = ''.join(sorted(per[lang]))
    src = next((Path(x) / fn for x in FONT_DIRS if x and (Path(x) / fn).exists()), None)
    if not src: sys.exit(f'找不到字型原檔 {fn}：請放到 {W / "tools" / "font_src"}/（或設 NOBU_SITE_FONT_SRC）。兩個字型都是 SIL OFL 1.1（霞鶩文楷 TC、Klee One）。')
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']
    f = subset.load_font(str(src), opt); s = subset.Subsetter(opt); s.populate(text=chars); s.subset(f)
    subset.save_font(f, str(d / out), opt)
    have = set(TTFont(str(d / out)).getBestCmap().keys())
    miss = [c for c in chars if ord(c) > 0x2E80 and ord(c) not in have]
    print(out, (d / out).stat().st_size, '缺字', len(miss), ''.join(miss)[:80])
  for lic in ('OFL-KleeOne.txt', 'OFL-LXGWWenKai.txt'):
    src = CASE / 'port/i18n/fonts' / lic
    if src.exists(): (d / lic).write_bytes(src.read_bytes())
  subfont()

def subfont():
  """首頁主視覺繁中副標「桶狹間之戰」專用字型（2026-12-14，芫荽 Iansui，SIL OFL）：直接用遊戲網頁版那個只有五個字的子集檔，不另外切。"""
  d = OUT / 'fonts'; d.mkdir(parents=True, exist_ok=True)
  src = CASE / '第一關_桶狹間之戰/素材/標題'
  for a, b in (('subfont_zh-Hant.woff2', 'iansui-sub5.woff2'), ('OFL-Iansui.txt', 'OFL-Iansui.txt')):
    (d / b).write_bytes((src / a).read_bytes()); print(b, (d / b).stat().st_size)

if __name__ == '__main__':
  steps = sys.argv[1:] or ['sprites', 'icons', 'images', 'shots', 'video', 'fonts']
  for s in steps: globals()[s]()
