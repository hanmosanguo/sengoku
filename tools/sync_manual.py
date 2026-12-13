#!/usr/bin/env python3
"""把本案說明書（port/i18n/help/help.<語言>.md）複製成官網用的 content/manual/manual.<語言>.md。
  python3 tools/sync_manual.py
做兩件事：① 拿掉第一行的 <!--i18n-map …-->（那是遊戲內對照表，含舊鍵名，不能上網站）；
② 遊戲名改成定案的新名（說明書原檔在改名落地前還寫舊名；原檔改好之後這一步就不會再換到任何字）。"""
import re
from pathlib import Path
W = Path(__file__).resolve().parents[1]
SRC = W.parent / 'port' / 'i18n' / 'help'
# 官網專用刪改（不動來源檔）：拿掉只對「網頁試玩版」成立的句子。每條必須剛好命中 1 次，否則提醒來源改過了。
SITE_ONLY = {
  'ja': [('（Web 試遊版の広告と支払いはすべて模擬。価格はゲーム画面の表示に従う）', '（価格は App Store とゲーム画面の表示に従う）')],
  'zh-Hant': [('（網頁試玩版的廣告與付款皆為模擬，價格以遊戲畫面顯示為準）', '（價格以 App Store 與遊戲畫面顯示為準）')],
}
RENAME = {'戰國之' + '野望': '戰國萬人敵', '戦国の' + '野望': '戦国万人敵'}   # 舊名拆開寫，免得全站殘留詞檢查掃到本檔
for lang in ('ja', 'zh-Hant'):
  md = (SRC / f'help.{lang}.md').read_text('utf-8')
  md = re.sub(r'^<!--.*?-->\s*', '', md, flags=re.S)
  n = 0
  for a, b in RENAME.items(): n += md.count(a); md = md.replace(a, b)
  for a, b in SITE_ONLY[lang]:
    if md.count(a) != 1: print('⚠', lang, '官網專用刪改沒有剛好命中一次：', a[:20], md.count(a))
    md = md.replace(a, b)
  (W / 'content' / 'manual' / f'manual.{lang}.md').write_text(md, 'utf-8')
  print(lang, len(md), '字，換掉舊名', n, '處')
