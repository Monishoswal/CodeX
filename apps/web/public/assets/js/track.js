/* =========================================================
   ai common — conversion tracking
   window.AICOMMON = { ga4:'G-XXXXXXXXXX', booking:'予約ページのURL' } を index.html の head で設定
   - ga4 が空なら計測タグは読み込まない（開発中は空のままでOK）
   - booking が空なら予約リンクはそのまま（#contact など）
   計測イベント
     cta_click      … サイト内のCTAクリック（どこから押されたか cta_location）
     booking_start  … 予約ページを開いた＝実質のコンバージョン
     doc_download   … 資料ダウンロード
     faq_open       … よくある質問を開いた
     section_view   … 料金 / お問い合わせセクションの到達
     scroll_depth   … 25 / 50 / 75 / 100%
   ========================================================= */
(() => {
  const CFG = window.AICOMMON || {};
  window.dataLayer = window.dataLayer || [];

  /* ---- GA4 ---- */
  if (CFG.ga4) {
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(CFG.ga4);
    document.head.appendChild(s);
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    gtag('js', new Date());
    gtag('config', CFG.ga4, { send_page_view: true });
  }

  const send = (name, params) => {
    if (typeof window.gtag === 'function' && CFG.ga4) gtag('event', name, params || {});
    else window.dataLayer.push(Object.assign({ event: name }, params || {}));
  };

  /* ---- 予約リンクの差し込み（1か所の設定で全部のボタンに反映） ---- */
  const applyBooking = () => {
    if (!CFG.booking) return;
    document.querySelectorAll('[data-cta="booking"]').forEach(a => {
      a.href = CFG.booking;
      a.target = '_blank';
      a.rel = 'noopener';
    });
  };
  applyBooking();

  /* ---- クリック ---- */
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-cta]');
    if (!a) return;
    const kind = a.dataset.cta;
    const params = {
      cta_location: a.dataset.ctaLocation || '',
      cta_label: (a.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 40)
    };
    if (kind === 'booking') send('booking_start', params);
    else if (kind === 'doc') send('doc_download', params);
    else send('cta_click', Object.assign({ cta: kind }, params));
  }, true);

  /* ---- FAQ を開いた ---- */
  document.addEventListener('click', e => {
    const b = e.target.closest('.faq__q');
    if (!b) return;
    if (b.getAttribute('aria-expanded') === 'true') return;   // 閉じるときは送らない
    send('faq_open', { question: (b.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60) });
  }, true);

  /* ---- セクション到達 ---- */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => {
      es.forEach(en => {
        if (!en.isIntersecting) return;
        send('section_view', { section: en.target.id });
        io.unobserve(en.target);
      });
    }, { threshold: .25 });
    ['pricing', 'contact'].forEach(id => { const el = document.getElementById(id); if (el) io.observe(el); });
  }

  /* ---- スクロール深度 ---- */
  const marks = [25, 50, 75, 100];
  let hit = 0;
  const onScroll = () => {
    const h = document.documentElement.scrollHeight - innerHeight;
    if (h <= 0) return;
    const pct = Math.min(100, Math.round((scrollY / h) * 100));
    while (hit < marks.length && pct >= marks[hit]) { send('scroll_depth', { percent: marks[hit] }); hit++; }
    if (hit >= marks.length) removeEventListener('scroll', onScroll);
  };
  addEventListener('scroll', onScroll, { passive: true });
})();
