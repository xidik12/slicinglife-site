/* Incognito Generation v3: music player.
   Apple Music 30s previews, dock + full-screen Now Playing, Media Session,
   keyboard shortcuts, state kept across in-place navigation and reloads.
   The analyser drives one thing: the groove ring around every visible record (the site's signature motion).
   Nothing animates while the music is paused. */
(() => {
  "use strict";
  const IG = (window.IG = window.IG || {});
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (s) => !isFinite(s) ? "0:00" : `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  const fmtMs = (ms) => fmt(ms / 1000);
  /* music.json is ours, but everything from it that reaches innerHTML or an href is escaped or checked anyway */
  const ytId = (id) => /^[\w-]{6,20}$/.test(String(id || "")) ? String(id) : "";
  const safeUrl = (u) => /^https:\/\//.test(String(u || "")) ? String(u) : "";
  const I = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.14v13.72a1 1 0 0 0 1.52.85l10.8-6.86a1 1 0 0 0 0-1.7L9.52 4.29A1 1 0 0 0 8 5.14z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4.2" height="14" rx="1.2"/><rect x="13.8" y="5" width="4.2" height="14" rx="1.2"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M5 6.5v11a1 1 0 0 0 1.55.83L14 13.2V17a1 1 0 0 0 2 0V7a1 1 0 0 0-2 0v3.8L6.55 5.67A1 1 0 0 0 5 6.5z" transform="translate(2 0)"/></svg>',
    prev: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M19 6.5v11a1 1 0 0 1-1.55.83L10 13.2V17a1 1 0 0 1-2 0V7a1 1 0 0 1 2 0v3.8l7.45-5.13A1 1 0 0 1 19 6.5z" transform="translate(-2 0)"/></svg>',
    shuffle: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 3h5v5M4 20 21 3M21 16v5h-5M15 15l6 6M4 4l5 5"/></svg>',
    repeat: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m17 1 4 4-4 4"/><path d="M3 11V9a4 4 0 0 1 4-4h14M7 23l-4-4 4-4"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>',
    expand: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>',
    close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>',
    vol: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4V5zM15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/></svg>',
    yt: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M9 7.5v9l7.5-4.5z"/></svg>',
  };
  IG.icon = I;
  const store = { get: (k) => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch {} } };

  /* catalogue */
  let cat = null, flat = [];
  IG.catalogue = () => cat ? Promise.resolve(cat) : fetch("/assets/studio/music.json").then((r) => r.json()).then((d) => {
    cat = d; flat = [];
    d.releases.forEach((rel) => rel.tracks.forEach((t) => flat.push({ ...t, release: rel })));
    return d;
  });

  /* audio + analyser */
  const audio = new Audio(); audio.preload = "none"; audio.crossOrigin = "anonymous";
  IG.audio = audio;
  let ac, an, data, cur = -1, shuffle = false, repeat = false;
  audio.volume = store.get("ig-vol") ?? .9;
  function graph() {
    if (ac || !window.AudioContext) return;
    try { ac = new AudioContext(); const src = ac.createMediaElementSource(audio); an = ac.createAnalyser(); an.fftSize = 256; an.smoothingTimeConstant = .8; src.connect(an); an.connect(ac.destination); data = new Uint8Array(an.frequencyBinCount); } catch { ac = null; }
  }

  /* UI */
  let dock, np;
  function build() {
    dock = document.createElement("div");
    dock.className = "dock"; dock.setAttribute("role", "region"); dock.setAttribute("aria-label", "Music player");
    dock.innerHTML = `
      <button class="disc" aria-label="Open now playing"><img alt=""></button>
      <div class="meta"><div class="t"></div><div class="prog" role="slider" aria-label="Seek" aria-valuemin="0" aria-valuemax="30" aria-valuenow="0" aria-valuetext="0:00 of 0:30" tabindex="0"><i></i><b></b></div></div>
      <div class="ctl">
        <canvas class="viz" width="240" height="80" aria-hidden="true"></canvas>
        <button class="ib hide-sm" data-a="prev" aria-label="Previous">${I.prev}</button>
        <button class="ib main" data-a="toggle" aria-label="Play">${I.play}</button>
        <button class="ib" data-a="next" aria-label="Next">${I.next}</button>
        <button class="ib hide-sm" data-a="open" aria-label="Full screen player">${I.expand}</button>
      </div>`;
    document.body.append(dock);
    np = document.createElement("div");
    np.className = "np"; np.setAttribute("role", "dialog"); np.setAttribute("aria-modal", "true"); np.setAttribute("aria-labelledby", "np-title");
    np.innerHTML = `
      <div class="backdrop"></div>
      <button class="ib close" data-a="close" aria-label="Close">${I.close}</button>
      <div class="record"><canvas class="record-ring" width="720" height="720" aria-hidden="true"></canvas><div class="record-disc"><div class="record-label"><img class="art" alt=""></div></div></div>
      <div class="info">
        <span class="label">Now playing</span>
        <h2 class="np-t" id="np-title">Nothing playing yet</h2><p class="sub np-s">Press play on any album or track.</p>
        <div class="prog" role="slider" aria-label="Seek" aria-valuemin="0" aria-valuemax="30" aria-valuenow="0" aria-valuetext="0:00 of 0:30" tabindex="0"><i></i><b></b></div>
        <div class="time"><span class="np-c">0:00</span><span class="np-d">0:30</span></div>
        <div class="bigctl">
          <button class="ib" data-a="shuffle" aria-label="Shuffle" aria-pressed="false">${I.shuffle}</button>
          <button class="ib" data-a="prev" aria-label="Previous">${I.prev}</button>
          <button class="ib main" data-a="toggle" aria-label="Play">${I.play}</button>
          <button class="ib" data-a="next" aria-label="Next">${I.next}</button>
          <button class="ib" data-a="repeat" aria-label="Repeat" aria-pressed="false">${I.repeat}</button>
          <label class="vol">${I.vol}<input type="range" min="0" max="1" step=".01" aria-label="Volume"></label>
        </div>
        <div class="btn-row"><a class="btn sm np-full" target="_blank" rel="noopener">${I.yt} Full track</a><a class="btn ghost sm np-apple" target="_blank" rel="noopener">Apple Music</a></div>
        <ol class="tracks queue"></ol>
      </div>`;
    document.body.append(np);
    $(".vol input", np).value = audio.volume;
    $(".vol input", np).addEventListener("input", (e) => { audio.volume = +e.target.value; store.set("ig-vol", audio.volume); });
    [dock, np].forEach((root) => root.addEventListener("click", (e) => {
      const b = e.target.closest("[data-a]"); if (b) act(b.dataset.a);
      if (e.target.closest(".disc")) open(true);
      const q = e.target.closest(".trk[data-i]"); if (q && root === np) playIndex(+q.dataset.i);
    }));
    $$(".prog", document).forEach(seekable);
  }
  function seekable(bar) {
    const seek = (x) => { const r = bar.getBoundingClientRect(); if (audio.duration) audio.currentTime = Math.min(Math.max((x - r.left) / r.width, 0), 1) * audio.duration; };
    let drag = false;
    bar.addEventListener("pointerdown", (e) => { drag = true; bar.setPointerCapture(e.pointerId); seek(e.clientX); });
    bar.addEventListener("pointermove", (e) => drag && seek(e.clientX));
    bar.addEventListener("pointerup", () => (drag = false));
    bar.addEventListener("keydown", (e) => {
      if (!audio.duration) return;
      const k = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5, PageUp: 10, PageDown: -10 }[e.key];
      if (k) audio.currentTime = Math.min(Math.max(audio.currentTime + k, 0), audio.duration);
      else if (e.key === "Home") audio.currentTime = 0;
      else if (e.key === "End") audio.currentTime = Math.max(audio.duration - 1, 0);
      else return;
      e.preventDefault(); progress();
    });
  }
  function act(a) {
    if (a === "toggle") toggle();
    if (a === "next") next(true);
    if (a === "prev") audio.currentTime > 3 ? (audio.currentTime = 0) : playIndex((cur - 1 + flat.length) % flat.length);
    if (a === "open") open(true);
    if (a === "close") open(false);
    if (a === "shuffle") { shuffle = !shuffle; sync(); }
    if (a === "repeat") { repeat = !repeat; sync(); }
  }
  let opener = null;
  function open(on) {
    if (on === np.classList.contains("open")) return;
    np.classList.toggle("open", on); document.documentElement.style.overflow = on ? "hidden" : "";
    [...document.body.children].forEach((el) => { if (el !== np && el.tagName !== "SCRIPT") el.inert = on; });
    if (on) { opener = document.activeElement; renderQueue(); $("[data-a=close]", np).focus(); }
    else { const back = opener && document.contains(opener) && !opener.closest(".np") ? opener : $(".dock .disc"); opener = null; back?.focus(); }
    loop();
  }
  function trap(e) {
    if (e.key !== "Tab" || !np.classList.contains("open")) return;
    const f = $$('button, [href], input, [tabindex]:not([tabindex="-1"])', np).filter((el) => !el.disabled && el.getClientRects().length);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && (document.activeElement === first || !np.contains(document.activeElement))) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && (document.activeElement === last || !np.contains(document.activeElement))) { e.preventDefault(); first.focus(); }
  }
  function renderQueue() {
    const q = $(".queue", np); if (!flat.length) return;
    const rel = flat[cur]?.release;
    q.innerHTML = flat.map((t, i) => t.release !== rel ? "" : `<li class="trk ${i === cur ? "on" : ""}" data-i="${i}" tabindex="0"><span class="n">${esc(t.n)}</span><span class="t">${esc(t.title)}</span><span class="d">${fmtMs(t.ms)}</span><span></span></li>`).join("");
  }

  function playIndex(i, at = 0, auto = true) {
    if (!flat[i]) return;
    cur = i; const t = flat[i];
    audio.src = t.preview; audio.currentTime = at;
    if (auto) { graph(); ac && ac.resume(); audio.play().catch(() => {}); }
    show(); renderQueue(); media(t); save();
  }
  IG.playIndex = playIndex;
  IG.playPreview = (p) => IG.catalogue().then(() => { const i = flat.findIndex((t) => t.preview === p); if (i >= 0) i === cur ? toggle() : playIndex(i); });
  IG.playRelease = (id) => IG.catalogue().then(() => { const i = flat.findIndex((t) => String(t.release.id) === String(id)); if (i < 0) return; flat[cur]?.release.id == id ? toggle() : playIndex(i); });
  IG.shuffleAll = () => IG.catalogue().then(() => { shuffle = true; playIndex(Math.floor(Math.random() * flat.length)); });
  IG.pause = () => audio.pause();
  function toggle() { if (cur < 0) return IG.shuffleAll(); graph(); ac && ac.resume(); audio.paused ? audio.play().catch(() => {}) : audio.pause(); }
  function next(manual) {
    if (!flat.length) return;
    if (repeat && !manual) return playIndex(cur);
    playIndex(shuffle ? Math.floor(Math.random() * flat.length) : (cur + 1) % flat.length);
  }
  audio.addEventListener("ended", () => next(false));
  ["play", "pause"].forEach((ev) => audio.addEventListener(ev, () => { sync(); save(); }));
  function progress() {
    const d = audio.duration || 30, p = audio.duration ? audio.currentTime / audio.duration * 100 : 0;
    $$(".prog b").forEach((b) => (b.style.width = p + "%"));
    $$(".prog[role=slider]").forEach((s) => {
      s.setAttribute("aria-valuemax", Math.round(d)); s.setAttribute("aria-valuenow", Math.round(audio.currentTime));
      s.setAttribute("aria-valuetext", `${fmt(audio.currentTime)} of ${fmt(d)}`);
    });
    $(".np-c", np).textContent = fmt(audio.currentTime); $(".np-d", np).textContent = fmt(d);
  }
  audio.addEventListener("timeupdate", () => { progress(); if (Math.round(audio.currentTime) % 3 === 0) save(); });
  audio.addEventListener("loadedmetadata", progress);

  function show() {
    const t = flat[cur]; if (!t) return;
    const art = t.release.art.replace("600x600", "300x300");
    dock.classList.add("on"); document.documentElement.style.setProperty("--player-h", innerWidth < 640 ? "92px" : "100px");
    $(".disc img", dock).src = art;
    $(".meta .t", dock).innerHTML = `${esc(t.title)}<small>${esc(t.release.title)}</small>`;
    $(".record-label img", np).src = t.release.art;
    $(".np-t", np).textContent = t.title; $(".np-s", np).textContent = `${t.release.title} · ${t.release.year} · Incognito Generation`;
    $(".np-full", np).href = ytId(t.yt) ? `https://www.youtube.com/watch?v=${ytId(t.yt)}` : safeUrl(t.apple) || "#"; $(".np-apple", np).href = safeUrl(t.apple) || "#";
    sync();
  }
  function sync() {
    const on = !audio.paused, t = flat[cur];
    dock.classList.toggle("playing", on); np.classList.toggle("playing", on);
    document.documentElement.classList.toggle("is-playing", on && !RM);
    $$("img[data-now-art]").forEach((im) => { if (t) { im.src = t.release.art.replace("600x600", "400x400"); im.classList.add("art"); im.alt = t.release.title + " cover art"; } });
    $$("[data-a=toggle]").forEach((b) => { b.innerHTML = on ? I.pause : I.play; b.setAttribute("aria-label", on ? "Pause" : "Play"); });
    $$("[data-a=shuffle]").forEach((b) => { b.classList.toggle("on", shuffle); b.setAttribute("aria-pressed", shuffle); });
    $$("[data-a=repeat]").forEach((b) => { b.classList.toggle("on", repeat); b.setAttribute("aria-pressed", repeat); });
    $$("[data-preview]").forEach((el) => el.classList.toggle("on", !!t && el.dataset.preview === t.preview && on));
    $$("[data-release]").forEach((el) => el.classList.toggle("playing", !!t && String(t.release.id) === el.dataset.release && on));
    $$("[data-play-all]").forEach((b) => { const lab = $(".lab", b); if (lab) lab.textContent = on ? "Pause" : (b.dataset.label || "Play our music"); });
    loop();
  }
  function media(t) {
    if (!("mediaSession" in navigator)) return;
    navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: "Incognito Generation", album: t.release.title, artwork: [{ src: t.release.art, sizes: "600x600", type: "image/jpeg" }] });
    [["play", () => audio.play()], ["pause", () => audio.pause()], ["nexttrack", () => next(true)], ["previoustrack", () => act("prev")]].forEach(([a, f]) => { try { navigator.mediaSession.setActionHandler(a, f); } catch {} });
  }
  function save() { if (cur >= 0) store.set("ig-player", { p: flat[cur].preview, t: audio.currentTime, on: !audio.paused, shuffle, repeat }); }
  function restore() {
    const s = store.get("ig-player"); if (!s) return;
    IG.catalogue().then(() => { const i = flat.findIndex((t) => t.preview === s.p); if (i < 0) return; shuffle = s.shuffle; repeat = s.repeat; playIndex(i, s.t || 0, false); });
  }

  /* visualizers: dock bars + the groove ring around each visible record.
     The loop runs only while audio is playing and the tab is visible; paused, it paints one still frame and stops. */
  let raf = 0;
  const live = () => !RM && np && !audio.paused && !document.hidden;
  function loop() {
    if (raf) return;
    if (live()) raf = requestAnimationFrame(draw);
    else if (np) still();
  }
  function still() { $$("canvas.record-ring").forEach((c) => ring(c, null)); if (dock?.classList.contains("on")) bars(false); }
  document.addEventListener("visibilitychange", () => { if (document.hidden && raf) { cancelAnimationFrame(raf); raf = 0; } else loop(); });
  function ring(c, vals) {
    const x = c.getContext("2d"), w = c.width, cx = w / 2, r0 = w * .43, n = 120;
    x.clearRect(0, 0, w, w); x.lineCap = "round"; x.lineWidth = w / 260;
    for (let i = 0; i < n; i++) {
      const v = vals ? vals[Math.floor((i < n / 2 ? i : n - i) * .9)] / 255 : 0, a = i / n * Math.PI * 2 - Math.PI / 2, len = w * (.006 + v * .05);
      x.strokeStyle = `hsla(${255 + v * 25}, ${60 + v * 30}%, ${55 + v * 25}%, ${(.3 + v * .7).toFixed(2)})`;
      x.beginPath(); x.moveTo(cx + Math.cos(a) * r0, cx + Math.sin(a) * r0); x.lineTo(cx + Math.cos(a) * (r0 + len), cx + Math.sin(a) * (r0 + len)); x.stroke();
    }
  }
  function bars(on) {
    const v = $("canvas.viz", dock); if (!v || !v.getClientRects().length) return;
    const x = v.getContext("2d"), n = 20, w = v.width / n; x.clearRect(0, 0, v.width, v.height); x.fillStyle = "#a99bff";
    for (let i = 0; i < n; i++) { const val = on ? data[Math.floor(i * 2.5)] / 255 : .06; const h = Math.max(4, val * v.height); x.beginPath(); x.roundRect(i * w + 2, (v.height - h) / 2, w - 4, h, 3); x.fill(); }
  }
  function draw() {
    raf = 0;
    if (!live()) return still();
    const on = !!an;
    if (on) an.getByteFrequencyData(data);
    if (dock.classList.contains("on")) bars(on);
    $$("canvas.record-ring").forEach((c) => { const r = c.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight && r.width) ring(c, on ? data : null); });
    raf = requestAnimationFrame(draw);
  }

  /* page renderers (called by ig.js on every page swap) */
  const trackRow = (t, i, withRel) => `<li class="trk" data-preview="${esc(t.preview)}" data-i="${i}" tabindex="0"><span class="n">${esc(t.n)}</span><span class="t">${esc(t.title)}${withRel ? `<small>${esc(t.release.title)}</small>` : ""}</span><span class="d">${fmtMs(t.ms)}</span>${ytId(t.yt) ? `<a href="https://www.youtube.com/watch?v=${ytId(t.yt)}" target="_blank" rel="noopener" aria-label="Video: ${esc(t.title)}">Video</a>` : "<span></span>"}</li>`;
  const artUrl = (r, px) => esc(safeUrl(r.art).replace("600x600", `${px}x${px}`));
  const cover = (r, px) => `<div class="cover" data-release="${esc(r.id)}"><div class="art"><img src="${artUrl(r, px)}" alt="${esc(r.title)} cover art" width="${px}" height="${px}" loading="lazy" decoding="async"><button class="play" data-play-release="${esc(r.id)}" aria-label="Play ${esc(r.title)}">${I.play}</button></div><b>${esc(r.title)}</b><small class="tnum">${r.single ? "Single" : "Album"} · ${esc(r.year)}${r.single ? "" : ` · ${r.tracks.length} tracks`}</small></div>`;
  /* one open tracklist at a time (an accordion by release), the newest album open on arrival */
  const album = (r, k) => {
    const rows = flat.map((t, i) => t.release === r ? trackRow(t, i, false) : "").join("");
    return `<article class="album">${cover(r, 400)}<div><h3>${esc(r.title)}</h3><p class="meta tnum">${esc(r.year)} · ${esc(r.genre || "")} · ${r.tracks.length} tracks</p><div class="btn-row"><button class="btn sm" data-play-release="${esc(r.id)}">${I.play}<span>Play the album</span></button><a class="btn ghost sm" href="${esc(safeUrl(r.apple))}" target="_blank" rel="noopener">Apple Music</a></div><details name="tracklists"${k === 0 ? " open" : ""}><summary>Tracklist</summary><ol class="tracks">${rows}</ol></details></div></article>`;
  };
  IG.pageInit = (root) => {
    IG.catalogue().then((d) => {
      const albums = d.releases.filter((r) => !r.single), singles = d.releases.filter((r) => r.single);
      $$("[data-covers]", root).forEach((el) => { el.innerHTML = albums.slice(0, +el.dataset.covers || 4).map((r) => cover(r, 400)).join(""); });
      $$("[data-albums]", root).forEach((el) => { el.innerHTML = albums.map(album).join(""); });
      $$("[data-singles]", root).forEach((el) => { el.innerHTML = singles.map((r) => cover(r, 300)).join(""); });
      $$("[data-videos]", root).forEach((el) => {
        const seen = new Set(), vids = [], show = +el.dataset.videos || 99;
        flat.forEach((t) => { const id = ytId(t.yt); if (id && !seen.has(id)) { seen.add(id); vids.push({ id, title: t.title, sub: t.release.title }); } });
        (d.extraVideos || []).forEach((v) => { const id = ytId(v.id); if (id && !seen.has(id)) { seen.add(id); vids.push({ ...v, id }); } });
        el.innerHTML = vids.map((v, i) => `<div class="vid"${i >= show ? " hidden" : ""}><div class="box"><img src="https://i.ytimg.com/vi/${v.id}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><button data-yt="${v.id}" aria-label="Play video: ${esc(v.title)}"><span>${I.play}</span></button></div><div class="cap"><b>${esc(v.title)}</b><span>${esc(v.sub)}</span></div></div>`).join("");
        const more = el.parentElement.querySelector("[data-more-videos]");
        if (more) { more.hidden = vids.length <= show; const s = more.querySelector("span"); if (s) s.textContent = `Show all ${vids.length} videos`; }
      });
      $$("[data-count-tracks]", root).forEach((el) => (el.textContent = flat.length));
      sync();
      if (window.IGpost) window.IGpost(root);
    });
    $$("canvas.record-ring", root).forEach((c) => ring(c, null));
  };
  document.addEventListener("click", (e) => {
    const r = e.target.closest("[data-play-release]"); if (r) { e.preventDefault(); IG.playRelease(r.dataset.playRelease); return; }
    const a = e.target.closest("[data-play-all]"); if (a) { e.preventDefault(); cur >= 0 ? toggle() : IG.shuffleAll(); return; }
    const t = e.target.closest(".trk[data-preview]"); if (t && !e.target.closest("a")) IG.playPreview(t.dataset.preview);
    const al = e.target.closest(".cover[data-release]"); if (al && !e.target.closest("button, a")) IG.playRelease(al.dataset.release);
  });
  document.addEventListener("keydown", (e) => {
    trap(e);
    if (e.key === "Escape" && np?.classList.contains("open")) { open(false); return; }
    if (e.target.closest("input, textarea, select, [contenteditable]")) return;
    if (e.target.closest(".trk") && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); e.target.click(); return; }
    if (cur < 0) return;
    if (e.code === "Space" && e.target.closest(".dock .prog, .np .prog")) { e.preventDefault(); toggle(); }
    if (e.key === "MediaTrackNext") next(true);
  });
  document.addEventListener("DOMContentLoaded", () => { build(); restore(); });
})();
