/* =========================================================
   ai common — main.js
   Lenis / ヘッダー / メニュー / スクロール表示 / 写真のパララックス
   ========================================================= */
(() => {
  const doc = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- loader（ロード中の表示） ---- */
  const loaderEl = document.getElementById('loader');
  let loaderDone = Promise.resolve();

  /* ---- smooth scroll（Lenis） ---- */
  const lenis = (!reduce && !matchMedia('(any-pointer: coarse)').matches && !(navigator.maxTouchPoints > 1) && window.Lenis) ? new Lenis({ autoRaf: true, lerp: .09, wheelMultiplier: 1, anchors: false }) : null;
  if (loaderEl && !reduce) {
    let release;
    loaderDone = new Promise(r => { release = r; });
    if (lenis) lenis.stop();
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
    window.scrollTo(0, 0);
    let fin = false;
    const finish = () => {
      if (fin) return; fin = true;
      loaderEl.querySelectorAll('.loader__char').forEach(char => { char.style.animation = 'none'; char.style.opacity = '1'; });
      doc.classList.add('from-loader');   // ローダーが消えながら中身が動き出す
      loaderEl.classList.add('is-done');
      doc.classList.remove('is-loading');
      if (lenis) lenis.start();
      release();
      setTimeout(() => loaderEl.remove(), 1800);
    };
    const fonts = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
    const loaded = document.readyState === 'complete'
      ? Promise.resolve()
      : new Promise(r => window.addEventListener('load', r, { once: true }));
    const chars = [...loaderEl.querySelectorAll('.loader__char')];
    chars.forEach(char => { char.style.animation = 'none'; char.style.opacity = '0'; });
    const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
    const least = (async () => {
      await Promise.race([fonts, pause(1000)]);
      await pause(250);
      for (const line of loaderEl.querySelectorAll('.loader__line')) {
        for (const char of line.querySelectorAll('.loader__char')) {
          char.style.opacity = '1';
          await pause(70);
        }
        await pause(250);
      }
      await pause(650);
    })();
    Promise.all([fonts, loaded, least]).then(finish);
    setTimeout(finish, 6000);
  } else if (loaderEl) {
    doc.classList.remove('is-loading');
    loaderEl.remove();
  }

  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const id = a.getAttribute('href');
    if (id === '#') { e.preventDefault(); return; }
    const el = id === '#top' ? 0 : document.querySelector(id);
    if (el === null) return;
    e.preventDefault();
    if (lenis) lenis.scrollTo(el, { duration: 1.4 });
    else if (el === 0) window.scrollTo(0, 0); else el.scrollIntoView();
    history.replaceState(null, '', id === '#top' ? location.pathname : id);
  });

  /* ---- header ---- */
  const header = document.querySelector('.site-header');

  /* ---- mobile menu ---- */
  const btn = document.getElementById('menuBtn');
  const nav = document.getElementById('gnav');
  const setMenu = open => {
    btn.setAttribute('aria-expanded', open);
    nav.classList.toggle('is-open', open);
    header.classList.toggle('is-menu', open);
    document.body.style.overflow = open ? 'hidden' : '';
    if (lenis) open ? lenis.stop() : lenis.start();
  };
  btn.addEventListener('click', () => setMenu(btn.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); }, true);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  /* ---- reveal：ファーストビューだけ行ごとに下から上へ／それ以外はフェードインのみ ---- */
  const TEXT = [
    '.hero__kicker', '.hero__title', '.hero__sub'
  ].join(',');   // 行分割リビールはファーストビューのみ
  const FADE = [
    'main > figure', '.facts__list > div',
    '.sec > .label', '.sec--grad > .wrap > .label', '.faq__head > *',
    '.sec__body > :not(.prose):not(.way):not(.profile__person):not(.contact__actions)', '.prose > p',
    '.way__col > *', '.profile__person > *', '.contact__actions > *',
    '.topics li', '.day li', '.card', '.month', '.flow li', '.plan', '.faq__item',
    '.sec > .note', '.band__row > span',
    '.site-footer__brand', '.site-footer__bottom'
  ].join(',');   // ファーストビュー以外はブロックごとに、わずかに下から上へフェードイン
  const esc = c => c === '&' ? '&amp;' : c === '<' ? '&lt;' : c === '>' ? '&gt;' : c;

  // 表示されている改行位置を測って、1行ずつ <span class="ln"> に包み直す
  const split = el => {
    if (el.__src == null) el.__src = el.innerHTML; else el.innerHTML = el.__src;
    if (getComputedStyle(el).writingMode !== 'horizontal-tb') {   // 縦書き（スマホのラベル）はそのまま1行として扱う
      el.innerHTML = '<span class="ln" style="--li:0"><span class="ln__in">' + el.__src + '</span></span>';
      el.classList.add('tx');
      return;
    }
    const units = [];
    [...el.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const t = n.textContent.replace(/\s+/g, ' ');
        const f = document.createDocumentFragment();
        for (const ch of t) { const sp = document.createElement('span'); sp.textContent = ch; f.appendChild(sp); units.push({ el: sp, html: esc(ch) }); }
        el.replaceChild(f, n);
      } else if (n.nodeName === 'BR') {
        if (getComputedStyle(n).display !== 'none') units.push({ br: true });   // スマホで消している改行は無視
      } else if (n.nodeType === 1) {
        units.push({ el: n, html: n.outerHTML });
      }
    });
    // 文字の中心が、いまの行の下端より下に来たら改行とみなす（大きさの違う文字が混ざっても誤判定しない）
    const lines = [[]];
    let bottom = null;
    units.forEach(u => {
      if (u.br) { lines.push([]); bottom = null; return; }
      const rc = u.el.getClientRects()[0];
      if (rc) {
        const cy = (rc.top + rc.bottom) / 2;
        if (bottom !== null && cy > bottom && lines[lines.length - 1].length) { lines.push([]); bottom = null; }
        bottom = bottom === null ? rc.bottom : Math.max(bottom, rc.bottom);
      }
      lines[lines.length - 1].push(u.html);
    });
    const out = lines.map(l => l.join('').trim()).filter(Boolean);
    el.innerHTML = out.map((h, i) => `<span class="ln" style="--li:${i}"><span class="ln__in">${h}</span></span>`).join('');
    el.classList.add('tx');
  };

  if (!reduce && 'IntersectionObserver' in window) {
    doc.classList.add('js-rv');
    const texts = [...document.querySelectorAll(TEXT)].filter(el => el.closest('.hero'));
    const boxes = [...document.querySelectorAll(FADE)];
    boxes.forEach(el => el.setAttribute('data-rv', ''));
    const splitAll = () => texts.forEach(split);
    splitAll();
    doc.classList.add('rv-ready');

    // ファーストビューはすべて同時に（ヘッダー・マーク・見出し・下の行）
    const heroTx = [...document.querySelectorAll('.hero .tx')];
    heroTx.forEach(el => { el.__hero = true; });
    // フォントの読み込みを待ってから（最大0.8秒）行を測り直し、一斉にスタート
    let went = false;
    const go = () => {
      if (went) return; went = true;
      heroTx.forEach(split);
      requestAnimationFrame(() => requestAnimationFrame(() => {
        doc.classList.add('hero-go');
        heroTx.forEach(el => el.classList.add('is-in'));
      }));
    };
    loaderDone.then(go);
    setTimeout(go, 8000);

    const io = new IntersectionObserver(entries => {
      entries.forEach(({ target: el, isIntersecting }) => {
        if (!isIntersecting) return;
        io.unobserve(el);
        el.classList.add('is-in');
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0 });
    // Establish the hidden state before observing, including cached page loads.
    loaderDone.then(() => requestAnimationFrame(() => requestAnimationFrame(() => {
      const footerIO = new IntersectionObserver(entries => {
        entries.forEach(({ target, isIntersecting }) => {
          if (!isIntersecting) return;
          target.classList.add('is-in');
          footerIO.unobserve(target);
        });
      }, { rootMargin: '0px', threshold: 0 });
      boxes.forEach(el => (el.closest('.site-footer') ? footerIO : io).observe(el));
    })));

    // 幅が変わったり、フォントが読み込まれたら行を測り直す
    let lastW = window.innerWidth, t = 0;
    window.addEventListener('resize', () => {
      if (window.innerWidth === lastW) return;
      lastW = window.innerWidth; clearTimeout(t); t = setTimeout(splitAll, 200);
    });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => texts.filter(el => !el.__hero).forEach(split));
  }

  /* ---- FAQ アコーディオン ---- */
  document.querySelectorAll('.faq__q').forEach(btn => {
    btn.addEventListener('click', () => {
      const item = btn.closest('.faq__item');
      const open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      if (item) item.classList.toggle('is-open', !open);
    });
  });

  // Photos use the same one-shot reveal as text; no competing scroll transform.
})();
