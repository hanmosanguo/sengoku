# 《戰國萬人敵－桶狹間之戰》官方網站

日文名暫定「戦国万人敵－桶狭間の戦い」。結構比照 EP1 官網（根目錄 `website/`），內容全部取自本案戰國版。
**狀態（2026-12-13）：網站已備妥，預定放 `hanmosanguo/sengoku`（GitHub Pages）；是否已上線以該倉庫為準。**

## 結構

| 路徑 | 說明 |
|---|---|
| `index.html`、`manual.html`、`support.html`、`privacy.html` | 產生出來的頁面（不要直接改） |
| `src/` | 模板（頁首、頁尾、四頁骨架） |
| `content/strings.json` | 全站字串（`ja`＋`zh-Hant`） |
| `content/units.json` | 敵兵、大將、英雄武技資料 |
| `content/pages/` | 支援、隱私權兩頁的內文（每語言一檔） |
| `content/manual/` | 說明書（由 `tools/sync_manual.py` 從 `port/i18n/help/` 複製） |
| `assets/` | 樣式、腳本、圖、動畫條、圖示、影片、字型 |
| `tools/` | 建置腳本 |
| `_shots/` | 遊戲截圖原檔與驗證截圖（不進 git） |

- 語言：日文（預設）＋繁體中文。瀏覽器語言是 `zh` 開頭才用繁中；`?lang=ja`、`?lang=zh-Hant` 可指定。
- 全部相對路徑，放 GitHub Pages 子路徑或根網域都可以。
- 沒有任何第三方腳本、追蹤、Cookie；字型、圖、影片都在本站。

## 建置

```sh
python3 tools/sync_manual.py     # 說明書原檔有改時
python3 tools/build_assets.py    # 圖／影片／字型（需要 Pillow、fonttools、brotli、ffmpeg）
python3 tools/build_pages.py     # 頁面（只用標準庫）
```

- 改了文字要重跑 `build_pages.py`，再跑 `build_assets.py fonts`（字型只收網站用到的字，新字不重跑會變成系統字型）。
- 字型原檔不在 repo：把 `LXGWWenKaiTC-Medium.ttf`、`KleeOne-SemiBold.ttf` 放到 `tools/font_src/`，或設環境變數 `NOBU_SITE_FONT_SRC`。
- 繁中副標字型（2026-12-14 使用者同意）：首頁主視覺的「桶狹間之戰」用芫荽 Iansui（SIL OFL），因為霞鶩文楷的「狹」小字像日文「狭」。`assets/fonts/iansui-sub5.woff2` 只有這五個字，由 `build_assets.py subfont` 從遊戲網頁版 `第一關_桶狹間之戰/素材/標題/subfont_zh-Hant.woff2` 複製（授權 `OFL-Iansui.txt`）；樣式只套 `.title .t2 [lang="zh-Hant"]`，沒載到退回霞鶩文楷。頁首小字、內文的「狹」沒換。
- 標題 logo（2026-12-14 定案 A 毛筆金箔）：首頁主視覺區的遊戲名是圖，`build_assets.py images` 產生 `assets/img/logo.<ja|zh-Hant>.webp`（2000 寬，取 `第一關_桶狹間之戰/美術候選/logo/_定案A/logo_<語言>_main.png`）與 `logo.<語言>_s.webp`（1000 寬，＝遊戲網頁版 `素材/標題/logo_<語言>.webp`）。只載目前語言那一張（`src/index.html` 的行內腳本＋`site.js applyLang`）；文字遊戲名仍在 `<h1>` 裡（給讀屏與搜尋引擎），圖載不到會退回文字。**只用主標圖**：副標圖（`*_sub`、`*_full`）的繁中「狹」被字型排成「狭」，不採用；副標「桶狹間之戰」照舊是文字。頁首小字、分頁標題、og 文字沒換；`og.jpg` 是純主視覺（沒有文字標題），沒有重出。
- 遊戲截圖：放 `_shots/game/<ja|zh-Hant>/<horde|tadakatsu|yoshimoto|omikuji|shrine|cards>.png`（1600×900），再跑 `build_assets.py shots`。

