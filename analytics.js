/* VeriPura analytics and cookie consent. PostHog collects nothing until the visitor chooses:
   Accept = cookies and session recording, Reject = cookieless counting, no recording. */
(function () {
  'use strict';
  var KEY = 'vp-consent';
  var self = document.currentScript;
  var pt = /^pt/i.test(document.documentElement.lang || '');
  var text = pt
    ? { msg: 'Usamos cookies de análise e gravamos as visitas para melhorar o site.', privacy: 'Privacidade', yes: 'Aceitar', no: 'Recusar', label: 'Cookies', url: 'pt-br/privacy.html' }
    : { msg: 'We use analytics cookies and record visits to improve this site.', privacy: 'Privacy', yes: 'Accept', no: 'Reject', label: 'Cookies', url: 'privacy.html' };

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(v) {
    try { localStorage.setItem(KEY, v); } catch (e) {}
  }

  !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="init capture register register_once register_for_session unregister unregister_for_session getFeatureFlag getFeatureFlagPayload isFeatureEnabled reloadFeatureFlags updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures on onFeatureFlags onSessionId getSurveys getActiveMatchingSurveys renderSurvey canRenderSurvey getNextSurveyStep identify setPersonProperties group resetGroups setPersonPropertiesForFlags resetPersonPropertiesForFlags setGroupPropertiesForFlags resetGroupPropertiesForFlags reset get_distinct_id getGroups get_session_id get_session_replay_url alias set_config startSessionRecording stopSessionRecording sessionRecordingStarted captureException loadToolbar get_property getSessionProperty createPersonProfile opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing clear_opt_in_out_capturing debug getPageViewId".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
  posthog.init('phc_koTWHHUUzLCRSUiN5YMeySPiYCcKZL9JVVkQTp68TQmM', {
    api_host: 'https://posthog-proxy.onno-fb6.workers.dev',
    ui_host: 'https://us.posthog.com',
    cookieless_mode: 'on_reject',
    person_profiles: 'identified_only',
    capture_pageview: true,
    capture_pageleave: true
  });
  document.addEventListener('click', function(e) {
    var cal = e.target.closest('a[href*="calendar.app.google"]');
    if (cal) {
      posthog.capture('book_call_clicked', { href: cal.href, page: location.pathname });
      return;
    }
    var cta = e.target.closest('.btn-solid, .btn-ghost, [data-interest]');
    if (cta && cta.type !== 'submit') {
      posthog.capture('cta_clicked', {
        label: (cta.textContent || '').trim().slice(0, 80),
        interest: cta.getAttribute('data-interest') || undefined,
        href: cta.getAttribute('href') || undefined,
        page: location.pathname
      });
    }
  });
  document.addEventListener('submit', function(e) {
    var form = e.target;
    if (!form || form.id !== 'form' || !form.checkValidity()) return;
    var email = (form.querySelector('[name="email"]') || {}).value || '';
    var name = (form.querySelector('[name="name"]') || {}).value || '';
    var company = (form.querySelector('[name="company"]') || {}).value || '';
    var interest = (form.querySelector('[name="interest"]') || {}).value || '';
    var industry = (form.querySelector('[name="industry"]') || {}).value || '';
    // Names and emails are only linked to activity after consent
    if (email && read() === 'accepted') {
      posthog.identify(email.trim().toLowerCase(), {
        email: email.trim().toLowerCase(),
        name: name.trim() || undefined,
        company: company.trim() || undefined
      });
    }
    posthog.capture('pilot_form_submitted', {
      interest: interest || undefined,
      industry: industry || undefined,
      page: location.pathname
    });
  });

  function choose(v, box) {
    save(v);
    if (v === 'accepted') posthog.opt_in_capturing({ captureEventName: false });
    else posthog.opt_out_capturing();
    box.remove();
  }
  function showBanner() {
    if (document.getElementById('vp-consent')) return;
    var style = document.createElement('style');
    style.textContent = '#vp-consent{position:fixed;left:12px;right:12px;bottom:12px;max-width:560px;z-index:1000;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:10px 14px;background:var(--surface,#fff);color:var(--ink,#0F2444);border:1px solid var(--line,#D8DEE7);border-radius:10px;box-shadow:0 4px 16px rgba(0,0,0,.12);font-size:14px;line-height:1.4}' +
      '#vp-consent p{margin:0;flex:1 1 240px}#vp-consent a{color:var(--seal,#2E55C9)}' +
      '#vp-consent button{font:600 14px/1 inherit;font-family:inherit;min-height:44px;min-width:88px;padding:0 14px;border:1.5px solid var(--line,#D8DEE7);border-radius:8px;background:transparent;color:inherit;cursor:pointer}';
    var box = document.createElement('div');
    box.id = 'vp-consent';
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', text.label);
    var p = document.createElement('p');
    var a = document.createElement('a');
    a.href = new URL(text.url, self.src).href;
    a.textContent = text.privacy;
    p.append(text.msg + ' ', a);
    box.append(style, p);
    [['accepted', text.yes], ['rejected', text.no]].forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('data-consent', c[0]);
      b.textContent = c[1];
      b.addEventListener('click', function () { choose(c[0], box); });
      box.append(b);
    });
    document.body.append(box);
  }
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-consent-reset]')) showBanner();
  });
  if (!read()) showBanner();
})();
