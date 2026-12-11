/* Yeremchuk Dental — UI behaviour (no dependencies) */
(function () {
  "use strict";
  var d = document, w = window;
  var CFG = w.YD_CONFIG || {};
  d.documentElement.classList.remove("no-js");
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var reduce = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- analytics helper ---------- */
  function track(event, data) {
    w.dataLayer = w.dataLayer || [];
    var o = { event: event };
    for (var k in data) o[k] = data[k];
    w.dataLayer.push(o);
  }

  /* ---------- header shadow + mobile bar ---------- */
  var header = $(".header"), mbar = $(".mbar");
  function onScroll() {
    var y = w.scrollY || 0;
    if (header) header.classList.toggle("is-scrolled", y > 8);
    if (mbar) mbar.classList.toggle("is-visible", y > 320);
  }
  w.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- body lock ---------- */
  var lockN = 0, lastFocus = null;
  function lock(on) {
    lockN += on ? 1 : -1;
    if (lockN < 0) lockN = 0;
    d.body.classList.toggle("is-locked", lockN > 0);
  }
  function trapFocus(root, e) {
    var f = $$('a[href],button:not([disabled]),input:not([type="hidden"]),select,textarea,[tabindex]:not([tabindex="-1"])', root)
      .filter(function (el) { return el.offsetParent !== null; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && d.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && d.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  /* ---------- drawer ---------- */
  var drawer = $("#drawer");
  function drawerToggle(open) {
    if (!drawer) return;
    drawer.classList.toggle("is-open", open);
    drawer.setAttribute("aria-hidden", open ? "false" : "true");
    $$("[data-drawer-open]").forEach(function (b) { b.setAttribute("aria-expanded", open ? "true" : "false"); });
    lock(open);
    if (open) { lastFocus = d.activeElement; setTimeout(function () { var c = $(".close", drawer); if (c) c.focus(); }, 60); }
    else if (lastFocus) lastFocus.focus();
  }
  $$("[data-drawer-open]").forEach(function (b) { b.addEventListener("click", function () { drawerToggle(true); }); });
  $$("[data-drawer-close]").forEach(function (b) { b.addEventListener("click", function () { drawerToggle(false); }); });
  if (drawer) $$("a", drawer).forEach(function (a) { a.addEventListener("click", function () { drawerToggle(false); }); });

  /* ---------- modals ---------- */
  var openModal = null;
  function modalOpen(id, opts) {
    var m = d.getElementById(id);
    if (!m) return;
    if (openModal) modalClose(openModal, true);
    opts = opts || {};
    lastFocus = d.activeElement;
    m.classList.add("is-open");
    m.setAttribute("aria-hidden", "false");
    lock(true);
    openModal = m;
    var form = $("form", m);
    if (form) {
      var wrap = form.closest("[data-form-wrap]");
      if (wrap) wrap.classList.remove("is-sent");
      if (opts.service && form.elements.service) setSelect(form.elements.service, opts.service);
      if (opts.title) { var t = $("[data-modal-title]", m); if (t) t.textContent = opts.title; }
      if (form.elements.source) form.elements.source.value = opts.source || "";
    }
    setTimeout(function () { var i = $("input:not([type=hidden]):not([type=radio]):not([type=checkbox])", m) || $(".close", m); if (i) i.focus(); }, 80);
    track("modal_open", { modal: id, cta: opts.source || "" });
  }
  function modalClose(m, silent) {
    m = m || openModal;
    if (!m) return;
    m.classList.remove("is-open");
    m.setAttribute("aria-hidden", "true");
    var ifr = $("iframe", m);
    if (ifr && m.classList.contains("modal--video")) ifr.remove();
    lock(false);
    openModal = null;
    if (!silent && lastFocus) lastFocus.focus();
  }
  function setSelect(sel, val) {
    for (var i = 0; i < sel.options.length; i++) {
      if (sel.options[i].value === val || sel.options[i].text === val) { sel.selectedIndex = i; return; }
    }
    var o = d.createElement("option"); o.value = val; o.text = val; sel.add(o, 1); sel.value = val;
  }
  d.addEventListener("click", function (e) {
    var t = e.target.closest("[data-modal]");
    if (t) {
      e.preventDefault();
      modalOpen(t.getAttribute("data-modal"), { service: t.getAttribute("data-service"), title: t.getAttribute("data-title"), source: t.getAttribute("data-source") || t.textContent.trim().slice(0, 60) });
      return;
    }
    if (e.target.closest("[data-modal-close]")) { e.preventDefault(); modalClose(); }
  });
  d.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { if (openModal) modalClose(); else if (drawer && drawer.classList.contains("is-open")) drawerToggle(false); }
    if (e.key === "Tab") {
      if (openModal) trapFocus($(".modal__box", openModal), e);
      else if (drawer && drawer.classList.contains("is-open")) trapFocus($(".drawer__panel", drawer), e);
    }
  });

  /* ---------- image lightbox ---------- */
  d.addEventListener("click", function (e) {
    var b = e.target.closest("[data-zoom]");
    if (!b) return;
    e.preventDefault();
    var m = d.getElementById("m-img");
    if (!m) return;
    var img = $("img", m);
    img.src = b.getAttribute("data-zoom");
    img.alt = b.getAttribute("data-alt") || "";
    modalOpen("m-img");
  });

  /* ---------- phone mask ---------- */
  function fmtPhone(v) {
    var s = v.replace("+38 (", "").replace(/^\s*\+?38(?=\D|0)/, "");
    var digits = s.replace(/\D/g, "");
    if (digits.indexOf("380") === 0 && digits.length > 10) digits = digits.slice(2);
    if (digits && digits[0] !== "0") digits = "0" + digits;
    digits = digits.slice(0, 10);
    var out = "+38 ";
    if (!digits.length) return "+38 (";
    out += "(" + digits.slice(0, 3);
    if (digits.length >= 3) out += ") " + digits.slice(3, 6);
    if (digits.length >= 6) out += "-" + digits.slice(6, 8);
    if (digits.length >= 8) out += "-" + digits.slice(8, 10);
    return out;
  }
  function phoneDigits(v) { return v.replace(/^\s*\+?38\s*\(?/, "").replace(/\D/g, ""); }
  $$('input[type="tel"]').forEach(function (inp) {
    inp.addEventListener("focus", function () {
      if (!inp.value) { inp.value = "+38 ("; setTimeout(function () { try { inp.setSelectionRange(inp.value.length, inp.value.length); } catch (err) {} }, 0); }
    });
    inp.addEventListener("blur", function () { if (phoneDigits(inp.value).length === 0) inp.value = ""; });
    inp.addEventListener("input", function () {
      var pos = inp.selectionStart === inp.value.length;
      inp.value = fmtPhone(inp.value);
      if (pos) inp.setSelectionRange(inp.value.length, inp.value.length);
      var f = inp.closest(".field"); if (f && phoneDigits(inp.value).length === 10) f.classList.remove("is-invalid");
    });
  });

  /* ---------- forms ---------- */
  var utm = {};
  try {
    var q = new URLSearchParams(location.search);
    ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "fbclid"].forEach(function (k) { if (q.get(k)) utm[k] = q.get(k); });
    if (Object.keys(utm).length) sessionStorage.setItem("yd_utm", JSON.stringify(utm));
    else utm = JSON.parse(sessionStorage.getItem("yd_utm") || "{}");
  } catch (err) { utm = {}; }

  function validate(form) {
    var ok = true;
    $$("[required]", form).forEach(function (el) {
      var f = el.closest(".field") || el.closest(".check");
      var bad = false;
      if (el.type === "checkbox") bad = !el.checked;
      else if (el.type === "tel") bad = phoneDigits(el.value).length !== 10;
      else bad = !el.value.trim() || (el.name === "name" && el.value.trim().length < 2);
      if (f) f.classList.toggle("is-invalid", bad);
      if (bad && ok) { ok = false; el.focus(); }
    });
    return ok;
  }
  $$("form[data-lead]").forEach(function (form) {
    form.setAttribute("novalidate", "");
    $$("input,select,textarea", form).forEach(function (el) {
      el.addEventListener("change", function () { var f = el.closest(".field,.check"); if (f) f.classList.remove("is-invalid"); });
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.elements.website && form.elements.website.value) return; // honeypot
      if (!validate(form)) return;
      var btn = $('button[type="submit"]', form);
      var fd = new FormData(form);
      var data = {};
      fd.forEach(function (v, k) { if (k !== "website") data[k] = v; });
      data.form = form.getAttribute("data-lead");
      data.page = location.pathname;
      data.page_title = d.title;
      data.created = new Date().toISOString();
      for (var k in utm) data[k] = utm[k];
      if (btn) btn.classList.add("is-loading");
      var done = function (ok) {
        if (btn) btn.classList.remove("is-loading");
        var wrap = form.closest("[data-form-wrap]");
        if (ok) {
          track("generate_lead", { form_name: data.form, service: data.service || "", city: data.city || "" });
          if (wrap) wrap.classList.add("is-sent"); else alert("Дякуємо! Ми зв’яжемося з вами найближчим часом.");
          form.reset();
          try { localStorage.setItem("yd_lead", "1"); } catch (err) {}
        } else {
          var errBox = $(".form__error", form);
          if (errBox) { errBox.hidden = false; }
        }
      };
      if (!CFG.formEndpoint) {
        if (w.console) console.warn("[YD] formEndpoint is not configured – lead not sent", data);
        setTimeout(function () { done(true); }, 500);
        return;
      }
      fetch(CFG.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { done(r.ok); })
        .catch(function () { done(false); });
    });
  });

  /* ---------- city preference ---------- */
  function setCity(c) {
    try { localStorage.setItem("yd_city", c); } catch (err) {}
    $$('input[name="city"][value="' + c + '"]').forEach(function (r) { r.checked = true; });
  }
  try { var savedCity = localStorage.getItem("yd_city"); if (savedCity) setCity(savedCity); } catch (err) {}
  if (d.body.getAttribute("data-city")) setCity(d.body.getAttribute("data-city"));
  $$('input[name="city"]').forEach(function (r) { r.addEventListener("change", function () { if (r.checked) setCity(r.value); }); });

  /* ---------- before / after ---------- */
  $$(".ba").forEach(function (ba) {
    var r = $(".ba__range", ba);
    if (!r) return;
    var set = function () { ba.style.setProperty("--pos", r.value + "%"); };
    r.addEventListener("input", set); set();
  });
  $$("[data-ba-tabs]").forEach(function (tabs) {
    var root = tabs.closest("[data-ba-root]");
    var cases = JSON.parse(root.getAttribute("data-cases"));
    var ba = $(".ba", root), cap = $(".ba-cap", root);
    $$("button", tabs).forEach(function (b, i) {
      b.addEventListener("click", function () {
        $$("button", tabs).forEach(function (x) { x.setAttribute("aria-selected", "false"); });
        b.setAttribute("aria-selected", "true");
        var c = cases[i];
        $(".ba__after", ba).src = c.after; $(".ba__after", ba).alt = c.title + " — після";
        $(".ba__before", ba).src = c.before; $(".ba__before", ba).alt = c.title + " — до";
        var r = $(".ba__range", ba); r.value = 50; ba.style.setProperty("--pos", "50%");
        if (cap) cap.innerHTML = "<b>" + c.title + "</b> · " + c.direction;
      });
    });
  });

  /* ---------- carousels ---------- */
  $$("[data-carousel]").forEach(function (c) {
    var track = $(".carousel__track", c);
    var prev = $("[data-prev]", c.parentNode) || $("[data-prev]", c), next = $("[data-next]", c.parentNode) || $("[data-next]", c);
    var scope = c.closest("section") || c;
    prev = $("[data-prev]", scope); next = $("[data-next]", scope);
    function step() { var it = track.children[0]; return it ? it.getBoundingClientRect().width + 20 : 300; }
    function upd() {
      if (!prev || !next) return;
      prev.disabled = track.scrollLeft < 8;
      next.disabled = track.scrollLeft + track.clientWidth > track.scrollWidth - 8;
    }
    if (prev) prev.addEventListener("click", function () { track.scrollBy({ left: -step(), behavior: reduce ? "auto" : "smooth" }); });
    if (next) next.addEventListener("click", function () { track.scrollBy({ left: step(), behavior: reduce ? "auto" : "smooth" }); });
    track.addEventListener("scroll", upd, { passive: true });
    w.addEventListener("resize", upd);
    upd();
  });

  /* ---------- review expand ---------- */
  $$(".rev").forEach(function (r) {
    var p = $("p", r), b = $(".rev__more", r);
    if (!p || !b) return;
    requestAnimationFrame(function () {
      if (p.scrollHeight <= p.clientHeight + 4) { b.hidden = true; return; }
      b.hidden = false;
      b.addEventListener("click", function () { r.classList.toggle("is-open"); b.textContent = r.classList.contains("is-open") ? "Згорнути" : "Читати повністю"; });
    });
  });

  /* ---------- lite youtube ---------- */
  d.addEventListener("click", function (e) {
    var v = e.target.closest("[data-yt]");
    if (!v) return;
    e.preventDefault();
    var id = v.getAttribute("data-yt");
    var f = d.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
    f.title = v.getAttribute("aria-label") || "Відео";
    f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    f.allowFullscreen = true;
    v.innerHTML = ""; v.appendChild(f); v.removeAttribute("data-yt");
    track("video_play", { video_id: id });
  });

  /* ---------- lazy map ---------- */
  d.addEventListener("click", function (e) {
    var b = e.target.closest("[data-map]");
    if (!b) return;
    var f = d.createElement("iframe");
    f.src = b.getAttribute("data-map"); f.loading = "lazy"; f.title = b.getAttribute("data-title") || "Карта";
    f.referrerPolicy = "no-referrer-when-downgrade";
    b.replaceWith(f);
  });

  /* ---------- expand long text ---------- */
  $$("[data-more]").forEach(function (box) {
    if (box.scrollHeight < 700) return;
    box.classList.add("is-collapsed");
    var b = d.createElement("button");
    b.type = "button"; b.className = "btn btn--ghost more-btn"; b.textContent = "Читати далі";
    b.setAttribute("aria-expanded", "false");
    box.after(b);
    b.addEventListener("click", function () {
      var c = box.classList.toggle("is-collapsed");
      b.textContent = c ? "Читати далі" : "Згорнути";
      b.setAttribute("aria-expanded", c ? "false" : "true");
      if (c) box.scrollIntoView({ block: "start" });
    });
  });

  /* ---------- filter: services hub / price list ---------- */
  function norm(s) { return (s || "").toLowerCase().replace(/[’'`ʼ]/g, "").trim(); }
  var hubQ = $("#hub-q");
  if (hubQ) {
    hubQ.addEventListener("input", function () {
      var q = norm(hubQ.value), any = false;
      $$(".hub-cat").forEach(function (cat) {
        var catHit = norm($("h2", cat).textContent).indexOf(q) > -1, n = 0;
        $$("li", cat).forEach(function (li) { var hit = !q || catHit || norm(li.textContent).indexOf(q) > -1; li.hidden = !hit; if (hit) n++; });
        cat.hidden = q && !catHit && !n; if (!cat.hidden) any = true;
      });
      $("#hub-empty").hidden = any;
    });
  }
  var pQ = $("#price-q");
  if (pQ) {
    pQ.addEventListener("input", function () {
      var q = norm(pQ.value), any = false;
      $$(".pcat").forEach(function (cat) {
        var n = 0;
        $$(".prow", cat).forEach(function (r) { var hit = !q || norm(r.textContent).indexOf(q) > -1; r.hidden = !hit; if (hit) n++; });
        cat.hidden = !n; if (n) any = true;
      });
      $("#price-empty").hidden = any;
    });
  }
  var pnav = $$(".plist__nav a");
  if (pnav.length && "IntersectionObserver" in w) {
    pnav[0].classList.add("is-active");
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (en.isIntersecting) {
          pnav.forEach(function (a) { a.classList.toggle("is-active", a.getAttribute("href") === "#" + en.target.id); });
        }
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    $$(".pcat").forEach(function (c) { io2.observe(c); });
  }

  /* ---------- reveal on scroll ---------- */
  var rv = $$(".rv");
  if (!reduce && "IntersectionObserver" in w) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add("is-in"); });

  /* ---------- click tracking ---------- */
  d.addEventListener("click", function (e) {
    var a = e.target.closest("a[href^='tel:'],a[href^='viber:'],a[href*='t.me/'],a[href*='whatsapp']");
    if (a) track("contact_click", { channel: a.href.split(":")[0].indexOf("http") === 0 ? a.hostname : a.href.split(":")[0], location: a.getAttribute("data-loc") || "" });
  });
})();