## 本機預覽與截圖驗證

```sh
python3 -m http.server 8931 --bind 127.0.0.1     # 只給人用瀏覽器看
```

**要用無頭瀏覽器截整頁圖時不要用 `python3 -m http.server`**：瀏覽器一次開很多連線它會掉連線（ERR_CONNECTION_RESET），CSS 背景的動畫條掉了不會重試，截出來的卡片是空的（2026-12-13 踩過）。改用連線佇列加大的伺服器，例如：

```python
import http.server, functools
class S(http.server.ThreadingHTTPServer): request_queue_size = 256
S(('127.0.0.1', 8931), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.')).serve_forever()
```

驗證要看：整頁網路失敗數為 0、每個 `.spr` 的背景圖有載入、兵種／大將卡逐格都有角色。

## 上線（GitHub Pages）

- 預定網址：https://hanmosanguo.github.io/sengoku/ （倉庫 `hanmosanguo/sengoku`，公開，main 根目錄，強制 HTTPS）。`tools/build_pages.py` 的 `SITE_URL` 已是這個網址（og:image、og:url、sitemap.xml、robots.txt 都由它產生；換網址只改那一行再重建）。
- 更新流程：在主 repo 改 `website/`、重建、commit → 到發佈用資料夾（外接 raid 的 `claude_work/<本案視窗名>/site_pub/`，是 `hanmosanguo/sengoku` 的 clone）清空舊檔後 `git -C <主 repo> archive HEAD <本案資料夾>/website | tar -x --strip-components=2` → 確認只有網站檔（沒有 `_shots/`、沒有遊戲專案其他檔、沒有金鑰）→ commit（作者 `hanmosanguo <hanmosanguo@users.noreply.github.com>`，不要用個人信箱）→ push。
- `gh` 要先 `gh auth switch -u hanmosanguo`，push 用 `git -c credential.helper= -c "credential.helper=!gh auth git-credential" push`（鑰匙圈存的是別的帳號，直接 push 會 403），推完切回原帳號。
- 只動 `hanmosanguo/sengoku`，不要碰 `hanmosanguo/hanmosanguo.github.io`（EP1 官網）。

## 上線後還要改的

1. **商店連結**：`assets/site.js` 的 `STORES.ios`（現在是 `null`＝「即將推出」），填 App Store 網址後按鈕自動變成下載連結。
2. **日文名**：「戦国万人敵」是暫定。定案若不同，改 `content/strings.json` 的 `game.name`、`meta.*`、`src/_head.html` 的 `og:site_name`、`content/pages/privacy.ja.html`，以及 `tools/sync_manual.py` 的對照。
3. **售價**：`content/strings.json` 的 `hero.meta`、`plat.*` 與 `content/pages/support.*.html` 寫的 NT$90、US$1 來自 `數值.json` 的 `試玩規則.銷售模式`；App Store 定價確定後要對一次。
4. **隱私權頁**：`content/pages/privacy.*.html` 依 `port/交接_移植.md` P4 段與 `PrivacyInfo.xcprivacy` 寫（AdMob 獎勵廣告、UMP、StoreKit、不接 ATT）。接了新的 SDK 或改了銷售模式要跟著改。
5. **Google 搜尋驗證檔**：沒有複製 EP1 的，要另外申請。
6. **社群帳號**：只放 Discord 與信箱（沿用 EP1）；本作沒有自己的社群帳號清單。
7. **說明書**：`tools/sync_manual.py` 會拿掉「網頁試玩版的廣告與付款皆為模擬」那句（官網專用，不動來源檔）；來源改寫後若腳本提示「沒有剛好命中一次」，要更新腳本裡的對照。

## 還沒放的東西

- 標題畫面、選將畫面截圖（遊戲內標題還是舊名）。
- 仍是漢風的圖：砦的友軍、七把神兵、銅錢元寶、部分技能圖示（「桶狹怒濤」用文字方塊代替）。
- 落武者骸兵沒有重畫的動畫條，只在文字裡提到。
- 最新消息區、系列作列。
