/* VeriPura language switcher. No dependencies, no third parties, no network calls. Stores only the chosen language ('en' or 'pt') in localStorage under 'vp-lang'. */
(function () {
  'use strict';
  var KEY = 'vp-lang';
  var VALID = { en: 1, pt: 1 };
  function pageLang() {
    return /^pt/i.test(document.documentElement.getAttribute('lang') || '') ? 'pt' : 'en';
  }
  function counterpartUrl() {
    try {
      var m = document.querySelector('meta[name="vp-counterpart"]');
      var c = m && m.getAttribute('content');
      if (!c) { return null; }
      return new URL(c, location.href);
    } catch (e) { return null; }
  }
  function getChoice() {
    try {
      var v = localStorage.getItem(KEY);
      return VALID.hasOwnProperty(v) ? v : null;
    } catch (e) { return null; }
  }
  function setChoice(v) {
    try {
      localStorage.setItem(KEY, v);
      return localStorage.getItem(KEY) === v;
    } catch (e) { return false; }
  }
  function browserPrefersPt() {
    try {
      var l = navigator.languages;
      var first = (l && l.length) ? l[0] : (navigator.language || '');
      return /^pt/.test(String(first).toLowerCase());
    } catch (e) { return false; }
  }
  function maybeRedirect() {
    try {
      var c = counterpartUrl();
      if (pageLang() === 'en' && c && getChoice() === 'pt' &&
          !/(^|[?&])lang=en(&|$)/.test(location.search.slice(1))) {
        location.replace(c.href.split('#')[0] + location.hash);
        return true;
      }
    } catch (e) {}
    return false;
  }
  function maybeShowBanner() {
    try {
      var c = counterpartUrl();
      if (pageLang() !== 'en' || !c || getChoice() !== null ||
          !browserPrefersPt() || document.getElementById('lang-banner')) { return; }
      var b = document.createElement('div');
      b.className = 'lang-banner';
      b.id = 'lang-banner';
      b.setAttribute('role', 'region');
      b.setAttribute('aria-label', 'Sugestão de idioma');
      b.lang = 'pt-BR';
      var w = document.createElement('div');
      w.className = 'wrap';
      var p = document.createElement('p');
      p.textContent = 'Ver esta página em português?';
      var a = document.createElement('a');
      a.className = 'lang-banner-go';
      a.href = c.href;
      a.hreflang = 'pt-BR';
      a.textContent = 'Ver em português';
      a.addEventListener('click', function () { setChoice('pt'); });
      var x = document.createElement('button');
      x.type = 'button';
      x.className = 'lang-banner-close';
      x.textContent = 'Continuar em inglês';
      x.addEventListener('click', function () {
        setChoice('en');
        if (b.parentNode) { b.parentNode.removeChild(b); }
        var brand = document.querySelector('.nav .brand');
        if (brand) { brand.focus(); }
      });
      w.appendChild(p); w.appendChild(a); w.appendChild(x);
      b.appendChild(w);
      document.body.insertBefore(b, document.body.firstChild);
    } catch (e) {}
  }
  function wireSwitcher() {
    try {
      var links = document.querySelectorAll('a[data-lang-switch]');
      Array.prototype.forEach.call(links, function (a) {
        a.addEventListener('click', function () {
          try {
            var v = a.getAttribute('data-lang-switch');
            if (v === 'pt-BR') { setChoice('pt'); return; }
            if (v === 'en' && !setChoice('en') && a.getAttribute('aria-current') !== 'true') {
              var h = a.getAttribute('href') || '';
              if (h.indexOf('lang=en') === -1) {
                var i = h.indexOf('#') + 1 || h.length + 1;
                var base = h.slice(0, i - 1);
                a.setAttribute('href', base + (base.indexOf('?') < 0 ? '?' : '&') + 'lang=en' + h.slice(i - 1));
              }
            }
          } catch (e) {}
        });
      });
    } catch (e) {}
  }
  if (maybeRedirect()) { return; }
  function init() { wireSwitcher(); maybeShowBanner(); }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else { init(); }
})();
