/* Incognito Generation v3: page engine.
   In-place navigation for every page on the domain (the music keeps playing),
   nav state, the hero poster, the Slicing Life trailer, video picture-in-picture,
   the Elemental Arena element ring, and the contact + waitlist forms.
   Motion lives in CSS (load sequence, scroll-driven reveals); nothing here gates visibility. */
(() => {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const IG = (window.IG = window.IG || {});

  /* ------------------------------------------------------------- nav */
  function nav() {
    const n = $(".nav"), b = $(".menu-btn"), ul = $("#nav-links");
    if (!n) return;
    const solid = () => n.classList.toggle("solid", scrollY > 24 || !$(".hero.home, .hero.over"));
    addEventListener("scroll", solid, { passive: true }); IG.navSolid = solid; solid();
    b?.addEventListener("click", () => {
      const o = b.getAttribute("aria-expanded") !== "true";
      b.setAttribute("aria-expanded", o); ul.classList.toggle("open", o); n.classList.toggle("open", o);
      document.documentElement.style.overflow = o ? "hidden" : "";
    });
    addEventListener("keydown", (e) => { if (e.key === "Escape" && ul.classList.contains("open")) { closeMenu(); b.focus(); } });
  }
  function closeMenu() {
    $(".menu-btn")?.setAttribute("aria-expanded", "false"); $("#nav-links")?.classList.remove("open"); $(".nav")?.classList.remove("open");
    document.documentElement.style.overflow = "";
  }
  function markNav() {
    const here = location.pathname.replace(/index\.html$/, "");
    $$("#nav-links a").forEach((a) => {
      const p = new URL(a.href).pathname;
      const on = p === here || (p !== "/" && here.startsWith(p));
      on ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
    });
  }

  /* ------------------------------------------- hero poster: the worlds, one at a time */
  function poster(root) {
    $$("[data-cycle]", root).forEach((p) => {
      const imgs = $$("img", p), cap = $("[data-cycle-cap]", p);
      if (imgs.length < 2 || RM) return;
      let i = 0;
      const t = setInterval(() => {
        if (!document.contains(p)) return clearInterval(t);
        if (document.hidden) return;
        const nx = imgs[(i + 1) % imgs.length];
        if (!nx.complete) { nx.loading = "eager"; return; }
        imgs[i].classList.remove("on"); i = (i + 1) % imgs.length; imgs[i].classList.add("on");
        if (cap) cap.textContent = imgs[i].dataset.name || "";
      }, 6000);
      // fetch the other worlds only after the page has settled
      addEventListener("load", () => imgs.forEach((im) => (im.loading = "eager")), { once: true });
    });
  }

  /* ------------------------------------------- Slicing Life: loop until asked, then the real trailer */
  function trailer(root) {
    $$("[data-trailer]", root).forEach((wrap) => {
      const v = $("video", wrap), btn = $(".play-trailer", wrap);
      if (!v || v._t) return; v._t = 1;
      if (!RM) { v.src = v.dataset.loop; v.play().catch(() => {}); }
      btn?.addEventListener("click", () => {
        IG.pause && IG.pause();
        v.src = v.dataset.full; v.muted = false; v.loop = false; v.controls = true; v.play().catch(() => {});
        btn.remove();
      });
    });
  }

  /* ------------------------------------------------ video lite embeds + PiP */
  let vidBound = false, dockBox = null;
  function videos() {
    if (vidBound) return; vidBound = true;
    document.addEventListener("click", (e) => {
      const more = e.target.closest("[data-more-videos]");
      if (more) { $$(".videos .vid[hidden]").forEach((v) => (v.hidden = false)); more.remove(); return; }
      const b = e.target.closest(".vid .box button[data-yt]"); if (!b) return;
      const box = b.closest(".box"), id = b.dataset.yt;
      IG.pause && IG.pause();
      $$(".vid .box iframe").forEach((f) => undock(f.closest(".box"), true));
      const f = document.createElement("iframe");
      f.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&modestbranding=1`;
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true; f.title = b.getAttribute("aria-label") || "Video";
      box.querySelectorAll("img,button[data-yt]").forEach((n) => (n.hidden = true));
      box.append(f);
      if (!$(".undock", box)) {
        const u = document.createElement("button"); u.className = "undock"; u.textContent = "×"; u.setAttribute("aria-label", "Close video");
        u.addEventListener("click", () => undock(box, true)); box.append(u);
      }
      dockBox = box; checkDock();
    });
  }
  function undock(box, stop) {
    if (!box) return;
    if (stop) { $("iframe", box)?.remove(); box.querySelectorAll("img,button[data-yt]").forEach((n) => (n.hidden = false)); }
    box.classList.remove("docked"); box.closest(".vid")?.classList.remove("pipped");
  }
  function checkDock() {
    if (!dockBox) return;
    if (!document.contains(dockBox) || !$("iframe", dockBox)) { dockBox = null; return; }
    const vid = dockBox.closest(".vid"), r = vid.getBoundingClientRect();
    const out = r.bottom < 70 || r.top > innerHeight - 40;
    dockBox.classList.toggle("docked", out); vid.classList.toggle("pipped", out);
  }
  addEventListener("scroll", checkDock, { passive: true }); addEventListener("resize", checkDock);

  /* ------------------------------------------------ arena: element ring + beasts */
  const RING = ["fire", "ice", "air", "earth", "lightning", "water"];
  const VERB = { fire: "burns", ice: "freezes", air: "scatters", earth: "grounds", lightning: "strikes", water: "douses" };
  function arena(root) {
    $$("[data-ring]", root).forEach((w) => {
      const nodes = $$(".node", w), txt = $("[data-ring-text]", w);
      const pick = (el) => {
        const i = RING.indexOf(el), prey = RING[(i + 1) % 6], pred = RING[(i + 5) % 6];
        nodes.forEach((n) => { n.classList.toggle("on", n.dataset.el === el); n.classList.toggle("prey", n.dataset.el === prey); n.classList.toggle("pred", n.dataset.el === pred); n.setAttribute("aria-pressed", n.dataset.el === el); });
        txt.textContent = `${el[0].toUpperCase() + el.slice(1)} ${VERB[el]} ${prey}, fears ${pred}`;
      };
      nodes.forEach((n) => n.addEventListener("click", () => pick(n.dataset.el)));
      pick(RING[0]);
    });
    loops(root);
  }

  /* muted pixel-art loops (were GIFs): load near the viewport, play only while visible, never under reduced motion */
  let loopIO = null;
  function loops(root) {
    const vids = $$("video.loopv", root);
    if (!vids.length) return;
    const run = (v) => { if (!RM && !document.hidden && v._vis) v.play().catch(() => {}); else v.pause(); };
    loopIO = loopIO || new IntersectionObserver((es) => es.forEach((e) => {
      const v = e.target; v._vis = e.isIntersecting;
      if (v._vis && !v.getAttribute("src") && !RM) { v.src = v.dataset.loop; }
      run(v);
    }), { rootMargin: "200px 0px" });
    vids.forEach((v) => {
      if (v._l) return; v._l = 1; loopIO.observe(v);
      const atk = v.dataset.attack, fig = v.closest("figure");
      if (atk && fig && !RM) {
        fig.addEventListener("pointerenter", () => { v.src = atk; run(v); });
        fig.addEventListener("pointerleave", () => { v.src = v.dataset.loop; run(v); });
      }
    });
  }
  document.addEventListener("visibilitychange", () => $$("video.loopv").forEach((v) => (document.hidden ? v.pause() : v._vis && !RM && v.play().catch(() => {}))));

  /* ---------------------------------------------------------- forms */
  async function post(to, data) {
    const r = await fetch("https://formsubmit.co/ajax/" + to, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || String(j.success) !== "true") throw new Error("send failed");
  }
  function contact(root) {
    $$("form[data-contact]", root).forEach((form) => {
      if (form._c) return; form._c = 1;
      const status = $(".form-status", form);
      const topic = new URLSearchParams(location.search).get("topic");
      if (topic && [...form.topic.options].some((o) => o.value === topic)) form.topic.value = topic;
      const check = (el) => { const ok = el.checkValidity() && el.value.trim() !== ""; el.closest(".field").classList.toggle("invalid", !ok); el.setAttribute("aria-invalid", !ok); return ok; };
      // errors clear while typing, so the layout is settled before the Send click (a blur-time shift used to swallow that click)
      $$("[required]", form).forEach((el) => {
        el.addEventListener("input", () => el.closest(".field").classList.contains("invalid") && check(el));
        el.addEventListener("blur", () => el.value && !el.closest(".field").classList.contains("invalid") && !el.checkValidity() && check(el));
      });
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const bad = $$("[required]", form).filter((el) => !check(el));
        if (bad.length) return bad[0].focus();
        const btn = $("button[type=submit]", form), label = btn.textContent;
        btn.disabled = true; btn.textContent = "Sending...";
        const data = { name: form.name.value.trim(), email: form.email.value.trim(), topic: form.topic.value, message: form.message.value.trim(),
          _subject: `[incognitogeneration.com] ${form.topic.value}: ${form.name.value.trim()}`, _template: "table", _captcha: "false", _honey: form._honey.value };
        try { await post(form.dataset.to, data); form.reset(); status.className = "form-status ok"; status.textContent = "Thanks, your message is on its way. We usually reply within two working days."; }
        catch { status.className = "form-status bad"; status.innerHTML = `We couldn't send that from here. <a href="mailto:${form.dataset.to}?subject=${encodeURIComponent(data._subject)}&body=${encodeURIComponent(`${data.message}\n\n${data.name}\n${data.email}`)}">Send it by email instead</a>, nothing you typed is lost.`; }
        finally { btn.disabled = false; btn.textContent = label; status.focus(); }
      });
    });
  }
  function waitlist(root) {
    $$("form[data-waitlist]", root).forEach((form) => {
      if (form._w) return; form._w = 1;
      const status = $(".form-status", form);
      const pre = new URLSearchParams(location.search).get("wl");
      if (pre) $$('input[name="games"]', form).forEach((c) => { if (pre.split(",").includes(c.value)) c.checked = true; });
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const email = form.email, games = $$('input[name="games"]:checked', form).map((c) => c.dataset.title);
        const okMail = email.checkValidity() && email.value.trim();
        email.closest(".field").classList.toggle("invalid", !okMail);
        const gf = $(".games-field", form); gf.classList.toggle("invalid", !games.length);
        if (!okMail) return email.focus();
        if (!games.length) return $('input[name="games"]', form).focus();
        const btn = $("button[type=submit]", form), label = btn.textContent;
        btn.disabled = true; btn.textContent = "Joining...";
        const data = { email: email.value.trim(), name: form.name.value.trim(), games: games.join(", "), platform: form.platform.value,
          _subject: `[incognitogeneration.com] Waitlist: ${games.join(", ")}`, _template: "table", _captcha: "false", _honey: form._honey.value };
        try { await post(form.dataset.to, data); form.reset(); status.className = "form-status ok"; status.textContent = `You're on the list for ${games.join(", ")}. We'll email you when there's news, and nothing else.`; }
        catch { status.className = "form-status bad"; status.innerHTML = `We couldn't add you from here. <a href="mailto:${form.dataset.to}?subject=${encodeURIComponent(data._subject)}&body=${encodeURIComponent("Please add me to the waitlist: " + data.games + "\n" + data.email)}">Send it by email instead</a>.`; }
        finally { btn.disabled = false; btn.textContent = label; status.focus(); }
      });
    });
  }

  /* ---------------------------------------------------- page lifecycle */
  function init(root = document) {
    poster(root); trailer(root); videos(); arena(root); contact(root); waitlist(root);
    IG.pageInit && IG.pageInit(root);
  }

  /* A malformed or hostile #hash must never throw inside the page swap. */
  function byHash(hash) {
    if (!hash || hash.length < 2) return null;
    try { return document.getElementById(decodeURIComponent(hash.slice(1))); } catch { return null; }
  }

  /* In-place navigation: same-origin page links swap <main> (and the game sub-nav) so the player never stops. */
  const isPage = (u) => u.origin === location.origin && /(\/|\.html)$/.test(u.pathname) && !u.pathname.startsWith("/assets/");
  async function go(url, push = true) {
    let html;
    try { const r = await fetch(url.pathname, { headers: { "X-Requested-With": "ig" } }); if (!r.ok) throw 0; html = await r.text(); }
    catch { location.href = url.href; return; }
    const doc = new DOMParser().parseFromString(html, "text/html");
    const nm = $("main#main", doc);
    if (!nm || !$('meta[name="ig-layout"]', doc)) { location.href = url.href; return; }
    const swap = () => {
      $("main#main").replaceWith(document.adoptNode(nm));
      const sub = $(".subnav", doc), cur = $(".subnav");
      if (cur && sub) cur.replaceWith(document.adoptNode(sub)); else if (cur) cur.remove(); else if (sub) $(".nav").after(document.adoptNode(sub));
      document.title = doc.title;
      ["description"].forEach((n) => { const d = $(`meta[name="${n}"]`, doc); if (d) $(`meta[name="${n}"]`)?.setAttribute("content", d.content); });
      document.body.dataset.page = doc.body.dataset.page || "";
      if (push) history.pushState({}, "", url.href);
      closeMenu(); markNav();
      const target = byHash(url.hash);
      if (target) target.scrollIntoView(); else scrollTo({ top: 0, behavior: "instant" });
      IG.navSolid && IG.navSolid();
      init($("main"));
      $("main h1")?.setAttribute("tabindex", "-1"); $("main h1")?.focus({ preventScroll: true });
    };
    if (RM || !document.startViewTransition) return swap();
    document.startViewTransition(swap);
  }
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || a.target === "_blank" || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.hasAttribute("download")) return;
    const u = new URL(a.href, location.href);
    if (!isPage(u)) return;
    if (u.pathname === location.pathname && u.hash) return;
    e.preventDefault(); go(u, true);
  });
  addEventListener("popstate", () => { const u = new URL(location.href); isPage(u) ? go(u, false) : location.reload(); });

  document.addEventListener("DOMContentLoaded", () => { nav(); markNav(); init(document); });
})();
