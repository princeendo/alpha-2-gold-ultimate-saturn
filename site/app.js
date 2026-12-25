(() => {
  const ENDING_PANELS = {
    alpha: [
      {
        src: "media/shots/ending-alpha-1.png",
        title: "Panel 1 — The Psycho Limiter",
        caption: "Regular (Alpha) colours. Brand-new 192×112 Saturn-native illustration paired with the PS2 Alpha Anthology script.",
      },
      {
        src: "media/shots/ending-alpha-2.png",
        title: "Panel 2 — M. Bison Emerges",
        caption: "Shared Shadaloo lab panel: Bison rises with the gloating smile of matchless evil.",
      },
      {
        src: "media/shots/ending-alpha-3.png",
        title: "Panel 3 — Memory Implant",
        caption: "Regular (Alpha) colours. Wrapped in white light inside the Shadaloo chamber.",
      },
      {
        src: "media/shots/ending-alpha-4.png",
        title: "Panel 4 — Project M Ready",
        caption: "Regular (Alpha) colours. Reuses the 112-row window to eliminate the final 16 black rows.",
      },
    ],
    classic: [
      {
        src: "media/shots/ending-classic-1.png",
        title: "Panel 1 — The Psycho Limiter",
        caption: "Classic (SSFII) green suit & red beret colours under scene lighting.",
      },
      {
        src: "media/shots/ending-classic-2.png",
        title: "Panel 2 — M. Bison Emerges",
        caption: "Shared Shadaloo lab panel: identical across both looks and all 12 costume colours.",
      },
      {
        src: "media/shots/ending-classic-3.png",
        title: "Panel 3 — Memory Implant",
        caption: "Classic (SSFII) colours dynamically applied straight through the ending colour shadow.",
      },
      {
        src: "media/shots/ending-classic-4.png",
        title: "Panel 4 — Project M Ready",
        caption: "Classic (SSFII) green suit & red beret with Bison observing from the control booth.",
      },
    ],
  };

  // Fallback mirrors site/media/models/palettes.json in case the page is opened via file://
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

  let palettes = FALLBACK_PALETTES;
  let currentGroup = "classic";
  let currentButtonIndex = 0;

  // --- Wardrobe ---
  const spriteImg = document.getElementById("wardrobe-sprite");
  const titleEl = document.getElementById("palette-title");
  const srcEl = document.getElementById("palette-src");
  const swatchesEl = document.getElementById("palette-swatches");
  const btnGrid = document.getElementById("button-grid");
  const groupButtons = document.querySelectorAll("[data-wardrobe-group]");

  function renderButtons() {
    const list = palettes[currentGroup] || [];
    btnGrid.innerHTML = "";
    list.forEach((item, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "pad-btn";
      btn.setAttribute("aria-pressed", String(idx === currentButtonIndex));
      btn.setAttribute("aria-label", `${currentGroup} Cammy button ${item.button}: ${item.label}`);
      const primary = item.swatches[0] || "#888";
      const accent = item.swatches[2] || item.swatches[1] || primary;
      btn.innerHTML = `<span>${item.button}</span><span class="pad-dot" style="background: linear-gradient(90deg, ${primary} 55%, ${accent} 55%);"></span>`;
      btn.addEventListener("click", () => {
        currentButtonIndex = idx;
        renderWardrobe();
      });
      btnGrid.appendChild(btn);
    });
  }

  function renderWardrobe() {
    const list = palettes[currentGroup] || [];
    const item = list[currentButtonIndex] || list[0];
    if (!item) return;

    groupButtons.forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.wardrobeGroup === currentGroup));
    });

    spriteImg.src = item.image;
    spriteImg.alt = `${currentGroup === "classic" ? "Classic" : "Regular"} Cammy sprite — Button ${item.button} (${item.label})`;
    titleEl.textContent = `${currentGroup === "classic" ? "Classic" : "Regular"} · ${item.button} — ${item.label}`;
    srcEl.textContent = `Source: ${item.source}`;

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
      // Offline / file:// fallback already active
    });

  renderWardrobe();

  // --- Ending Gallery Toggle ---
  const endingGrid = document.getElementById("ending-grid");
  const endingButtons = document.querySelectorAll("[data-ending-group]");
  let currentEnding = "alpha";

  function renderEnding(group) {
    currentEnding = group;
    endingButtons.forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.endingGroup === group));
    });
    const panels = ENDING_PANELS[group];
    endingGrid.innerHTML = "";
    panels.forEach((p) => {
      const card = document.createElement("figure");
      card.className = "shot-card";
      card.style.margin = "0";
      card.innerHTML = `
        <button type="button" class="shot-btn" data-lightbox-src="${p.src}" data-lightbox-caption="${p.title} — ${p.caption}">
          <img class="pixelated" src="${p.src}" alt="${p.title}" loading="lazy" width="352" height="240" />
        </button>
        <figcaption class="shot-meta">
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

  // --- Lightbox Modal ---
  const lightbox = document.getElementById("lightbox");
  const lbImg = document.getElementById("lightbox-img");
  const lbCap = document.getElementById("lightbox-caption");
  const lbClose = document.getElementById("lightbox-close");
  const lbPrev = document.getElementById("lightbox-prev");
  const lbNext = document.getElementById("lightbox-next");
  let gallery = [];
  let galleryIndex = 0;

  function openLightbox(idx) {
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
    const triggers = Array.from(document.querySelectorAll("[data-lightbox-src]"));
    gallery = triggers.map((el) => ({
      src: el.dataset.lightboxSrc,
      caption: el.dataset.lightboxCaption || "",
    }));
    triggers.forEach((el, idx) => {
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

  renderEnding("alpha");
  refreshLightboxTriggers();
})();
