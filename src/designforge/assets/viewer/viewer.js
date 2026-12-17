/* DesignForge viewer (DF-DEC-007): one component that shows a document's pages in the browser.
 *
 * Markup: <div class="site-viewer" data-viewer-src="viewer.json"></div>, or the manifest inline in a
 * <script type="application/json"> child. The manifest follows schemas/viewer.schema.json. Every
 * value from the manifest is set as text or as an attribute, never parsed as markup.
 * Icons: Bootstrap Icons 1.13.1 (MIT), see NOTICE.md.
 */
(() => {
  "use strict";
  const ICONS = {
    "prev": "<path fill-rule=\"evenodd\" d=\"M11.354 1.646a.5.5 0 0 1 0 .708L5.707 8l5.647 5.646a.5.5 0 0 1-.708.708l-6-6a.5.5 0 0 1 0-.708l6-6a.5.5 0 0 1 .708 0\"/>",
    "next": "<path fill-rule=\"evenodd\" d=\"M4.646 1.646a.5.5 0 0 1 .708 0l6 6a.5.5 0 0 1 0 .708l-6 6a.5.5 0 0 1-.708-.708L10.293 8 4.646 2.354a.5.5 0 0 1 0-.708\"/>",
    "notes": "<path d=\"M14.5 3a.5.5 0 0 1 .5.5v9a.5.5 0 0 1-.5.5h-13a.5.5 0 0 1-.5-.5v-9a.5.5 0 0 1 .5-.5zm-13-1A1.5 1.5 0 0 0 0 3.5v9A1.5 1.5 0 0 0 1.5 14h13a1.5 1.5 0 0 0 1.5-1.5v-9A1.5 1.5 0 0 0 14.5 2z\"/><path d=\"M3 5.5a.5.5 0 0 1 .5-.5h9a.5.5 0 0 1 0 1h-9a.5.5 0 0 1-.5-.5M3 8a.5.5 0 0 1 .5-.5h9a.5.5 0 0 1 0 1h-9A.5.5 0 0 1 3 8m0 2.5a.5.5 0 0 1 .5-.5h6a.5.5 0 0 1 0 1h-6a.5.5 0 0 1-.5-.5\"/>",
    "full": "<path fill-rule=\"evenodd\" d=\"M5.828 10.172a.5.5 0 0 0-.707 0l-4.096 4.096V11.5a.5.5 0 0 0-1 0v3.975a.5.5 0 0 0 .5.5H4.5a.5.5 0 0 0 0-1H1.732l4.096-4.096a.5.5 0 0 0 0-.707m4.344 0a.5.5 0 0 1 .707 0l4.096 4.096V11.5a.5.5 0 1 1 1 0v3.975a.5.5 0 0 1-.5.5H11.5a.5.5 0 0 1 0-1h2.768l-4.096-4.096a.5.5 0 0 1 0-.707m0-4.344a.5.5 0 0 0 .707 0l4.096-4.096V4.5a.5.5 0 1 0 1 0V.525a.5.5 0 0 0-.5-.5H11.5a.5.5 0 0 0 0 1h2.768l-4.096 4.096a.5.5 0 0 0 0 .707m-4.344 0a.5.5 0 0 1-.707 0L1.025 1.732V4.5a.5.5 0 0 1-1 0V.525a.5.5 0 0 1 .5-.5H4.5a.5.5 0 0 1 0 1H1.732l4.096 4.096a.5.5 0 0 1 0 .707\"/>",
    "exit": "<path d=\"M5.5 0a.5.5 0 0 1 .5.5v4A1.5 1.5 0 0 1 4.5 6h-4a.5.5 0 0 1 0-1h4a.5.5 0 0 0 .5-.5v-4a.5.5 0 0 1 .5-.5m5 0a.5.5 0 0 1 .5.5v4a.5.5 0 0 0 .5.5h4a.5.5 0 0 1 0 1h-4A1.5 1.5 0 0 1 10 4.5v-4a.5.5 0 0 1 .5-.5M0 10.5a.5.5 0 0 1 .5-.5h4A1.5 1.5 0 0 1 6 11.5v4a.5.5 0 0 1-1 0v-4a.5.5 0 0 0-.5-.5h-4a.5.5 0 0 1-.5-.5m10 1a1.5 1.5 0 0 1 1.5-1.5h4a.5.5 0 0 1 0 1h-4a.5.5 0 0 0-.5.5v4a.5.5 0 0 1-1 0z\"/>",
    "pptx": "<path fill-rule=\"evenodd\" d=\"M14 4.5V11h-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM1.5 11.85h1.6q.434 0 .732.179.302.175.46.477t.158.677-.16.677q-.159.299-.464.474a1.45 1.45 0 0 1-.732.173H2.29v1.342H1.5zm2.06 1.714a.8.8 0 0 0 .085-.381q0-.34-.185-.521-.185-.182-.513-.182h-.659v1.406h.66a.8.8 0 0 0 .374-.082.57.57 0 0 0 .238-.24m1.302-1.714h1.6q.434 0 .732.179.302.175.46.477t.158.677-.16.677q-.158.299-.464.474a1.45 1.45 0 0 1-.732.173h-.803v1.342h-.79zm2.06 1.714a.8.8 0 0 0 .085-.381q0-.34-.185-.521-.184-.182-.513-.182H5.65v1.406h.66a.8.8 0 0 0 .374-.082.57.57 0 0 0 .238-.24m2.852 2.285v-3.337h1.137v-.662H7.846v.662H8.98v3.337zm3.796-3.999h.893l-1.274 2.007 1.254 1.992h-.908l-.85-1.415h-.035l-.853 1.415h-.861l1.24-2.016-1.228-1.983h.931l.832 1.439h.035z\"/>",
    "pdf": "<path fill-rule=\"evenodd\" d=\"M14 4.5V14a2 2 0 0 1-2 2h-1v-1h1a1 1 0 0 0 1-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM1.6 11.85H0v3.999h.791v-1.342h.803q.43 0 .732-.173.305-.175.463-.474a1.4 1.4 0 0 0 .161-.677q0-.375-.158-.677a1.2 1.2 0 0 0-.46-.477q-.3-.18-.732-.179m.545 1.333a.8.8 0 0 1-.085.38.57.57 0 0 1-.238.241.8.8 0 0 1-.375.082H.788V12.48h.66q.327 0 .512.181.185.183.185.522m1.217-1.333v3.999h1.46q.602 0 .998-.237a1.45 1.45 0 0 0 .595-.689q.196-.45.196-1.084 0-.63-.196-1.075a1.43 1.43 0 0 0-.589-.68q-.396-.234-1.005-.234zm.791.645h.563q.371 0 .609.152a.9.9 0 0 1 .354.454q.118.302.118.753a2.3 2.3 0 0 1-.068.592 1.1 1.1 0 0 1-.196.422.8.8 0 0 1-.334.252 1.3 1.3 0 0 1-.483.082h-.563zm3.743 1.763v1.591h-.79V11.85h2.548v.653H7.896v1.117h1.606v.638z\"/>",
    "download": "<path d=\"M.5 9.9a.5.5 0 0 1 .5.5v2.5a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-2.5a.5.5 0 0 1 1 0v2.5a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2v-2.5a.5.5 0 0 1 .5-.5\"/><path d=\"M7.646 11.854a.5.5 0 0 0 .708 0l3-3a.5.5 0 0 0-.708-.708L8.5 10.293V1.5a.5.5 0 0 0-1 0v8.793L5.354 8.146a.5.5 0 1 0-.708.708z\"/>"
  };
  const LABELS = {
    en: { prev: "Previous", next: "Next", notes: "Speaker notes", full: "Full screen", exit: "Exit full screen", slide: "Slide", of: "of", thumbs: "Slides", noNotes: "No notes for this slide.", download: "Download", failed: "The viewer could not load this document." },
    es: { prev: "Anterior", next: "Siguiente", notes: "Notas del orador", full: "Pantalla completa", exit: "Salir de pantalla completa", slide: "Diapositiva", of: "de", thumbs: "Diapositivas", noNotes: "Esta diapositiva no tiene notas.", download: "Descargar", failed: "El visor no pudo cargar este documento." },
  };
  const MODES = new Set(["slides"]);
  const reduced = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function icon(name, size) {
    const s = size || 20;
    return '<svg aria-hidden="true" focusable="false" width="' + s + '" height="' + s + '" viewBox="0 0 16 16" fill="currentColor">' + (ICONS[name] || "") + "</svg>";
  }

  function node(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function button(className, name, label, keyHint) {
    const b = node("button", "site-viewer-btn " + className);
    b.type = "button";
    b.setAttribute("aria-label", label);
    b.title = keyHint ? label + " (" + keyHint + ")" : label;
    b.innerHTML = icon(name);
    return b;
  }

  // Only relative paths and http(s) URLs are followed; anything else is dropped.
  function safeUrl(value, base) {
    if (typeof value !== "string" || !value) return "";
    try {
      const url = new URL(value, base);
      return url.protocol === "http:" || url.protocol === "https:" || url.protocol === "file:" ? url.href : "";
    } catch (error) {
      return "";
    }
  }

  function load(root) {
    const inline = root.querySelector('script[type="application/json"]');
    if (inline) return Promise.resolve({ data: JSON.parse(inline.textContent), base: document.baseURI });
    const src = root.getAttribute("data-viewer-src");
    if (!src) return Promise.reject(new Error("no manifest"));
    const base = new URL(src, document.baseURI).href;
    return fetch(base).then((response) => {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json().then((data) => ({ data: data, base: base }));
    });
  }

  function mount(root, data, base, single) {
    const items = Array.isArray(data.items) ? data.items : [];
    if (!MODES.has(data.mode) || !items.length) throw new Error("unsupported manifest");
    const lang = String(data.language || document.documentElement.lang || "en").slice(0, 2);
    const t = LABELS[lang] || LABELS.en;
    const aspect = String(data.aspect || "16:9").split(":").map(Number);
    if (aspect.length === 2 && aspect[0] > 0 && aspect[1] > 0) root.style.setProperty("--viewer-aspect", aspect[0] + " / " + aspect[1]);
    const hashName = root.getAttribute("data-viewer-hash") || (single ? "slide" : "");

    root.textContent = "";
    root.classList.add("site-viewer-ready");
    root.setAttribute("tabindex", "0");
    root.setAttribute("role", "region");
    root.setAttribute("aria-roledescription", "carousel");
    root.setAttribute("aria-label", String(data.title || t.thumbs));

    const main = node("div", "site-viewer-main");
    const stage = node("figure", "site-viewer-stage");
    const img = node("img", "site-viewer-image");
    img.decoding = "async";
    stage.appendChild(img);
    const notes = node("aside", "site-viewer-notes");
    notes.hidden = true;
    const notesTitle = node("strong", "site-viewer-notes-title", t.notes);
    const notesText = node("p", "site-viewer-notes-text");
    notes.append(notesTitle, notesText);
    main.append(stage, notes);

    const bar = node("div", "site-viewer-bar");
    const nav = node("div", "site-viewer-group");
    const prev = button("site-viewer-prev", "prev", t.prev, "\u2190");
    const counter = node("span", "site-viewer-counter");
    counter.setAttribute("aria-live", "polite");
    const next = button("site-viewer-next", "next", t.next, "\u2192");
    nav.append(prev, counter, next);

    const thumbs = node("div", "site-viewer-thumbs");
    thumbs.setAttribute("role", "group");
    thumbs.setAttribute("aria-label", t.thumbs);
    const thumbButtons = items.map((item, index) => {
      const b = node("button", "site-viewer-thumb");
      b.type = "button";
      b.setAttribute("aria-label", t.slide + " " + (index + 1) + (item.title ? ": " + item.title : ""));
      const small = node("img");
      small.loading = "lazy";
      small.alt = "";
      small.src = safeUrl(item.thumb || item.image, base);
      b.appendChild(small);
      b.addEventListener("click", () => show(index, true));
      thumbs.appendChild(b);
      return b;
    });

    const tools = node("div", "site-viewer-group");
    const notesBtn = button("site-viewer-notes-toggle", "notes", t.notes, "N");
    notesBtn.setAttribute("aria-pressed", "false");
    const fullBtn = button("site-viewer-full", "full", t.full, "F");
    tools.append(notesBtn, fullBtn);
    const downloads = Array.isArray(data.downloads) ? data.downloads : [];
    if (downloads.length) tools.appendChild(node("span", "site-viewer-rule"));
    downloads.forEach((d) => {
      const href = safeUrl(d.href, base);
      if (!href) return;
      const a = node("a", "site-viewer-btn site-viewer-download");
      a.href = href;
      a.setAttribute("download", "");
      const label = t.download + " " + String(d.label || d.format || "");
      a.setAttribute("aria-label", label.trim());
      a.title = label.trim();
      a.innerHTML = icon(ICONS[d.format] ? d.format : "download");
      tools.appendChild(a);
    });
    bar.append(nav, thumbs, tools);
    root.append(main, bar);

    let current = -1;
    function show(index, focusThumb) {
      const i = Math.max(0, Math.min(items.length - 1, index));
      if (i === current) return;
      current = i;
      const item = items[i];
      img.src = safeUrl(item.image, base);
      img.alt = String(item.text || item.title || t.slide + " " + (i + 1));
      if (item.width && item.height) {
        img.width = item.width;
        img.height = item.height;
      }
      counter.textContent = (i + 1) + " / " + items.length;
      notesText.textContent = item.notes ? String(item.notes) : t.noNotes;
      prev.disabled = i === 0;
      next.disabled = i === items.length - 1;
      thumbButtons.forEach((b, k) => b.setAttribute("aria-current", k === i ? "true" : "false"));
      const active = thumbButtons[i];
      if (active) active.scrollIntoView({ block: "nearest", inline: "nearest", behavior: reduced() ? "auto" : "smooth" });
      if (focusThumb && active) active.focus({ preventScroll: true });
      if (!reduced()) {
        stage.classList.remove("site-viewer-enter");
        void stage.offsetWidth;
        stage.classList.add("site-viewer-enter");
      }
      const following = items[i + 1];
      if (following) new Image().src = safeUrl(following.image, base);
      if (hashName && history.replaceState) history.replaceState(null, "", "#" + hashName + "-" + (i + 1));
    }

    function toggleNotes() {
      notes.hidden = !notes.hidden;
      notesBtn.setAttribute("aria-pressed", notes.hidden ? "false" : "true");
      root.classList.toggle("site-viewer-with-notes", !notes.hidden);
    }

    function toggleFull() {
      if (document.fullscreenElement === root) {
        if (document.exitFullscreen) document.exitFullscreen().catch(() => {});
      } else if (root.requestFullscreen) {
        root.requestFullscreen().catch(() => {});
      }
    }
    document.addEventListener("fullscreenchange", () => {
      const on = document.fullscreenElement === root;
      root.classList.toggle("site-viewer-fullscreen", on);
      fullBtn.innerHTML = icon(on ? "exit" : "full");
      fullBtn.setAttribute("aria-label", on ? t.exit : t.full);
      fullBtn.title = (on ? t.exit : t.full) + " (F)";
    });

    prev.addEventListener("click", () => show(current - 1));
    next.addEventListener("click", () => show(current + 1));
    notesBtn.addEventListener("click", toggleNotes);
    fullBtn.addEventListener("click", toggleFull);

    function onKey(event) {
      if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey) return;
      const target = event.target;
      if (target && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName))) return;
      const key = event.key;
      if (key === "ArrowRight" || key === "PageDown" || (key === " " && target === root)) show(current + 1);
      else if (key === "ArrowLeft" || key === "PageUp") show(current - 1);
      else if (key === "Home") show(0);
      else if (key === "End") show(items.length - 1);
      else if (key === "n" || key === "N") toggleNotes();
      else if (key === "Escape" && !notes.hidden) toggleNotes();
      else if (key === "f" || key === "F") toggleFull();
      else return;
      event.preventDefault();
    }
    if (single) document.addEventListener("keydown", onKey);
    else root.addEventListener("keydown", onKey);

    let startX = null;
    stage.addEventListener("pointerdown", (event) => { startX = event.clientX; });
    stage.addEventListener("pointerup", (event) => {
      if (startX === null) return;
      const dx = event.clientX - startX;
      startX = null;
      if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
    });

    const match = hashName ? new RegExp("^#" + hashName + "-(\\d+)$").exec(location.hash) : null;
    show(match ? Number(match[1]) - 1 : 0);
  }

  function start() {
    const roots = Array.from(document.querySelectorAll(".site-viewer"));
    roots.forEach((root) => {
      load(root)
        .then((loaded) => mount(root, loaded.data, loaded.base, roots.length === 1))
        .catch(() => {
          const lang = String(document.documentElement.lang || "en").slice(0, 2);
          const message = node("p", "site-viewer-error", (LABELS[lang] || LABELS.en).failed);
          root.appendChild(message);
        });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
