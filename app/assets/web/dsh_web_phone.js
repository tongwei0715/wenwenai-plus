// DSH Web on a touch screen: behaviour that CSS alone can't give the drawer
// layout in dsh_web_phone.css. Injected by dsh-app's WebView page after every
// load; idempotent. Exposes window.__dshApp for the app's own buttons.
//
// The drawer is the app's, not the official sidebar's toggle: the official
// sidebar stays expanded underneath and the drawer only slides
// (html[data-dsh-app-layout="drawer"] + the app's data-dsh-app-drawer on the
// frame). Toggling the official one swaps the icon rail for the full sidebar
// — every conversation row mounted, styled and laid out in the frame the
// drawer starts to move, then the grid's column animating under it — which
// is what made opening and closing the drawer stutter. Kept expanded, opening
// is one transform on the compositor.
(function () {
  if (window.__dshApp) return;
  // Install the display default only here, before the page's styles. Declaring
  // it first in the appended phone CSS would give it a later layer position.
  var defaults = document.createElement('style');
  defaults.id = 'dsh-app-phone-layers';
  defaults.textContent = '@layer dsh-app-touch-defaults { @media (pointer: coarse) { ' +
    ':where(:root[data-dsh-app-layout] [data-slot="main"] :is(a, span)[role="button"]:not([hidden], [hidden] *, [data-dsh-adapt="off"], [data-dsh-adapt="off"] *)) ' +
    '{ display: inline-block; } } }';
  document.head.insertBefore(defaults, document.head.firstChild);
  var OPEN = 'data-dsh-app-drawer';

  // The app picks the layout from the frame width (web_view_page.dart) and
  // keeps it current through rotations and resizes. Below 768px DSH 0.2.2 on
  // has a drawer of its own and ties `inert` on the page and the sidebar to its
  // state, so nothing can slide over it: the app's buttons drive that one.
  function drawer() {
    if (document.documentElement.getAttribute('data-dsh-app-layout') !== 'drawer') return false;
    var f = frame();
    return !f || !f.hasAttribute('data-sidebar-drawer');
  }

  function frame() {
    return document.querySelector('[data-slot="root"] > [class*="_frame"]');
  }
  // The official sidebar: expanded, or folded into its icon rail.
  function expanded() {
    var f = frame();
    return !!f && !f.hasAttribute('data-sidebar-collapsed');
  }
  // A right panel (files, terminal…) shares the row: the official layout
  // folds the sidebar for it, and so does the drawer once it closes.
  function rightPanel() {
    var f = frame();
    return !!f && !f.hasAttribute('data-rightbar-collapsed');
  }
  // The toggle is the icon button in the sidebar's logo row, in both the rail
  // and the expanded state (its label is localized, so find it by place).
  function toggleButton() {
    return document.querySelector(
      '[data-slot="sidebar"] [class*="_logoRow"] button[class*="_iconButton"]'
    );
  }
  var toggling = false;
  function setExpanded(open) {
    if (expanded() === open) return;
    var b = toggleButton();
    if (!b) return;
    toggling = true;
    try {
      b.click();
    } finally {
      toggling = false;
    }
  }

  function sidebarOpen() {
    if (!drawer()) return expanded();
    var f = frame();
    return !!f && f.hasAttribute(OPEN);
  }
  function setSidebar(open) {
    // The official layout (tablets): its own sidebar, its own toggle.
    if (!drawer()) return setExpanded(open);
    var f = frame();
    if (!f || f.hasAttribute(OPEN) === open) return;
    if (open) {
      // Folded for a right panel, or not yet expanded: expand first (the
      // one time the rows mount), then slide.
      setExpanded(true);
      f.setAttribute(OPEN, '');
    } else {
      f.removeAttribute(OPEN);
      // Folded behind the slide, where it can't be seen.
      if (rightPanel()) setTimeout(function () { if (!sidebarOpen()) setExpanded(false); }, 360);
    }
  }

  // Ready for the drawer: the official sidebar expanded underneath (unless a
  // right panel needs its track), the drawer closed. Again whenever the
  // layout changes (rotation, a resize across the official breakpoint, which
  // folds the sidebar again).
  var settleTimer = 0;
  function settle(tries) {
    clearTimeout(settleTimer);
    if (!drawer()) return;
    var f = frame();
    if (!f || !toggleButton()) {
      if (tries > 0) settleTimer = setTimeout(function () { settle(tries - 1); }, 200);
      return;
    }
    if (!f.hasAttribute(OPEN)) setExpanded(!rightPanel());
  }
  settle(50);

  // The official toggle inside the open drawer closes the drawer: folding
  // the sidebar into its rail would only show the rail in the drawer.
  document.addEventListener(
    'click',
    function (e) {
      if (toggling || !drawer() || !e.target || !e.target.closest) return;
      var b = e.target.closest('[data-slot="sidebar"] [class*="_logoRow"] button[class*="_iconButton"]');
      if (!b) return;
      e.preventDefault();
      e.stopPropagation();
      setSidebar(!sidebarOpen());
    },
    true
  );

  // A touch beside the open drawer closes it when it lifts and goes no
  // further (the page under the scrim must not react; a drag on the scrim
  // doesn't scroll it either, as on a native drawer). Judged by position,
  // not by event target: on Android a tap on the scrim doesn't reliably
  // target it.
  var pending = false;
  var swallowClick = false;
  function outsideDrawer(e) {
    if (!drawer() || !sidebarOpen()) return false;
    var f = frame();
    var side = f.querySelector('[class*="_sidebarCol"]');
    if (!side || e.clientX <= side.getBoundingClientRect().right) return false;
    // On the scrim (the drawer's column) or what lies under it; a menu or a
    // dialog over the scrim (a row's more menu reaches past the drawer's
    // edge) isn't outside.
    var t = e.target;
    return t === side || (f.contains(t) && !side.contains(t));
  }
  document.addEventListener(
    'pointerdown',
    function (e) {
      if (!outsideDrawer(e)) return;
      e.preventDefault();
      e.stopPropagation();
      pending = true;
    },
    true
  );
  function lifted(e) {
    if (!pending) return;
    pending = false;
    e.stopPropagation();
    // The click that follows the lift goes nowhere either.
    swallowClick = true;
    setTimeout(function () { swallowClick = false; }, 400);
    setSidebar(false);
  }
  document.addEventListener('pointerup', lifted, true);
  document.addEventListener('pointercancel', lifted, true);
  ['mousedown', 'mouseup', 'touchend'].forEach(function (type) {
    document.addEventListener(
      type,
      function (e) {
        if (pending || swallowClick) e.stopPropagation();
      },
      true
    );
  });
  document.addEventListener(
    'click',
    function (e) {
      // The app's own click on the official toggle.
      if (toggling) return;
      if (swallowClick) {
        swallowClick = false;
        e.preventDefault();
        e.stopPropagation();
        return;
      }
      if (!drawer() || !sidebarOpen()) return;
      // Picking a destination closes the drawer; menus and row actions don't.
      var side = frame().querySelector('[class*="_sidebarCol"]');
      if (!side || !side.contains(e.target)) return;
      if (e.target.closest('[class*="_rowActions"], [aria-haspopup], [aria-expanded]')) return;
      var dest = e.target.closest(
        '[role="treeitem"][class*="_sessionRow"], button[class*="_newSession"], button[class*="_brand"], button[class*="_panelRow"]'
      );
      if (dest) setTimeout(function () { setSidebar(false); }, 80);
    },
    true
  );

  // The app offsets <body> under its floating bar; <html> shows above it, so
  // keep it the page colour (light/dark switches included). The layout the
  // app sets on <html> readies the drawer.
  function syncBackground() {
    // A load can finish before <body> exists (the injection then ran without
    // it and must not stop here: window.__dshApp below marks it done).
    if (!document.body) return;
    var bg = getComputedStyle(document.body).backgroundColor;
    if (bg && bg !== 'rgba(0, 0, 0, 0)' && document.documentElement.style.backgroundColor !== bg) {
      document.documentElement.style.backgroundColor = bg;
    }
  }
  syncBackground();
  var layout = document.documentElement.getAttribute('data-dsh-app-layout');
  new MutationObserver(function () {
    syncBackground();
    var now = document.documentElement.getAttribute('data-dsh-app-layout');
    if (now === layout) return;
    layout = now;
    // Leaving the drawer layout: nothing of the app's stays on the frame.
    if (now !== 'drawer') {
      var f = frame();
      if (f) f.removeAttribute(OPEN);
    }
    // After the official layout has measured the new width.
    settleTimer = setTimeout(function () { settle(10); }, 300);
  }).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['class', 'data-theme', 'data-color-scheme', 'data-dsh-app-layout'],
  });
  var watch = { attributes: true, attributeFilter: ['class', 'data-theme', 'data-color-scheme'] };
  function watchBody() {
    syncBackground();
    new MutationObserver(syncBackground).observe(document.body, watch);
  }
  if (document.body) watchBody();
  else document.addEventListener('DOMContentLoaded', watchBody);
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function () {
    setTimeout(syncBackground, 50);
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

  window.__dshApp = {
    toggleSidebar: function () { setSidebar(!sidebarOpen()); },
    closeSidebar: function () { setSidebar(false); },
    sidebarOpen: sidebarOpen,
  };
})();
