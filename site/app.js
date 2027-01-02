(() => {
  // --- Feature Deck Controller ---
  const FEATURE_ORDER = ["dramatic", "cammy", "music", "gallery", "linn"];
  const FEATURE_META = {
    dramatic: {
      counter: "Feature 01 / 05 — Dramatic Battle",
      badge: "4 MiB RAM · In Testing",
      badgeClass: "tag tag-v05",
    },
    cammy: {
      counter: "Feature 02 / 05 — Playable & Classic Cammy",
      badge: "Unlocked · 12 Costumes",
      badgeClass: "tag tag-v04",
    },
    music: {
      counter: "Feature 03 / 05 — Arcade BGM & AV Restore",
      badge: "CPS-2 Audio · 4 MiB",
      badgeClass: "tag tag-v04",
    },
    gallery: {
      counter: "Feature 04 / 05 — Art Gallery & Ultimate UI",
      badge: "100 Artworks · New UI",
      badgeClass: "tag tag-ult",
    },
    linn: {
      counter: "Feature 05 / 05 — Linn Kurosawa",
      badge: "4 MiB · Next Version",
      badgeClass: "tag tag-opt",
    },
  };
  const HASH_ALIASES = {
    dramatic: { feature: "dramatic", scrollTo: "feature-stage" },
    "go-solo": { feature: "dramatic", scrollTo: "go-solo" },
    cammy: { feature: "cammy", scrollTo: "feature-stage" },
    ending: { feature: "cammy", scrollTo: "ending" },
    music: { feature: "music", scrollTo: "feature-stage" },
    restoration: { feature: "music", scrollTo: "restoration" },
    gallery: { feature: "gallery", scrollTo: "feature-stage" },
    linn: { feature: "linn", scrollTo: "feature-stage" },
    "linn-ending": { feature: "linn", scrollTo: "linn-ending" },
  };

  const tabButtons = Array.from(document.querySelectorAll("[data-feature-tab]"));
  const panels = Array.from(document.querySelectorAll("[data-feature-panel]"));
  const navFeatureLinks = Array.from(document.querySelectorAll("[data-nav-feature]"));
  const stageEl = document.getElementById("feature-stage");
  const stageCounter = document.getElementById("stage-counter");
  const stageBadge = document.getElementById("stage-badge");
  const stagePrev = document.getElementById("stage-prev");
  const stageNext = document.getElementById("stage-next");

  let activeFeature = "dramatic";

  const ENDING_PANELS = {
    alpha: [
      {
        src: "media/shots/ending-alpha-1.png",
        title: "Panel 1 — The Psycho Limiter",
        caption: "Regular colours. Original 192×112 illustration with the PS2 Alpha Anthology script.",
      },
      {
        src: "media/shots/ending-alpha-2.png",
        title: "Panel 2 — M. Bison",
        caption: "Shared across both looks and all 12 costume palettes.",
      },
      {
        src: "media/shots/ending-alpha-3.png",
        title: "Panel 3 — Memory Implant",
        caption: "Regular colours. Inside the Shadaloo chamber.",
      },
      {
        src: "media/shots/ending-alpha-4.png",
        title: "Panel 4 — Project M",
        caption: "Regular colours. Reuses the 112-row window to drop the trailing black strip.",
      },
    ],
    classic: [
      {
        src: "media/shots/ending-classic-1.png",
        title: "Panel 1 — The Psycho Limiter",
        caption: "Classic green suit and red beret under the scene lighting.",
      },
      {
        src: "media/shots/ending-classic-2.png",
        title: "Panel 2 — M. Bison",
        caption: "Shared across both looks and all 12 costume palettes.",
      },
      {
        src: "media/shots/ending-classic-3.png",
        title: "Panel 3 — Memory Implant",
        caption: "Classic colours applied straight to the ending colour shadow.",
      },
      {
        src: "media/shots/ending-classic-4.png",
        title: "Panel 4 — Project M",
        caption: "Classic green suit and red beret with Bison in the booth.",
      },
    ],
  };

  // Fallback mirrors site/media/models/palettes.json for direct file:// viewing.
  const FALLBACK_PALETTES = {
    regular: [
      { button: "X", label: "Light Blue", source: "Stock Saturn Punch / Alpha 3 #3 / XvSF Punch", image: "media/models/regular-x.png", swatches: ["#60c0f0", "#60a0c0", "#408090", "#004040", "#f05000"] },
      { button: "A", label: "Lime Green", source: "Stock Saturn Kick / Alpha 3 #2 / XvSF Kick", image: "media/models/regular-a.png", swatches: ["#90f070", "#70c030", "#50a030", "#105010", "#f03000"] },
      { button: "Y", label: "Dark Green", source: "Street Fighter Alpha 3 (CPS-2 sz3.09c)", image: "media/models/regular-y.png", swatches: ["#50b870", "#308840", "#205030", "#002000", "#f83000"] },
      { button: "B", label: "Deep Blue", source: "Street Fighter Alpha 3 (CPS-2 sz3.09c)", image: "media/models/regular-b.png", swatches: ["#0098f8", "#0060d8", "#0040a8", "#002050", "#f85000"] },
      { button: "Z", label: "Pink-Red", source: "Street Fighter Alpha 3 (CPS-2 sz3.09c)", image: "media/models/regular-z.png", swatches: ["#f870a8", "#d84070", "#c82050", "#700020", "#f840d8"] },
      { button: "C", label: "Purple", source: "Street Fighter Alpha 3 (CPS-2 sz3.09c)", image: "media/models/regular-c.png", swatches: ["#b870f8", "#9850d8", "#7040b8", "#302060", "#f800b8"] },
    ],
    classic: [
      { button: "X", label: "Green · Red Beret", source: "Super Street Fighter II (CPS-2 ssfe.04 #1)", image: "media/models/classic-x.png", swatches: ["#a8c888", "#608840", "#f80000", "#a80000"] },
      { button: "A", label: "White · Pink Beret", source: "Super Street Fighter II (CPS-2 ssfe.04 #2)", image: "media/models/classic-a.png", swatches: ["#f8f8f8", "#70a8b8", "#e870a8", "#a04870"] },
      { button: "Y", label: "Pink · Rose Beret", source: "Super Street Fighter II (CPS-2 ssfe.04 #3)", image: "media/models/classic-y.png", swatches: ["#f8a8c8", "#d86098", "#f85060", "#a83840"] },
      { button: "B", label: "Silver · Orange Beret", source: "Super Street Fighter II (CPS-2 ssfe.04 #4)", image: "media/models/classic-b.png", swatches: ["#a8d8d8", "#888888", "#e88800", "#a06000"] },
      { button: "Z", label: "Blue · Red Beret", source: "Super Street Fighter II (CPS-2 ssfe.04 #5)", image: "media/models/classic-z.png", swatches: ["#70c8e8", "#3088b8", "#f80000", "#a80000"] },
      { button: "C", label: "Grey · Red Beret", source: "Super Street Fighter II (CPS-2 ssfe.04 #6)", image: "media/models/classic-c.png", swatches: ["#b8b8b8", "#707070", "#f80000", "#a80000"] },
    ],
  };

  // Real Sega Saturn 6-button layout: top row X Y Z, bottom row A B C.
  const PAD_ORDER = ["X", "Y", "Z", "A", "B", "C"];
  const BOTTOM_ROW = new Set(["A", "B", "C"]);

  let palettes = FALLBACK_PALETTES;
  let currentGroup = "classic";
  let currentButton = "X";

  const spriteImg = document.getElementById("wardrobe-sprite");
  const titleEl = document.getElementById("palette-title");
  const srcEl = document.getElementById("palette-src");
  const swatchesEl = document.getElementById("palette-swatches");
  const btnGrid = document.getElementById("button-grid");
  const groupButtons = document.querySelectorAll("[data-wardrobe-group]");

  function getItem(group, button) {
    const list = palettes[group] || [];
    return list.find((it) => it.button === button) || list[0];
  }

  function renderButtons() {
    btnGrid.innerHTML = "";
    PAD_ORDER.forEach((btnName) => {
      const item = getItem(currentGroup, btnName);
      if (!item) return;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = BOTTOM_ROW.has(btnName)
        ? "saturn-face-btn btn-row-bottom"
        : "saturn-face-btn";
      btn.setAttribute("aria-pressed", String(btnName === currentButton));
      btn.setAttribute(
        "aria-label",
        `${currentGroup} Cammy button ${item.button}: ${item.label}`
      );
      const primary = item.swatches[0] || "#888";
      const accent = item.swatches[2] || item.swatches[1] || primary;
      btn.innerHTML = `<span>${item.button}</span><span class="btn-swatch" style="background: linear-gradient(90deg, ${primary} 55%, ${accent} 55%);"></span>`;
      btn.addEventListener("click", () => {
        currentButton = btnName;
        renderWardrobe();
      });
      btnGrid.appendChild(btn);
    });
  }

  function renderWardrobe() {
    const item = getItem(currentGroup, currentButton);
    if (!item) return;

    groupButtons.forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.wardrobeGroup === currentGroup));
    });

    spriteImg.src = item.image;
    spriteImg.alt = `${currentGroup === "classic" ? "Classic" : "Regular"} Cammy — Button ${item.button} (${item.label})`;
    titleEl.textContent = `${currentGroup === "classic" ? "Classic" : "Regular"} · ${item.button} — ${item.label}`;
    srcEl.textContent = item.source;

    swatchesEl.innerHTML = "";
    item.swatches.forEach((hex) => {
      const s = document.createElement("span");
      s.className = "swatch";
      s.innerHTML = `<i style="background:${hex}"></i>${hex.toUpperCase()}`;
      swatchesEl.appendChild(s);
    });

    renderButtons();
  }

  groupButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      currentGroup = btn.dataset.wardrobeGroup;
      renderWardrobe();
    });
  });

  fetch("media/models/palettes.json")
    .then((r) => (r.ok ? r.json() : null))
    .then((data) => {
      if (data && data.regular && data.classic) {
        palettes = data;
        renderWardrobe();
      }
    })
    .catch(() => {
      // file:// fallback already active
    });

  // --- Ending Gallery Toggle ---
  const endingGrid = document.getElementById("ending-grid");
  const endingButtons = document.querySelectorAll("[data-ending-group]");

  function renderEnding(group) {
    endingButtons.forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.endingGroup === group));
    });
    const panelsData = ENDING_PANELS[group];
    endingGrid.innerHTML = "";
    panelsData.forEach((p) => {
      const card = document.createElement("figure");
      card.className = "shot";
      card.innerHTML = `
        <button type="button" class="shot-btn" data-lightbox-src="${p.src}" data-lightbox-caption="${p.title} — ${p.caption}">
          <img class="pixelated" src="${p.src}" alt="${p.title}" loading="lazy" width="352" height="240" />
        </button>
        <figcaption>
          <strong>${p.title}</strong>
          <span>${p.caption}</span>
        </figcaption>
      `;
      endingGrid.appendChild(card);
    });
    refreshLightboxTriggers();
  }

  endingButtons.forEach((btn) => {
    btn.addEventListener("click", () => renderEnding(btn.dataset.endingGroup));
  });

  // --- Lightbox (visible images only) ---
  const lightbox = document.getElementById("lightbox");
  const lbImg = document.getElementById("lightbox-img");
  const lbCap = document.getElementById("lightbox-caption");
  const lbClose = document.getElementById("lightbox-close");
  const lbPrev = document.getElementById("lightbox-prev");
  const lbNext = document.getElementById("lightbox-next");
  let gallery = [];
  let galleryIndex = 0;

  function openLightbox(idx) {
    if (!gallery.length) return;
    galleryIndex = (idx + gallery.length) % gallery.length;
    const item = gallery[galleryIndex];
    lbImg.src = item.src;
    lbImg.alt = item.caption;
    lbCap.textContent = item.caption;
    lightbox.hidden = false;
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    lightbox.hidden = true;
    document.body.style.overflow = "";
  }

  function refreshLightboxTriggers() {
    const allTriggers = Array.from(document.querySelectorAll("[data-lightbox-src]"));
    const visibleTriggers = allTriggers.filter((el) => !el.closest(".stage-panel[hidden]"));
    gallery = visibleTriggers.map((el) => ({
      src: el.dataset.lightboxSrc,
      caption: el.dataset.lightboxCaption || "",
    }));
    allTriggers.forEach((el) => {
      el.onclick = null;
    });
    visibleTriggers.forEach((el, idx) => {
      el.onclick = () => openLightbox(idx);
    });
  }

  lbClose.addEventListener("click", closeLightbox);
  lbPrev.addEventListener("click", () => openLightbox(galleryIndex - 1));
  lbNext.addEventListener("click", () => openLightbox(galleryIndex + 1));
  lightbox.addEventListener("click", (e) => {
    if (e.target === lightbox) closeLightbox();
  });
  document.addEventListener("keydown", (e) => {
    if (lightbox.hidden) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") openLightbox(galleryIndex - 1);
    if (e.key === "ArrowRight") openLightbox(galleryIndex + 1);
  });

  // --- Feature Panel Activation ---
  function syncMediaPlayback() {
    panels.forEach((panel) => {
      const videos = Array.from(panel.querySelectorAll("video"));
      videos.forEach((v) => {
        if (panel.hidden) {
          v.pause();
        } else {
          const playPromise = v.play();
          if (playPromise && typeof playPromise.catch === "function") {
            playPromise.catch(() => {
              // Ignore autoplay rejections in headless or strict-media browsers
            });
          }
        }
      });
    });
  }

  function activateFeature(featureId, opts = {}) {
    if (!FEATURE_ORDER.includes(featureId)) return;
    const { updateHash = false, scrollTarget = null, focusTab = false, animate = true } = opts;

    activeFeature = featureId;

    tabButtons.forEach((btn) => {
      const isSelected = btn.dataset.featureTab === featureId;
      btn.setAttribute("aria-selected", String(isSelected));
      btn.setAttribute("tabindex", isSelected ? "0" : "-1");
      const cta = btn.querySelector("[data-card-cta]");
      if (cta) {
        cta.textContent = isSelected ? "★ Viewing Below" : "▶ Click to Inspect";
      }
      if (isSelected && focusTab) {
        btn.focus();
      }
    });

    navFeatureLinks.forEach((link) => {
      link.classList.toggle("is-active", link.dataset.navFeature === featureId);
    });

    panels.forEach((panel) => {
      const isActive = panel.dataset.featurePanel === featureId;
      panel.hidden = !isActive;
      panel.classList.remove("is-entering");
      if (isActive && animate) {
        void panel.offsetWidth;
        panel.classList.add("is-entering");
      }
    });

    const meta = FEATURE_META[featureId];
    if (stageCounter && meta) stageCounter.textContent = meta.counter;
    if (stageBadge && meta) {
      stageBadge.textContent = meta.badge;
      stageBadge.className = meta.badgeClass;
    }

    syncMediaPlayback();
    refreshLightboxTriggers();

    if (updateHash && window.history && typeof window.history.replaceState === "function") {
      const targetHash = scrollTarget && scrollTarget !== "feature-stage" ? scrollTarget : featureId;
      window.history.replaceState(null, "", `#${targetHash}`);
    }

    if (scrollTarget) {
      const targetEl = document.getElementById(scrollTarget);
      if (targetEl) {
        targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }
  }

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.featureTab;
      const shouldScroll =
        window.innerWidth <= 960 ||
        (stageEl && stageEl.getBoundingClientRect().top > window.innerHeight * 0.72);
      activateFeature(id, {
        updateHash: true,
        scrollTarget: shouldScroll ? "feature-stage" : null,
      });
    });

    btn.addEventListener("keydown", (e) => {
      const idx = FEATURE_ORDER.indexOf(btn.dataset.featureTab);
      if (idx === -1) return;
      let nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % FEATURE_ORDER.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + FEATURE_ORDER.length) % FEATURE_ORDER.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = FEATURE_ORDER.length - 1;
      if (nextIdx !== -1) {
        e.preventDefault();
        activateFeature(FEATURE_ORDER[nextIdx], { updateHash: true, focusTab: true });
      }
    });
  });

  if (stagePrev) {
    stagePrev.addEventListener("click", () => {
      const idx = FEATURE_ORDER.indexOf(activeFeature);
      const prevId = FEATURE_ORDER[(idx - 1 + FEATURE_ORDER.length) % FEATURE_ORDER.length];
      activateFeature(prevId, { updateHash: true, scrollTarget: "feature-stage" });
    });
  }

  if (stageNext) {
    stageNext.addEventListener("click", () => {
      const idx = FEATURE_ORDER.indexOf(activeFeature);
      const nextId = FEATURE_ORDER[(idx + 1) % FEATURE_ORDER.length];
      activateFeature(nextId, { updateHash: true, scrollTarget: "feature-stage" });
    });
  }

  navFeatureLinks.forEach((link) => {
    link.addEventListener("click", (e) => {
      const featureId = link.dataset.navFeature;
      if (!featureId || !FEATURE_ORDER.includes(featureId)) return;
      e.preventDefault();
      activateFeature(featureId, { updateHash: true, scrollTarget: "feature-stage" });
    });
  });

  function applyHash(scrollOnMatch) {
    const raw = window.location.hash.replace(/^#/, "").toLowerCase();
    const alias = HASH_ALIASES[raw];
    if (alias) {
      activateFeature(alias.feature, {
        updateHash: false,
        scrollTarget: scrollOnMatch ? alias.scrollTo : null,
        animate: scrollOnMatch,
      });
      return true;
    }
    return false;
  }

  window.addEventListener("hashchange", () => applyHash(true));

  // Initial render
  renderWardrobe();
  renderEnding("alpha");
  if (!applyHash(true)) {
    activateFeature("dramatic", { updateHash: false, animate: false });
  }
})();
