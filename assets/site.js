/* =====================================================================
 * 戰國萬人敵－桶狹間之戰 官網設定 —— 改這裡就全站生效
 * ===================================================================== */

// 工作室名稱（沿用：蒼曜遊戲工作室／AzureHalo Studio；繁中與日文都用同一個名字）
const STUDIO = { zh: '蒼曜遊戲工作室', ja: '蒼曜遊戲工作室' };

// 商店連結：null＝顯示「即將推出」；填入網址後該平台按鈕自動變成可點的「前往商店」
const STORES = {
  ios: null,     // 例：'https://apps.apple.com/app/idXXXXXXXXX'（iPhone／iPad）
};

const SITE = {
  discord: 'https://discord.gg/j6zhhXjq9u',
  email: 'hanmosanguo@gmail.com',
  year: 2026,
};

/* ===================================================================== */
(function () {
  'use strict';
  const LANGS = ['ja', 'zh-Hant'];
  const doc = document.documentElement;
  const I = window.HM_I18N || null;

  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function t(key, lang) { const d = I && (I[lang] || I['ja']); return (d && d[key]) || ''; }

  function applyLang(lang) {
    if (LANGS.indexOf(lang) < 0) lang = 'ja';
    doc.lang = lang;
    // 標題與描述
    const pg = (document.querySelector('meta[name="hm-page"]') || {}).content || 'index';
    const titleKey = { index: 'meta.title', manual: 'manual.title', support: 'support.title', privacy: 'privacy.title' }[pg];
    if (I && titleKey) {
      let title = t(titleKey, lang);
      if (pg !== 'index') title += '｜' + t('game.name', lang) + '－' + t('game.chapter', lang);
      document.title = title;
      const md = document.querySelector('meta[name="description"]'); if (md) md.content = t('meta.desc', lang);
    }
    // 屬性翻譯：data-i18n-attr="aria-label:key;title:key2"
    if (I) document.querySelectorAll('[data-i18n-attr]').forEach(el => {
      el.getAttribute('data-i18n-attr').split(';').forEach(pair => { const [a, k] = pair.split(':'); if (a && k) el.setAttribute(a.trim(), t(k.trim(), lang)); });
    });
    // 標題 logo：只載目前語言那一張（另一語的 <img> 沒有 src，換語言時才補上）；載不到時 <img onerror> 會加 .nologo 退回文字
    document.querySelectorAll('img[data-logo]').forEach(im => {
      if (im.getAttribute('data-lang') !== lang || im.getAttribute('src')) return;
      im.setAttribute('srcset', im.getAttribute('data-srcset')); im.setAttribute('src', im.getAttribute('data-src'));
    });
    // 語言按鈕
    document.querySelectorAll('[data-setlang]').forEach(b => b.setAttribute('aria-pressed', String(b.getAttribute('data-setlang') === lang)));
    // 工作室名稱
    const sn = lang === 'ja' ? (STUDIO.ja || STUDIO.zh) : STUDIO.zh;
    document.querySelectorAll('[data-studio]').forEach(el => { el.textContent = sn; });
    // 開場影片：換語言時把另一語的那支停掉
    document.querySelectorAll('video[data-vlang]').forEach(v => { if (v.getAttribute('data-vlang') !== lang && !v.paused) v.pause(); });
  }

  function setLang(lang) {
    store('sm_lang', lang); applyLang(lang);
    try { const u = new URL(location.href); if (u.searchParams.has('lang')) { u.searchParams.set('lang', lang); history.replaceState(null, '', u); } } catch (e) {}
  }

  document.addEventListener('DOMContentLoaded', function () {
    applyLang(doc.lang);
    document.querySelectorAll('[data-setlang]').forEach(b => b.addEventListener('click', () => setLang(b.getAttribute('data-setlang'))));

    // 連結、信箱、年份
    document.querySelectorAll('a[data-discord]').forEach(a => { a.href = SITE.discord; });
    document.querySelectorAll('a[data-email]').forEach(a => { a.href = 'mailto:' + SITE.email; if (!a.children.length && a.textContent.indexOf('@') >= 0) a.textContent = SITE.email; else a.querySelectorAll('span').forEach(sp => { if (sp.textContent.indexOf('@') >= 0) sp.textContent = SITE.email; }); });
    document.querySelectorAll('[data-year]').forEach(el => { el.textContent = SITE.year; });

    // 商店按鈕
    document.querySelectorAll('[data-store]').forEach(el => {
      const url = STORES[el.getAttribute('data-store')];
      if (!url) return;
      const a = document.createElement('a');
      a.className = el.className; a.href = url; a.rel = 'noopener'; a.target = '_blank';
      a.innerHTML = el.innerHTML; el.replaceWith(a);
      const s = a.querySelector('.ps'); if (s) { s.setAttribute('data-i18n', 'plat.get'); s.innerHTML = LANGS.map(l => '<span data-lang="' + l + '" lang="' + l + '">' + t('plat.get', l) + '</span>').join(''); }
    });

    // 說明書目錄：窄螢幕預設收合
    if (innerWidth < 1000) document.querySelectorAll('.toc details[open]').forEach(d => d.removeAttribute('open'));

    // 手機選單
    const top = document.querySelector('.top'), mb = document.querySelector('.menu-btn');
    if (top && mb) {
      mb.addEventListener('click', () => { const o = top.classList.toggle('open'); mb.setAttribute('aria-expanded', String(o)); });
      top.querySelectorAll('.nav a').forEach(a => a.addEventListener('click', () => { top.classList.remove('open'); mb.setAttribute('aria-expanded', 'false'); }));
    }

    // 截圖放大
    const lb = document.getElementById('lightbox');
    if (lb) {
      const img = lb.querySelector('img'), cap = lb.querySelector('p');
      const close = () => { lb.classList.remove('open'); img.removeAttribute('src'); };
      document.querySelectorAll('a[data-lb]').forEach(a => a.addEventListener('click', e => {
        e.preventDefault(); img.src = a.getAttribute('href'); cap.textContent = t(a.getAttribute('data-lb'), doc.lang); lb.classList.add('open');
        lb.querySelector('[data-close]').focus();
      }));
      lb.addEventListener('click', e => { if (e.target === lb || e.target.hasAttribute('data-close')) close(); });
      document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
    }
  });
})();
