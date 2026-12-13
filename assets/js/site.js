/* Crown Shisha Catering: site behaviour. Everything works without it; this adds polish. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } },
  };
  const SITE = window.CROWN || {};
  document.documentElement.classList.add("js");

  /* Toast */
  let toastTimer;
  const toast = (msg) => {
    let t = $(".toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add("show");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 4200);
  };

  /* Theme */
  const themeBtn = $(".theme-toggle");
  const applyTheme = (t) => {
    document.documentElement.setAttribute("data-theme", t);
    const meta = $('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "light" ? "#fbf7ef" : "#100d0a");
    if (themeBtn) themeBtn.setAttribute("aria-label", t === "light" ? "Switch to dark theme" : "Switch to light theme");
  };
  applyTheme(document.documentElement.getAttribute("data-theme") || "dark");
  themeBtn?.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
    applyTheme(next); store.set("crown-theme", next);
  });

  /* Mobile menu */
  const menuBtn = $(".menu-btn"), nav = $("#site-nav");
  const setMenu = (open) => {
    nav?.classList.toggle("open", open);
    document.body.classList.toggle("menu-open", open);
    menuBtn?.setAttribute("aria-expanded", String(open));
    menuBtn?.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  };
  menuBtn?.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
  $$("#site-nav a").forEach((a) => a.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav?.classList.contains("open")) { setMenu(false); menuBtn.focus(); } });

  /* Header state and back to top */
  const header = $(".header"), toTop = $(".to-top");
  const onScroll = () => {
    const y = window.scrollY;
    header?.classList.toggle("scrolled", y > 8);
    toTop?.classList.toggle("show", y > 700);
  };
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();
  toTop?.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

  /* Reveal on scroll */
  const reveals = $$(".reveal");
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach((el) => io.observe(el));
  } else reveals.forEach((el) => el.classList.add("in"));

  /* Count-up stats */
  const counters = $$("[data-count]");
  if (counters.length && "IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const co = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return; co.unobserve(en.target);
      const el = en.target, raw = el.textContent, n = parseInt(raw, 10), suffix = raw.replace(/^\d+/, "");
      if (!Number.isFinite(n)) return;
      const t0 = performance.now(), dur = 1400;
      const tick = (t) => { const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3); el.textContent = Math.round(n * e) + suffix; if (p < 1) requestAnimationFrame(tick); else el.textContent = raw; };
      requestAnimationFrame(tick);
    }), { threshold: 0.6 });
    counters.forEach((c) => co.observe(c));
  }

  /* ---------- Flavour menu: filter, search, build a mix ---------- */
  const fGrid = $("#flavour-grid");
  const MIX_KEY = "crown-mix", MIX_MAX = 3;
  const getMix = () => store.get(MIX_KEY, []).filter((s) => typeof s === "string").slice(0, MIX_MAX);
  const setMix = (m) => { store.set(MIX_KEY, m.slice(0, MIX_MAX)); renderMix(); };
  const nameOf = (slug) => (SITE.flavours || {})[slug] || slug.replace(/-/g, " ");
  const tray = $(".mix-tray");
  function renderMix() {
    const mix = getMix();
    $$(".pick").forEach((b) => {
      const on = mix.includes(b.dataset.slug);
      b.setAttribute("aria-pressed", String(on));
      b.textContent = on ? "In your mix ✓" : "Add to my mix";
    });
    if (tray) {
      const list = $(".mix-list", tray);
      list.innerHTML = "";
      mix.forEach((s) => { const sp = document.createElement("span"); sp.textContent = nameOf(s); list.appendChild(sp); });
      $("strong", tray).textContent = `Your mix ${mix.length}/${MIX_MAX}`;
      tray.classList.toggle("show", mix.length > 0);
    }
    const mixField = $("#flavours-field");
    if (mixField && !mixField.dataset.touched) mixField.value = mix.map(nameOf).join(", ");
  }
  if (fGrid) {
    const cards = $$(".flavour", fGrid), chips = $$(".chip[data-filter]"), q = $("#flavour-search"), empty = $("#flavour-empty"), count = $("#flavour-count");
    let filter = new URLSearchParams(location.search).get("collection") || "all";
    const apply = () => {
      const term = (q?.value || "").trim().toLowerCase();
      let shown = 0;
      cards.forEach((c) => {
        const okCol = filter === "all" || c.dataset.collection === filter;
        const okTerm = !term || c.dataset.search.includes(term);
        c.hidden = !(okCol && okTerm); if (!c.hidden) shown++;
      });
      chips.forEach((ch) => ch.setAttribute("aria-pressed", String(ch.dataset.filter === filter)));
      if (empty) empty.hidden = shown > 0;
      if (count) count.textContent = `${shown} flavour${shown === 1 ? "" : "s"}`;
    };
    chips.forEach((ch) => ch.addEventListener("click", () => {
      filter = ch.dataset.filter; apply();
      const u = new URL(location.href); if (filter === "all") u.searchParams.delete("collection"); else u.searchParams.set("collection", filter);
      history.replaceState(null, "", u);
    }));
    q?.addEventListener("input", apply);
    apply();
    $$(".pick").forEach((b) => b.addEventListener("click", () => {
      const mix = getMix(), s = b.dataset.slug, i = mix.indexOf(s);
      if (i >= 0) mix.splice(i, 1);
      else if (mix.length >= MIX_MAX) { toast(`Your mix holds ${MIX_MAX} flavours. Remove one to add another.`); return; }
      else mix.push(s);
      setMix(mix);
    }));
    $(".mix-clear")?.addEventListener("click", () => setMix([]));
  }
  renderMix();

  /* ---------- Package planner ---------- */
  const planner = $("#planner");
  if (planner) {
    const g = $("#pl-guests"), h = $("#pl-hours"), go = $("#pl-guests-out"), ho = $("#pl-hours-out");
    const rec = $("#pl-rec"), why = $("#pl-why"), link = $("#pl-link");
    const update = () => {
      const guests = +g.value, hours = +h.value;
      go.textContent = guests >= 250 ? "250+" : guests; ho.textContent = hours >= 10 ? "Full day" : `${hours} h`;
      let pkg = "Essential", reason = "10 shishas and one attendant for 4 hours suit a cozy gathering of this size.";
      if (guests > 120 || hours > 6) { pkg = "Executive"; reason = "20 shishas, a dedicated event manager and full-day service cover a large crowd or a long event."; }
      else if (guests > 50 || hours > 4) { pkg = "Premium"; reason = "15 shishas and two attendants over 6 hours keep a celebration of this size flowing."; }
      rec.textContent = pkg; why.textContent = reason;
      link.href = `${SITE.base || ""}/contact/?package=${pkg.toLowerCase()}&guests=${guests}`;
    };
    g.addEventListener("input", update); h.addEventListener("input", update); update();
  }

  /* ---------- Booking form ---------- */
  const form = $("#booking-form");
  if (form) {
    const steps = $$(".step", form), prog = $$(".progress li");
    let cur = 0;
    const params = new URLSearchParams(location.search);
    const pkgSel = $("#package"); if (params.get("package") && pkgSel) pkgSel.value = params.get("package");
    const guestsIn = $("#guests"); if (params.get("guests") && guestsIn) guestsIn.value = params.get("guests");
    const typeParam = params.get("event"); if (typeParam) { const r = form.querySelector(`input[name="eventType"][value="${CSS.escape(typeParam)}"]`); if (r) r.checked = true; }
    const dateIn = $("#date");
    if (dateIn) { const d = new Date(); dateIn.min = d.toISOString().slice(0, 10); d.setFullYear(d.getFullYear() + 2); dateIn.max = d.toISOString().slice(0, 10); }
    $("#flavours-field")?.addEventListener("input", (e) => { e.target.dataset.touched = "1"; });
    const saved = store.get("crown-booking", null);
    if (saved && typeof saved === "object") {
      Object.entries(saved).forEach(([k, v]) => {
        const el = form.elements[k]; if (!el || !v) return;
        if (el instanceof RadioNodeList) { const r = [...el].find((x) => x.value === v); if (r && !form.querySelector(`input[name="${k}"]:checked`)) r.checked = true; }
        else if (!el.value) el.value = v;
      });
    }
    const data = () => Object.fromEntries(new FormData(form).entries());
    form.addEventListener("input", () => { const d = data(); delete d.website; store.set("crown-booking", d); });

    const show = (i, move = true) => {
      cur = i;
      steps.forEach((s, j) => { s.hidden = j !== i; });
      prog.forEach((p, j) => { p.classList.toggle("done", j < i); p.classList.toggle("current", j === i); if (j === i) p.setAttribute("aria-current", "step"); else p.removeAttribute("aria-current"); });
      if (i === steps.length - 1) buildSummary();
      if (!move) return;
      const h = $("h2", steps[i]); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
      form.scrollIntoView({ behavior: "smooth", block: "start" });
    };
    const validStep = (i) => {
      let ok = true;
      $$("input, select, textarea", steps[i]).forEach((el) => {
        const box = el.closest(".field"); const err = box?.querySelector(".error");
        if (!el.checkValidity()) {
          ok = false;
          if (err) err.textContent = el.type === "radio" ? "Please choose one." : el.validationMessage;
        } else if (err) err.textContent = "";
      });
      if (!ok) { const bad = $$("input, select, textarea", steps[i]).find((el) => !el.checkValidity()); bad?.focus(); }
      return ok;
    };
    $$("[data-next]", form).forEach((b) => b.addEventListener("click", () => { if (validStep(cur)) show(cur + 1); }));
    $$("[data-prev]", form).forEach((b) => b.addEventListener("click", () => show(cur - 1)));

    const label = { corporate: "Corporate event", wedding: "Wedding", birthday: "Birthday", private: "Private party", graduation: "Graduation", cultural: "Cultural or religious celebration", other: "Other" };
    const pkgLabel = { essential: "Essential", premium: "Premium", executive: "Executive", unsure: "Help me choose" };
    const lines = () => {
      const d = data();
      return [
        ["Name", d.name], ["Email", d.email], ["Phone", d.phone],
        ["Event", label[d.eventType] || d.eventType], ["Date", d.date || "Flexible"], ["Start time", d.time || "To discuss"],
        ["Guests", d.guests], ["Hours", d.hours || "To discuss"], ["Package", pkgLabel[d.package] || "Help me choose"],
        ["Venue / city", d.venue], ["Setting", d.setting || "To discuss"], ["Flavours", d.flavours || "Recommend for me"],
        ["Details", d.message || "None"], ["Heard about us", d.source || ""],
      ].filter(([, v]) => v);
    };
    function buildSummary() {
      const dl = $("#summary-list"); if (!dl) return;
      dl.innerHTML = "";
      lines().forEach(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; dl.append(dt, dd); });
    }
    const text = () => {
      const d = data();
      return `Hello Crown Shisha Catering,\n\nI'd like a quote for shisha catering.\n\n${lines().map(([k, v]) => `${k}: ${v}`).join("\n")}\n\nThank you,\n${d.name || ""}`;
    };
    const subject = () => { const d = data(); return `Quote request: ${label[d.eventType] || "Event"}${d.date ? " on " + d.date : ""} (${d.guests || "?"} guests)`; };
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      if (form.website?.value) return; // honeypot
      if (!$("#agree").checked) { $("#agree").focus(); toast("Please confirm the event is for guests aged 19 or older."); return; }
      const href = `mailto:${SITE.emailBooking}?subject=${encodeURIComponent(subject())}&body=${encodeURIComponent(text())}`;
      window.location.href = href;
      $("#sent-note").hidden = false;
      toast("Your email app is opening with your request filled in. Press send to finish.");
    });
    $("#send-whatsapp")?.addEventListener("click", () => {
      if (!$("#agree").checked) { $("#agree").focus(); toast("Please confirm the event is for guests aged 19 or older."); return; }
      window.open(`https://wa.me/${SITE.phoneDigits}?text=${encodeURIComponent(text())}`, "_blank", "noopener");
    });
    $("#copy-request")?.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(`${subject()}\n\n${text()}`); toast("Request copied. Paste it into an email or message to us."); }
      catch { toast("Copy didn't work in this browser. Select the summary and copy it by hand."); }
    });
    show(0, false);
  }

  /* ---------- Background videos: play only on screen, respect motion and data preferences ---------- */
  const vids = $$("video[data-play]");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches || (navigator.connection && navigator.connection.saveData);
  let userPaused = store.get("crown-video-paused", false);
  const toggles = $$(".video-toggle");
  const setToggle = () => toggles.forEach((t) => { t.setAttribute("aria-pressed", String(userPaused)); t.setAttribute("aria-label", userPaused ? "Play background video" : "Pause background video"); });
  const tryPlay = (v) => { if (calm || userPaused) return; if (v.preload === "none") v.preload = "auto"; const p = v.play(); if (p && p.catch) p.catch(() => {}); };
  if (calm) toggles.forEach((t) => { t.hidden = true; });
  setToggle();
  if ("IntersectionObserver" in window) {
    const vo = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) tryPlay(en.target); else en.target.pause(); }), { threshold: 0.2 });
    vids.forEach((v) => vo.observe(v));
  } else vids.forEach(tryPlay);
  toggles.forEach((t) => t.addEventListener("click", () => {
    userPaused = !userPaused; store.set("crown-video-paused", userPaused); setToggle();
    vids.forEach((v) => { if (userPaused) v.pause(); else { const r = v.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) tryPlay(v); } });
  }));
  document.addEventListener("visibilitychange", () => vids.forEach((v) => {
    if (document.hidden) { v.pause(); return; }
    const r = v.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) tryPlay(v);
  }));

  /* Copy buttons (phone, email) */
  $$("[data-copy]").forEach((b) => b.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); toast(`Copied ${b.dataset.copy}`); } catch { /* ignore */ }
  }));

  /* Footer year */
  $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
