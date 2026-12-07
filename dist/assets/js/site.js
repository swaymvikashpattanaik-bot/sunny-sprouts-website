/* Sunny Sprouts — site behaviour (no dependencies) */
(function () {
  'use strict';
  var CFG = window.SS_CONFIG || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var params = new URLSearchParams(location.search);

  /* ---------- header + mobile menu ---------- */
  var header = $('.site-header');
  function onScroll() { if (header) header.classList.toggle('scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  var menuBtn = $('.menu-btn');
  if (menuBtn) menuBtn.addEventListener('click', function () {
    var open = document.body.classList.toggle('menu-open');
    menuBtn.setAttribute('aria-expanded', String(open));
  });
  $$('.nav a').forEach(function (a) { a.addEventListener('click', function () { document.body.classList.remove('menu-open'); if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false'); }); });

  /* ---------- reveal on scroll ---------- */
  if ('IntersectionObserver' in window && !reduced) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: .08 });
    $$('[data-reveal]').forEach(function (el) { io.observe(el); });
  } else { $$('[data-reveal]').forEach(function (el) { el.classList.add('in'); }); }

  /* ---------- ad mode (paid social traffic lands focused) ---------- */
  var fromAd = params.get('ad') === '1' || params.has('fbclid') || /^(meta|facebook|instagram|fb|ig)$/i.test(params.get('utm_source') || '');
  try {
    if (fromAd) sessionStorage.setItem('ss_ad', '1');
    if (document.body.hasAttribute('data-lp') && (fromAd || sessionStorage.getItem('ss_ad') === '1')) document.body.classList.add('ad-mode');
  } catch (e) {}
  // keep attribution through the visit
  try {
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid'].forEach(function (k) {
      if (params.get(k)) sessionStorage.setItem('ss_' + k, params.get(k));
    });
    if (!sessionStorage.getItem('ss_landing')) sessionStorage.setItem('ss_landing', location.pathname);
  } catch (e) {}

  /* ---------- home: audience toggle ---------- */
  var tog = $('.audience-toggle');
  if (tog) {
    var lead = $('#hero-lead'), cta = $('#hero-cta');
    $$('button', tog).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('button', tog).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        lead.style.opacity = 0;
        setTimeout(function () {
          lead.textContent = b.dataset.lead;
          cta.firstChild.nodeValue = b.dataset.cta + ' ';
          cta.setAttribute('href', b.dataset.href);
          lead.style.opacity = 1;
        }, 200);
      });
    });
  }

  /* ---------- home: pillar sunrise ---------- */
  var fan = $('.sunrise');
  if (fan) {
    var pillars = $$('.pillar', fan), card = $('.pillar-card', fan), dots = $$('.pillar-dots button', fan);
    var data = JSON.parse($('#pillar-data').textContent);
    var cur = 0, timer = null, swap = $$('.swap', card);
    function show(i, focus) {
      cur = i;
      pillars.forEach(function (p, k) { p.classList.toggle('is-active', k === i); p.setAttribute('aria-pressed', String(k === i)); });
      dots.forEach(function (d, k) { d.setAttribute('aria-current', String(k === i)); });
      swap.forEach(function (s) { s.style.opacity = 0; });
      setTimeout(function () {
        var d = data[i];
        $('.idx', card).textContent = '0' + (i + 1);
        $('h3', card).textContent = d.name;
        $('p', card).textContent = d.line;
        var a = $('a', card); a.textContent = d.linkText + ' →'; a.href = d.href;
        swap.forEach(function (s) { s.style.opacity = 1; });
      }, reduced ? 0 : 180);
    }
    function stop() { if (timer) { clearInterval(timer); timer = null; } }
    function start() { if (!reduced && !timer) timer = setInterval(function () { show((cur + 1) % pillars.length); }, 4200); }
    pillars.forEach(function (p, i) {
      p.addEventListener('click', function () { stop(); show(i); });
      p.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); stop(); show(i); }
        if (e.key === 'ArrowRight') { e.preventDefault(); stop(); var n = (i + 1) % pillars.length; pillars[n].focus(); show(n); }
        if (e.key === 'ArrowLeft') { e.preventDefault(); stop(); var m = (i + pillars.length - 1) % pillars.length; pillars[m].focus(); show(m); }
      });
      p.addEventListener('mouseenter', function () { stop(); show(i); });
    });
    dots.forEach(function (d, i) { d.addEventListener('click', function () { stop(); show(i); }); });
    fan.addEventListener('mouseleave', start);
    show(0); setTimeout(start, 2600);
  }

  /* ---------- tabs ---------- */
  $$('[role="tablist"]').forEach(function (list) {
    var tabs = $$('[role="tab"]', list);
    function sel(t) {
      tabs.forEach(function (x) {
        var on = x === t; x.setAttribute('aria-selected', String(on)); x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
      });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { sel(t); });
      t.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : null;
        if (n === null) return; e.preventDefault(); n = (n + tabs.length) % tabs.length; tabs[n].focus(); sel(tabs[n]);
      });
    });
    // open the visitor's likely country first
    var tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || '');
    var guess = /Kolkata|Calcutta/.test(tz) ? 'in' : /Australia/.test(tz) ? 'au' : /London|Europe\/(Belfast)/.test(tz) ? 'uk' : /^America\//.test(tz) ? 'us' : null;
    var g = guess && tabs.filter(function (t) { return t.dataset.country === guess; })[0];
    if (g) sel(g);
  });

  /* ---------- catalogue filters ---------- */
  var cat = $('#catalogue');
  if (cat) {
    var q = $('#f-search'), fc = $('#f-category'), fp = $('#f-pillar'), fs = $('#f-status');
    if (params.get('pillar')) fp.value = params.get('pillar');
    if (params.get('category')) fc.value = params.get('category');
    function apply() {
      var term = q.value.trim().toLowerCase(), shown = 0;
      $$('.ws-item', cat).forEach(function (el) {
        var ok = (!term || el.dataset.search.indexOf(term) > -1) && (!fc.value || el.dataset.category === fc.value) &&
                 (!fp.value || el.dataset.pillars.split(' ').indexOf(fp.value) > -1) && (!fs.value || el.dataset.status === fs.value);
        el.hidden = !ok; if (ok) shown++;
      });
      $$('.cat-group', cat).forEach(function (g) { g.hidden = !$$('.ws-item:not([hidden])', g).length; });
      $('#cat-empty').style.display = shown ? 'none' : 'block';
      $('#cat-count').textContent = shown + (shown === 1 ? ' workshop' : ' workshops');
    }
    [q, fc, fp, fs].forEach(function (el) { el.addEventListener('input', apply); el.addEventListener('change', apply); });
    apply();
  }

  /* ---------- sticky mobile CTA on landing pages ---------- */
  var sticky = $('.sticky-cta'), heroEnd = $('[data-hero-end]'), formSec = $('#request');
  if (sticky && heroEnd) {
    document.body.classList.add('has-sticky');
    var formVisible = false;
    if ('IntersectionObserver' in window && formSec) new IntersectionObserver(function (es) { formVisible = es[0].isIntersecting; tick(); }).observe(formSec);
    function tick() { sticky.classList.toggle('show', heroEnd.getBoundingClientRect().bottom < 0 && !formVisible); }
    window.addEventListener('scroll', tick, { passive: true }); tick();
  }

  /* ---------- forms ---------- */
  $$('form[data-enquiry]').forEach(function (form) {
    var ws = params.get('workshop'), pk = params.get('package');
    var wsField = $('[name="workshop_interest"]', form);
    if (ws && wsField && wsField.tagName === 'SELECT') wsField.value = ws;
    if (ws) $$('input[name="workshops"]', form).forEach(function (c) { if (c.value === ws) c.checked = true; });
    var pkField = $('[name="package"]', form); if (pk && pkField) pkField.value = pk;
    // attribution fields
    try {
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid', 'landing'].forEach(function (k) {
        var v = sessionStorage.getItem('ss_' + k); if (!v) return;
        var h = document.createElement('input'); h.type = 'hidden'; h.name = k; h.value = v; form.appendChild(h);
      });
    } catch (e) {}
    var page = document.createElement('input'); page.type = 'hidden'; page.name = 'page'; page.value = location.pathname; form.appendChild(page);

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var status = $('.form-status', form);
      status.className = 'form-status';
      if (!form.checkValidity()) { form.reportValidity(); return; }
      if ($('.hp input', form) && $('.hp input', form).value) return; // bot
      if (!CFG.formEndpoint) {
        status.className = 'form-status info';
        status.innerHTML = 'This form is ready but not yet connected to an inbox, so nothing was sent. ' +
          (CFG.email ? 'Please email <a href="mailto:' + CFG.email + '">' + CFG.email + '</a> for now.' : 'Our contact email will be added here before launch.');
        return;
      }
      var btn = $('button[type="submit"]', form); btn.disabled = true; var label = btn.innerHTML; btn.textContent = 'Sending…';
      fetch(CFG.formEndpoint, { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r; })
        .then(function () { location.href = '/thank-you/?type=' + encodeURIComponent(form.dataset.enquiry); })
        .catch(function () {
          btn.disabled = false; btn.innerHTML = label;
          status.className = 'form-status err';
          status.innerHTML = 'Sorry, something went wrong and your message wasn’t sent. Please try again' + (CFG.email ? ', or email <a href="mailto:' + CFG.email + '">' + CFG.email + '</a>.' : '.');
        });
    });
  });

  /* ---------- consent + Meta Pixel (loads only after "Accept") ---------- */
  var banner = $('.consent-banner');
  function getConsent() { try { return localStorage.getItem('ss_consent'); } catch (e) { return null; } }
  function setConsent(v) { try { localStorage.setItem('ss_consent', v); } catch (e) {} }
  function loadPixel() {
    if (!CFG.metaPixelId || window.fbq) return;
    !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments) };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v;
      s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s) }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    window.fbq('init', CFG.metaPixelId);
    window.fbq('track', 'PageView');
    if (document.body.dataset.page === 'thank-you') window.fbq('track', 'Lead', { content_name: params.get('type') || 'enquiry' });
    if (document.body.hasAttribute('data-lp')) window.fbq('track', 'ViewContent', { content_name: document.body.dataset.lp });
  }
  if (banner && (CFG.metaPixelId || CFG.analytics)) {
    var c = getConsent();
    if (c === 'yes') loadPixel(); else if (!c) banner.classList.add('show');
    $$('[data-consent]', banner).forEach(function (b) {
      b.addEventListener('click', function () { setConsent(b.dataset.consent); banner.classList.remove('show'); if (b.dataset.consent === 'yes') loadPixel(); });
    });
  }
  $$('[data-open-consent]').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); if (banner) banner.classList.add('show'); }); });

  /* ---------- small things ---------- */
  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
  if (document.body.dataset.page === 'thank-you') {
    var t = params.get('type'); var el = $('#ty-type');
    if (el && t) el.textContent = t.replace(/-/g, ' ');
  }

  /* ---------- home: the seal assembles from scattered loose parts while scrolling ---------- */
  var asm = $('[data-assemble]');
  if (asm) {
    var parts = $$('.part', asm);
    var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var ticking = false;
    var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
    var ease = function (t) { return 1 - Math.pow(1 - t, 3); };
    var draw = function () {
      ticking = false;
      var r = asm.getBoundingClientRect(), vh = window.innerHeight;
      var p = still ? 1 : clamp((vh - r.top) / (vh * 0.92));
      parts.forEach(function (el) {
        var t = ease(clamp((p - +el.dataset.d) / 0.55)), k = 1 - t;
        el.style.transform = 'translate(-50%, -50%) translate(' + (+el.dataset.dx * r.width / 100 * k).toFixed(1) + 'px,' +
          (+el.dataset.dy * r.height / 100 * k).toFixed(1) + 'px) rotate(' + (+el.dataset.r * k).toFixed(1) + 'deg)';
      });
      asm.classList.toggle('done', p >= 0.98);
    };
    var req = function () { if (!ticking) { ticking = true; requestAnimationFrame(draw); } };
    draw();
    window.addEventListener('scroll', req, { passive: true });
    window.addEventListener('resize', req);
  }
})();
