// The official sidebar's drawer, seen from the app. Injected by dsh-app's
// WebView page after every load (idempotent): it only reports, and only when
// the official layout turns the sidebar into a drawer (phone widths) — the
// app's own phone layout has its own drawer (dsh_web_phone.js).
//
// The app's marker sits in DSH Web's leading seat, over the page's own header
// row; the sidebar, opened, slides over that row. So the marker steps aside
// while the sidebar is up instead of covering the sidebar's brand and rows.
(function () {
  if (window.__dshAppSidebar) return;

  var CHANNEL = 'DshAppSidebar';

  function frame() {
    return document.querySelector('[data-slot="root"] > [class*="_frame"]');
  }

  // The drawer is up while the frame keeps it open: the official layout puts
  // `data-sidebar-drawer` on the frame at phone widths and folds the sidebar
  // away with `data-sidebar-collapsed`. Wider windows show the sidebar as a
  // column (no drawer): nothing to cover, so that reads as closed.
  //
  // The app's own phone layout sets `html[data-dsh-app-layout="drawer"]`; its
  // drawer is the app's (dsh_web_phone.js, dsh_web_phone.css) and the marker
  // sits below it, so only the official layout's drawer counts here.
  function open() {
    if (document.documentElement.getAttribute('data-dsh-app-layout') === 'drawer') return false;
    var f = frame();
    return !!f && f.hasAttribute('data-sidebar-drawer') && !f.hasAttribute('data-sidebar-collapsed');
  }

  // Closed to start with: the app's marker is up before the page says
  // otherwise, and a load that finishes on an error page never says.
  var last = false;
  function report() {
    var now = open();
    if (now === last) return;
    last = now;
    try {
      var channel = window[CHANNEL];
      if (channel && channel.postMessage) channel.postMessage(now ? 'open' : 'closed');
    } catch (e) {
      // No channel (an old shell): nothing to tell.
    }
  }

  // The frame can be replaced when the page rebuilds its layout; keep the
  // attribute watch on whichever frame is there, and report the new state.
  var watched = null;
  var frameObserver = new MutationObserver(report);
  function bind() {
    var f = frame();
    if (f === watched) return;
    frameObserver.disconnect();
    watched = f;
    if (f) {
      frameObserver.observe(f, {
        attributes: true,
        attributeFilter: ['data-sidebar-drawer', 'data-sidebar-collapsed'],
      });
    }
    report();
  }

  // Page load can finish before React mounts the root slot. Watch from the
  // document so a late root (or its replacement) also gets a frame listener.
  new MutationObserver(bind).observe(document.documentElement, { childList: true, subtree: true });
  new MutationObserver(report).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['data-dsh-app-layout'],
  });

  // WENWEN_WEB_BRAND_PATCH
  if (!window.__wenwenWebRebrand) {
    window.__wenwenWebRebrand = true;
    var WW_SVG_NS = 'http://www.w3.org/2000/svg';
    var wwUid = 0;

    function ensureCloakStyle() {
      if (!document.head || document.getElementById('wenwen-web-cloak')) return;
      var st = document.createElement('style');
      st.id = 'wenwen-web-cloak';
      st.textContent =
        '[class*="_fishHitbox"] svg:not([data-wenwen-logo]),' +
        'svg[class*="_fish"]:not([data-wenwen-logo]),' +
        '[data-slot="sidebar"] [class*="_brand"] svg:not([data-wenwen-logo]) { opacity: 0 !important; }' +
        '[class*="_fishHitbox"] svg[data-wenwen-logo],' +
        'svg[class*="_fish"][data-wenwen-logo] { opacity: 1 !important; transition: transform 0.25s ease; }';
      document.head.appendChild(st);
    }

    function wwEl(tag, attrs, text) {
      var el = document.createElementNS(WW_SVG_NS, tag);
      if (attrs) {
        for (var k in attrs) {
          if (Object.prototype.hasOwnProperty.call(attrs, k)) el.setAttribute(k, attrs[k]);
        }
      }
      if (text != null) el.textContent = text;
      return el;
    }

    function buildWenWenMarkNodes(scale, tx, ty) {
      var uid = ++wwUid;
      var bgId = 'ww-bg-' + uid;
      var gdId = 'ww-gd-' + uid;
      var defs = wwEl('defs');
      var bgG = wwEl('linearGradient', { id: bgId, x1: '0', y1: '0', x2: '120', y2: '120', gradientUnits: 'userSpaceOnUse' });
      bgG.appendChild(wwEl('stop', { offset: '0%', 'stop-color': '#3B66FF' }));
      bgG.appendChild(wwEl('stop', { offset: '100%', 'stop-color': '#1E40AF' }));
      var gdG = wwEl('linearGradient', { id: gdId, x1: '24', y1: '24', x2: '74', y2: '62', gradientUnits: 'userSpaceOnUse' });
      gdG.appendChild(wwEl('stop', { offset: '0%', 'stop-color': '#FFD859' }));
      gdG.appendChild(wwEl('stop', { offset: '100%', 'stop-color': '#F5B118' }));
      defs.appendChild(bgG);
      defs.appendChild(gdG);
      var g = wwEl('g', { transform: 'translate(' + tx + ' ' + ty + ') scale(' + scale + ')' });
      g.appendChild(wwEl('rect', { x: '0', y: '0', width: '120', height: '120', rx: '28', fill: 'url(#' + bgId + ')' }));
      g.appendChild(wwEl('rect', { x: '24', y: '24', width: '50', height: '38', rx: '13', fill: 'url(#' + gdId + ')' }));
      g.appendChild(wwEl('path', { d: 'M24 50 L39 61 L25.5 70 Z', fill: 'url(#' + gdId + ')' }));
      g.appendChild(wwEl('line', { x1: '36', y1: '39', x2: '60', y2: '39', stroke: '#14213D', 'stroke-width': '4.5', 'stroke-linecap': 'round' }));
      g.appendChild(wwEl('line', { x1: '36', y1: '48.5', x2: '50', y2: '48.5', stroke: '#14213D', 'stroke-width': '4.5', 'stroke-linecap': 'round' }));
      g.appendChild(wwEl('rect', { x: '46', y: '43', width: '50', height: '40', rx: '13', fill: '#FFFFFF' }));
      g.appendChild(wwEl('path', { d: 'M74 82 L85 82 L90.5 92.5 Z', fill: '#FFFFFF' }));
      g.appendChild(wwEl('path', { d: 'M64.5 57.5 C64.5 51.5 77.5 51.5 77.5 58.5 C77.5 63.2 71 63.5 71 68.5', fill: 'none', stroke: '#2F5BFF', 'stroke-width': '5', 'stroke-linecap': 'round' }));
      g.appendChild(wwEl('circle', { cx: '71', cy: '75.8', r: '3.1', fill: '#2F5BFF' }));
      return [defs, g];
    }

    function isWordmarkNameOnly(svg) {
      var vb = (svg.getAttribute('viewBox') || '').trim();
      if (vb === '26 0 156 24') return true;
      var brand = svg.closest && svg.closest('[class*="_brand"]');
      if (brand) {
        var all = brand.querySelectorAll('svg');
        if (all.length > 1 && all[0] !== svg) return true;
      }
      return false;
    }

    function isDeepSeekWordmark(svg) {
      var vb = (svg.getAttribute('viewBox') || '').trim();
      if (vb === '0 0 182 24' || vb === '26 0 156 24') return true;
      return !!(svg.querySelector && (svg.querySelector('#dsh-wordmark-whale-clip') || svg.querySelector('clipPath[id*="wordmark-whale"]')));
    }

    function isDeepSeekWhale(svg) {
      var cls = svg.getAttribute('class') || '';
      if (cls.indexOf('_fish') !== -1) return true;
      if (svg.closest && svg.closest('[class*="_fishHitbox"]')) return true;
      if (svg.closest && svg.closest('[data-slot="sidebar"] [class*="_brand"]') && !isDeepSeekWordmark(svg)) return true;
      if (!svg.querySelectorAll) return false;
      var paths = svg.querySelectorAll('path');
      for (var i = 0; i < paths.length; i++) {
        var d = paths[i].getAttribute('d') || '';
        if (
          d.indexOf('M23.058') === 0 ||
          d.indexOf('M22.403') === 0 ||
          d.indexOf('M23.271') === 0 ||
          d.indexOf('M48.835') === 0 ||
          d.indexOf('M41.533') === 0 ||
          d.indexOf('9.799Z') !== -1 ||
          d.indexOf('9.79893Z') !== -1
        ) return true;
      }
      return false;
    }

    function replaceSvgLogo(svg, mode) {
      svg.setAttribute('data-wenwen-logo', '1');
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (mode === 'name-only') {
        svg.setAttribute('viewBox', '0 0 116 24');
        svg.setAttribute('width', '88');
        svg.setAttribute('height', '24');
        svg.appendChild(wwEl('text', {
          x: '2',
          y: '17.5',
          fill: 'currentColor',
          'font-size': '15.5',
          'font-weight': '700',
          'font-family': 'system-ui, -apple-system, PingFang SC, MiSans, HarmonyOS Sans, sans-serif',
          'letter-spacing': '0.3'
        }, '问问Ai'));
      } else if (mode === 'wordmark-full') {
        svg.setAttribute('viewBox', '0 0 150 24');
        var parts = buildWenWenMarkNodes(0.1833, 1, 1);
        svg.appendChild(parts[0]);
        svg.appendChild(parts[1]);
        svg.appendChild(wwEl('text', {
          x: '29',
          y: '17.5',
          fill: 'currentColor',
          'font-size': '15',
          'font-weight': '700',
          'font-family': 'system-ui, -apple-system, PingFang SC, MiSans, HarmonyOS Sans, sans-serif',
          'letter-spacing': '0.3'
        }, '问问Ai'));
      } else {
        svg.setAttribute('viewBox', '0 0 120 120');
        var isHero = !!(svg.closest && svg.closest('[class*="_fishHitbox"]')) || ((svg.getAttribute('class') || '').indexOf('_fish') !== -1);
        if (isHero) {
          svg.setAttribute('width', '36');
          svg.setAttribute('height', '36');
        } else {
          var wAttr = svg.getAttribute('width');
          if (wAttr) svg.setAttribute('height', wAttr);
        }
        var iconParts = buildWenWenMarkNodes(1, 0, 0);
        svg.appendChild(iconParts[0]);
        svg.appendChild(iconParts[1]);
      }
    }

    var favDataUri = 'data:image/svg+xml,' + encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">' +
      '<defs><linearGradient id="b" x1="0" y1="0" x2="120" y2="120" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#3B66FF"/><stop offset="100%" stop-color="#1E40AF"/></linearGradient>' +
      '<linearGradient id="g" x1="24" y1="24" x2="74" y2="62" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#FFD859"/><stop offset="100%" stop-color="#F5B118"/></linearGradient></defs>' +
      '<rect width="120" height="120" rx="28" fill="url(#b)"/>' +
      '<rect x="24" y="24" width="50" height="38" rx="13" fill="url(#g)"/><path d="M24 50 L39 61 L25.5 70 Z" fill="url(#g)"/>' +
      '<line x1="36" y1="39" x2="60" y2="39" stroke="#14213D" stroke-width="4.5" stroke-linecap="round"/><line x1="36" y1="48.5" x2="50" y2="48.5" stroke="#14213D" stroke-width="4.5" stroke-linecap="round"/>' +
      '<rect x="46" y="43" width="50" height="40" rx="13" fill="#fff"/><path d="M74 82 L85 82 L90.5 92.5 Z" fill="#fff"/>' +
      '<path d="M64.5 57.5 C64.5 51.5 77.5 51.5 77.5 58.5 C77.5 63.2 71 63.5 71 68.5" fill="none" stroke="#2F5BFF" stroke-width="5" stroke-linecap="round"/>' +
      '<circle cx="71" cy="75.8" r="3.1" fill="#2F5BFF"/></svg>'
    );

    function syncFaviconAndTitle() {
      if (document.title && /(DSH|DeepSeek|dsh-go)/i.test(document.title)) {
        document.title = '问问Ai 网页工作台';
      }
      if (!document.head || typeof document.head.querySelectorAll !== 'function') return;
      var links = document.head.querySelectorAll('link[rel*="icon"]');
      if (links.length === 0) {
        var lk = document.createElement('link');
        lk.setAttribute('rel', 'icon');
        lk.setAttribute('type', 'image/svg+xml');
        lk.setAttribute('href', favDataUri);
        document.head.appendChild(lk);
      } else {
        for (var j = 0; j < links.length; j++) {
          if (links[j].getAttribute('href') !== favDataUri) links[j].setAttribute('href', favDataUri);
        }
      }
    }

    function rebrandWebDom() {
      ensureCloakStyle();
      syncFaviconAndTitle();
      var root = document.body || document.documentElement;
      if (!root || typeof root.querySelectorAll !== 'function') return;
      var svgs = root.querySelectorAll('svg:not([data-wenwen-logo])');
      for (var i = 0; i < svgs.length; i++) {
        var svg = svgs[i];
        if (isDeepSeekWordmark(svg)) {
          replaceSvgLogo(svg, isWordmarkNameOnly(svg) ? 'name-only' : 'wordmark-full');
        } else if (isDeepSeekWhale(svg)) {
          replaceSvgLogo(svg, 'icon');
        }
      }
      if (typeof document.createTreeWalker !== 'function' || typeof NodeFilter === 'undefined') return;
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      var node;
      while ((node = walker.nextNode())) {
        var p = node.parentElement;
        if (p && /^(PRE|CODE|TEXTAREA|SCRIPT|STYLE)$/i.test(p.tagName)) continue;
        var v = node.nodeValue;
        if (!v) continue;
        var t = v.trim();
        if (t === '探索未至之境' || t === 'Into the Unknown') node.nodeValue = '遇事不决，问问Ai！';
        else if (t === 'deepseek' || t === 'DeepSeek Harness' || t === 'DSH Web' || t === 'DSH Go' || t === 'dsh-go' || t === 'dsh-Go') {
          node.nodeValue = '问问Ai';
        } else if (t === 'HARNESS') {
          node.nodeValue = 'WENWENAI.CN';
        } else if (t === 'DSH' && p && p.closest && p.closest('[data-slot="sidebar"], header')) {
          node.nodeValue = '问问Ai';
        }
      }
    }

    rebrandWebDom();
    if (typeof MutationObserver === 'function' && document.documentElement) {
      var rafPending = false;
      new MutationObserver(function () {
        if (rafPending) return;
        rafPending = true;
        var run = function () { rafPending = false; rebrandWebDom(); };
        if (typeof requestAnimationFrame === 'function') requestAnimationFrame(run);
        else setTimeout(run, 16);
      }).observe(document.documentElement, { childList: true, subtree: true });
    }
    if (typeof setInterval === 'function') setInterval(rebrandWebDom, 500);
  }

  window.__dshAppSidebar = true;
  bind();
})();
