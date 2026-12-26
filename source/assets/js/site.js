/* Wilson Multimedia Technologies: site behaviour. No third-party scripts, no tracking. */
(function () {
  'use strict';
  var CFG = {
    // Publishable (browser-safe) key: it can only add rows to wilson_enquiries, never read them.
    url: 'https://kmnjanfwsjnxzsekiigp.supabase.co',
    key: 'sb_publishable_eMITSqPJqmgUq9mx9d4_1g_ns_fFPaR',
    table: 'wilson_enquiries',
    phone: '0802 449 9835',
    email: 'wilsontechmedia@gmail.com'
  };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('js');

  /* ---------- menu drawer: a real modal ---------- */
  var btn = document.getElementById('menu-btn');
  var drawer = document.getElementById('drawer');
  if (btn && drawer) {
    var outside = Array.prototype.slice.call(document.querySelectorAll('body > :not(#drawer):not(script)'));
    var open = function () {
      drawer.hidden = false;
      if (!reduce) { drawer.classList.add('is-opening'); requestAnimationFrame(function () { requestAnimationFrame(function () { drawer.classList.remove('is-opening'); }); }); }
      outside.forEach(function (el) { el.inert = true; });
      document.documentElement.classList.add('drawer-open');
      btn.setAttribute('aria-expanded', 'true');
      var first = drawer.querySelector('a, button');
      if (first) first.focus();
    };
    var close = function () {
      drawer.hidden = true;
      outside.forEach(function (el) { el.inert = false; });
      document.documentElement.classList.remove('drawer-open');
      btn.setAttribute('aria-expanded', 'false');
      if (btn.offsetParent) btn.focus(); else { var m = document.getElementById('main'); if (m) { m.setAttribute('tabindex', '-1'); m.focus(); } }
    };
    btn.addEventListener('click', open);
    drawer.addEventListener('click', function (e) {
      if (e.target === drawer || e.target.closest('[data-close]')) close();
      else if (e.target.closest('a')) { drawer.hidden = true; outside.forEach(function (el) { el.inert = false; }); document.documentElement.classList.remove('drawer-open'); btn.setAttribute('aria-expanded', 'false'); }
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !drawer.hidden) close(); });
    window.matchMedia('(min-width:1180px)').addEventListener('change', function (m) { if (m.matches && !drawer.hidden) close(); });
  }

  /* ---------- footer year ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-year]'), function (el) { el.textContent = new Date().getFullYear(); });

  /* ---------- video wall: one authored moment, from a visible default ---------- */
  var wall = document.querySelector('.wall');
  if (wall && !reduce && 'IntersectionObserver' in window) {
    var go = function () {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) {
          if (en.isIntersecting && document.visibilityState === 'visible') { wall.classList.add('is-live'); io.disconnect(); }
        });
      }, { threshold: 0.4 });
      io.observe(wall);
    };
    var whenVisible = function () {
      if (document.visibilityState === 'visible') go();
      else document.addEventListener('visibilitychange', function h() { if (document.visibilityState === 'visible') { document.removeEventListener('visibilitychange', h); go(); } });
    };
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(whenVisible);
  }

  /* ---------- enquiry forms ---------- */
  var EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
  var PHONE = /^[+()0-9\s-]{7,20}$/;
  function setErr(form, name, msg) {
    var el = form.elements[name]; var box = form.querySelector('[data-err="' + name + '"]');
    if (el) { if (msg) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid'); }
    if (box) box.textContent = msg || '';
  }
  function val(form, name) { var el = form.elements[name]; return el ? String(el.value || '').trim() : ''; }
  function status(form, msg, cls) { var s = form.querySelector('.form-status'); if (!s) return; s.hidden = false; s.className = 'form-status ' + cls; s.textContent = msg; }

  Array.prototype.forEach.call(document.querySelectorAll('form[data-enquiry]'), function (form) {
    var kindInputs = form.querySelectorAll('input[name="kind"]');
    var submit = form.querySelector('button[type="submit"]');
    var labels = { quote: 'Request a quotation', dealer: 'Send dealership enquiry', contact: 'Send my enquiry' };
    function syncKind() {
      var k = form.querySelector('input[name="kind"]:checked');
      var kind = k ? k.value : form.getAttribute('data-kind') || 'quote';
      Array.prototype.forEach.call(form.querySelectorAll('.only-dealer'), function (el) { el.hidden = kind !== 'dealer'; });
      if (kindInputs.length) submit.textContent = labels[kind];
      return kind;
    }
    Array.prototype.forEach.call(kindInputs, function (i) { i.addEventListener('change', syncKind); });
    var pre = new URLSearchParams(location.search);
    if (pre.get('type') && form.querySelector('input[name="kind"][value="' + pre.get('type') + '"]')) form.querySelector('input[name="kind"][value="' + pre.get('type') + '"]').checked = true;
    if (pre.get('product') && form.elements.interest) {
      Array.prototype.forEach.call(form.elements.interest.options, function (o) { if (o.value === pre.get('product')) form.elements.interest.value = o.value; });
    }
    syncKind();

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (val(form, 'website')) return;
      var kind = syncKind();
      var name = val(form, 'name');
      var phone = val(form, 'phone'), email = val(form, 'email');
      var either = val(form, 'reach');
      if (form.elements.reach) { if (EMAIL.test(either)) email = either; else phone = either; }
      var first = null;
      ['name', 'reach', 'phone', 'email'].forEach(function (n) { setErr(form, n, ''); });
      if (name.length < 2) { setErr(form, 'name', 'Enter your name so we know who to reply to.'); first = first || 'name'; }
      if (form.elements.reach) {
        if (!either) { setErr(form, 'reach', 'Enter a phone number or an email address.'); first = first || 'reach'; }
        else if (!EMAIL.test(either) && !PHONE.test(either)) { setErr(form, 'reach', 'That does not look like a phone number or email address. Check it and try again.'); first = first || 'reach'; }
      } else {
        if (!phone && !email) { setErr(form, 'phone', 'Enter a phone number or an email address.'); first = first || 'phone'; }
        if (email && !EMAIL.test(email)) { setErr(form, 'email', 'Check the email address, for example name@company.com.'); first = first || 'email'; }
        if (phone && !PHONE.test(phone)) { setErr(form, 'phone', 'Check the phone number, for example 0802 449 9835.'); first = first || 'phone'; }
      }
      if (first) { form.elements[first].focus(); return; }

      var row = {
        kind: kind, name: name.slice(0, 120),
        company: val(form, 'company').slice(0, 160) || null,
        phone: phone.slice(0, 40) || null, email: email.slice(0, 200) || null,
        state: kind === 'dealer' ? (val(form, 'state') || null) : null,
        interest: val(form, 'interest') || null,
        message: val(form, 'message').slice(0, 4000) || null,
        page: (location.pathname || '/').slice(0, 200)
      };
      var label = submit.textContent;
      submit.disabled = true; submit.textContent = 'Sending…';
      var ctrl = 'AbortController' in window ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 15000);
      fetch(CFG.url + '/rest/v1/' + CFG.table, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'apikey': CFG.key, 'Prefer': 'return=minimal' },
        body: JSON.stringify(row), signal: ctrl ? ctrl.signal : undefined
      }).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        form.reset(); syncKind();
        status(form, 'Thank you, ' + name.split(' ')[0] + '. Your enquiry has been sent to Wilson.', 'ok');
      }).catch(function () {
        status(form, 'We could not send your enquiry just now. Please call ' + CFG.phone + ' or email ' + CFG.email + '.', 'err');
      }).finally(function () {
        clearTimeout(timer); submit.disabled = false; submit.textContent = label;
      });
    });
  });

})();
