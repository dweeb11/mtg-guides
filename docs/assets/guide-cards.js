/* Shared guide behavior for style variants: path, search, checklist, Scryfall previews, live tops. */
(function () {
  "use strict";

  const root = document.documentElement;
  const storageKey = root.dataset.storageKey || "mtg-guide";
  const cardmapUrl = root.dataset.cardmap;
  const summaryUrl = root.dataset.summary;

  function $(sel, el) {
    return (el || document).querySelector(sel);
  }
  function $$(sel, el) {
    return Array.from((el || document).querySelectorAll(sel));
  }

  function setPath(path) {
    root.classList.remove("path-both", "path-draft", "path-sealed");
    root.classList.add("path-" + path);
    $$(".tab[data-path], .path-btn[data-path]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.path === path);
    });
    try {
      localStorage.setItem(storageKey + "-path", path);
    } catch (_) {}
  }

  $$(".tab[data-path], .path-btn[data-path]").forEach((btn) => {
    btn.addEventListener("click", () => setPath(btn.dataset.path));
  });
  try {
    setPath(localStorage.getItem(storageKey + "-path") || "both");
  } catch (_) {
    setPath("both");
  }

  window.pane = function (group, id) {
    $$(`[data-pane-group="${group}"] .pane`).forEach((p) => {
      p.classList.toggle("active", p.id === `${group}-${id}`);
    });
    $$(`[data-pane-group="${group}"] .tab[data-pane]`).forEach((t) => {
      t.classList.toggle("active", t.dataset.pane === id);
    });
  };
  $$("[data-pane-group] .tab[data-pane]").forEach((btn) => {
    btn.addEventListener("click", () =>
      pane(btn.closest("[data-pane-group]").dataset.paneGroup, btn.dataset.pane)
    );
  });

  window.filtArch = function (tag) {
    $$(".arch-feature, .arch-slot, .arch-entry, .arch-panel, .arch[data-tags]").forEach((el) => {
      if (tag === "all") {
        el.hidden = false;
        return;
      }
      const tags = (el.dataset.tags || "").split(/\s+/);
      el.hidden = !tags.includes(tag);
    });
    $$(".controls .tab[data-arch], .controls button[data-arch], .arch-filters button[data-arch]").forEach((b) => {
      b.classList.toggle("active", b.dataset.arch === tag);
    });
  };

  function filterAll(q) {
    const query = (q || "").trim().toLowerCase();
    $$("[data-search]").forEach((el) => {
      if (!query) {
        el.hidden = false;
        return;
      }
      const hay = (el.dataset.search || el.textContent || "").toLowerCase();
      el.hidden = !hay.includes(query);
    });
  }
  window.filterAll = filterAll;
  const searchInput = $("#q");
  if (searchInput) {
    searchInput.addEventListener("input", () => filterAll(searchInput.value));
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && document.activeElement !== searchInput && !e.metaKey && !e.ctrlKey) {
        e.preventDefault();
        searchInput.focus();
      }
    });
  }

  const tocLinks = $$(".rail a[href^='#'], .toc a[href^='#']");
  const sections = tocLinks
    .map((a) => document.getElementById(a.getAttribute("href").slice(1)))
    .filter(Boolean);
  if (sections.length && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const id = entry.target.id;
          tocLinks.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + id));
        });
      },
      { rootMargin: "-28% 0px -55% 0px", threshold: 0 }
    );
    sections.forEach((s) => io.observe(s));
  }

  function loadProg() {
    try {
      return JSON.parse(localStorage.getItem(storageKey + "-prog") || "{}");
    } catch (_) {
      return {};
    }
  }
  function saveProg(map) {
    try {
      localStorage.setItem(storageKey + "-prog", JSON.stringify(map));
    } catch (_) {}
  }
  const prog = loadProg();
  $$(".check input[type=checkbox][data-key]").forEach((box) => {
    box.checked = !!prog[box.dataset.key];
    box.addEventListener("change", () => {
      prog[box.dataset.key] = box.checked;
      saveProg(prog);
    });
  });
  window.resetProg = function () {
    $$(".check input[type=checkbox][data-key]").forEach((box) => {
      box.checked = false;
    });
    saveProg({});
  };

  /* Scryfall normal-face hover / tap preview (never crop the face) */
  let cardmap = {};
  const prev = document.createElement("div");
  prev.id = "prev";
  prev.innerHTML = '<img alt=""/><span class="pl"></span>';
  document.body.appendChild(prev);
  const prevImg = prev.querySelector("img");
  const prevLabel = prev.querySelector(".pl");
  let tapOpen = false;

  function hidePrev() {
    prev.style.display = "none";
    prev.classList.remove("tap-mode");
    prevImg.removeAttribute("src");
    tapOpen = false;
  }

  function showAt(src, name, e, tap) {
    if (!src) return;
    prevImg.src = src;
    prevLabel.textContent = name;
    prev.style.display = "block";
    if (tap) {
      prev.classList.add("tap-mode");
      tapOpen = true;
      return;
    }
    prev.classList.remove("tap-mode");
    const x = (e.clientX || 0) + 16;
    const y = (e.clientY || 0) + 16;
    const w = prev.offsetWidth || 220;
    const h = prev.offsetHeight || 300;
    prev.style.left = Math.min(x, window.innerWidth - w - 8) + "px";
    prev.style.top = Math.min(y, window.innerHeight - h - 8) + "px";
  }

  function wireCard(a) {
    const name = a.dataset.cname || (a.querySelector("span") || a).textContent.trim();
    const meta = cardmap[name] || cardmap[name.replace(/^⧉\s*/, "")];
    if (meta) {
      if (meta.uri && (!a.getAttribute("href") || a.getAttribute("href") === "#")) a.href = meta.uri;
      if (meta.small) a.dataset.small = meta.small;
      if (meta.normal) a.dataset.normal = meta.normal;
      if (meta.art_crop) a.dataset.art = meta.art_crop;
    }
    if (!a.getAttribute("target")) a.target = "_blank";
    if (!a.getAttribute("rel")) a.rel = "noopener";

    const srcOf = () => a.dataset.normal || a.dataset.small;

    a.addEventListener("mouseenter", (e) => {
      if (window.matchMedia("(hover: hover)").matches) showAt(srcOf(), name, e, false);
    });
    a.addEventListener("mousemove", (e) => {
      if (!prev.classList.contains("tap-mode") && prev.style.display === "block") {
        const x = e.clientX + 16;
        const y = e.clientY + 16;
        const w = prev.offsetWidth || 220;
        const h = prev.offsetHeight || 300;
        prev.style.left = Math.min(x, window.innerWidth - w - 8) + "px";
        prev.style.top = Math.min(y, window.innerHeight - h - 8) + "px";
      }
    });
    a.addEventListener("mouseleave", () => {
      if (!tapOpen) hidePrev();
    });
    a.addEventListener("click", (e) => {
      if (window.matchMedia("(hover: hover)").matches) return;
      if (!srcOf()) return;
      e.preventDefault();
      if (tapOpen && prevImg.src.includes((a.dataset.normal || "").split("?")[0])) {
        hidePrev();
        window.open(a.href, "_blank", "noopener");
        return;
      }
      showAt(srcOf(), name, e, true);
    });
  }

  function enhanceCards() {
    $$("a.c, a.card-face, a.fan-card, a.sleeved").forEach(wireCard);
  }

  document.addEventListener("click", (e) => {
    if (
      tapOpen &&
      !prev.contains(e.target) &&
      !e.target.closest("a.c, a.card-face, a.fan-card, a.sleeved")
    ) {
      hidePrev();
    }
  });

  if (cardmapUrl) {
    fetch(cardmapUrl)
      .then((r) => (r.ok ? r.json() : {}))
      .then((data) => {
        cardmap = data || {};
        enhanceCards();
      })
      .catch(() => enhanceCards());
  } else {
    enhanceCards();
  }

  function pct(n) {
    return (n * 100).toFixed(1) + "%";
  }

  function renderColorTops(host, byColor) {
    const order = ["W", "U", "B", "R", "G", ""];
    const labels = { W: "White", U: "Blue", B: "Black", R: "Red", G: "Green", "": "Colorless" };
    const mode = host.dataset.gallery || "gallery";
    const tabs = document.createElement("div");
    tabs.className = "color-tabs controls";
    host.innerHTML = "";
    host.appendChild(tabs);
    let first = true;
    order.forEach((c) => {
      const rows = byColor[c];
      if (!rows || !rows.length) return;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "tab" + (first ? " active" : "");
      btn.dataset.color = c || "C";
      btn.textContent = labels[c];
      tabs.appendChild(btn);

      const pane = document.createElement("div");
      pane.className = "color-pane" + (first ? " active" : "");
      pane.dataset.color = c || "C";
      first = false;

      if (mode === "list") {
        const list = document.createElement("div");
        list.className = "card-list";
        rows.forEach((row) => {
          const el = document.createElement("div");
          el.className = "card-row";
          el.dataset.search = row.name;
          const tier = row.tier || "unrated";
          el.innerHTML =
            `<span class="tier">${tier === "unrated" ? "?" : tier}</span>` +
            `<div><a class="c" href="${row.scryfall_uri || "#"}" data-cname="${row.name}" data-small="${row.image_small || ""}" data-normal="${row.image_normal || ""}">${row.name}</a>` +
            `<div class="sub">${row.rarity}</div></div>` +
            `<div class="stat">${pct(row.win_rate != null ? row.win_rate : row.ever_drawn_win_rate)}</div>`;
          list.appendChild(el);
        });
        pane.appendChild(list);
      } else {
        const grid = document.createElement("div");
        grid.className = mode === "specimen" ? "specimen-grid" : "card-gallery page-grid";
        rows.slice(0, 12).forEach((row) => {
          const wrap = document.createElement("div");
          wrap.className = mode === "specimen" ? "specimen card-tile" : "card-tile";
          const a = document.createElement("a");
          a.className = "card-face";
          a.href = row.scryfall_uri || "#";
          a.target = "_blank";
          a.rel = "noopener";
          a.dataset.cname = row.name;
          a.dataset.small = row.image_small || "";
          a.dataset.normal = row.image_normal || "";
          a.dataset.search = row.name;
          const img = document.createElement("img");
          img.src = row.image_normal || row.image_small || "";
          img.alt = row.name;
          img.loading = "lazy";
          img.decoding = "async";
          img.width = 244;
          img.height = 340;
          a.appendChild(img);
          const span = document.createElement("span");
          span.className = "cap";
          span.textContent = row.name;
          const sub = document.createElement("div");
          sub.className = mode === "specimen" ? "tag" : "sub";
          const wr = row.win_rate != null ? row.win_rate : row.ever_drawn_win_rate;
          sub.textContent = `${row.tier || "?"} · ${pct(wr)}`;
          wrap.appendChild(a);
          wrap.appendChild(span);
          wrap.appendChild(sub);
          grid.appendChild(wrap);
        });
        pane.appendChild(grid);
      }
      host.appendChild(pane);
    });
    tabs.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        tabs.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b === btn));
        host.querySelectorAll(".color-pane").forEach((p) =>
          p.classList.toggle("active", p.dataset.color === btn.dataset.color)
        );
      });
    });
    enhanceCards();
  }

  const PAIR_COLORS = {
    WU: "#6ea8d8",
    UB: "#5b6ea8",
    BR: "#c45a48",
    RG: "#c4922e",
    WG: "#5a9a5a",
    WB: "#a898b8",
    UR: "#d07050",
    BG: "#4a7a58",
    WR: "#d4a060",
    RW: "#d4a060",
    UG: "#4a9aaa",
    GU: "#4a9aaa",
    GW: "#5a9a5a",
  };

  function pairShort(colors) {
    const raw = String(colors || "").toUpperCase().replace(/[^WUBRG]/g, "");
    if (raw === "RW") return "WR";
    if (raw === "GU") return "UG";
    if (raw === "GW") return "WG";
    return raw;
  }

  function renderPairs(host, pairs, baseline) {
    const usable = (pairs || []).filter((p) => p && p.games > 0 && p.win_rate != null);
    host.innerHTML = "";
    if (!usable.length) return;

    const games = usable.map((p) => Number(p.games) || 0);
    const rates = usable.map((p) => Number(p.win_rate) * 100);
    const minG = Math.min(...games);
    const maxG = Math.max(...games);
    const minR = Math.min(...rates);
    const maxR = Math.max(...rates);
    const padG = Math.max(800, (maxG - minG) * 0.08);
    const padR = Math.max(0.6, (maxR - minR) * 0.18);
    const x0 = Math.max(0, minG - padG);
    const x1 = maxG + padG;
    const y0 = minR - padR;
    const y1 = maxR + padR;
    const basePct = baseline != null ? Number(baseline) * 100 : null;

    const W = 640;
    const H = 360;
    const ml = 48;
    const mr = 18;
    const mt = 22;
    const mb = 42;
    const iw = W - ml - mr;
    const ih = H - mt - mb;

    function xScale(g) {
      return ml + ((g - x0) / (x1 - x0 || 1)) * iw;
    }
    function yScale(r) {
      return mt + ((y1 - r) / (y1 - y0 || 1)) * ih;
    }

    const points = usable.map((p) => {
      const short = pairShort(p.colors);
      const g = Number(p.games) || 0;
      const r = Number(p.win_rate) * 100;
      return {
        short,
        name: p.name || short,
        games: g,
        rate: r,
        x: xScale(g),
        y: yScale(r),
        color: PAIR_COLORS[short] || PAIR_COLORS[String(p.colors || "").toUpperCase()] || "var(--set-1)",
      };
    });

    // Nudge labels so they do not sit on top of each other.
    const labels = points.map((pt) => ({ ...pt, lx: pt.x + 10, ly: pt.y - 8 }));
    for (let pass = 0; pass < 4; pass++) {
      for (let i = 0; i < labels.length; i++) {
        for (let j = i + 1; j < labels.length; j++) {
          const a = labels[i];
          const b = labels[j];
          const dx = a.lx - b.lx;
          const dy = a.ly - b.ly;
          if (Math.abs(dx) < 28 && Math.abs(dy) < 14) {
            const push = dy >= 0 ? 7 : -7;
            a.ly -= push;
            b.ly += push;
          }
        }
        labels[i].lx = Math.min(W - 28, Math.max(ml + 8, labels[i].lx));
        labels[i].ly = Math.min(H - mb + 4, Math.max(mt + 8, labels[i].ly));
      }
    }

    const wrap = document.createElement("div");
    wrap.className = "pair-scatter";

    const svgNS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(svgNS, "svg");
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("role", "img");
    svg.setAttribute(
      "aria-label",
      `Color pair win rate versus games played. Baseline ${basePct != null ? basePct.toFixed(1) + "%" : "n/a"}.`
    );
    svg.classList.add("pair-scatter-svg");

    function el(name, attrs, text) {
      const node = document.createElementNS(svgNS, name);
      Object.entries(attrs || {}).forEach(([k, v]) => node.setAttribute(k, String(v)));
      if (text != null) node.textContent = text;
      return node;
    }

    // Axes
    svg.appendChild(
      el("line", {
        x1: ml,
        y1: mt + ih,
        x2: ml + iw,
        y2: mt + ih,
        class: "axis",
      })
    );
    svg.appendChild(
      el("line", {
        x1: ml,
        y1: mt,
        x2: ml,
        y2: mt + ih,
        class: "axis",
      })
    );

    // Baseline
    if (basePct != null && basePct >= y0 && basePct <= y1) {
      const by = yScale(basePct);
      svg.appendChild(
        el("line", {
          x1: ml,
          y1: by,
          x2: ml + iw,
          y2: by,
          class: "baseline",
        })
      );
      svg.appendChild(
        el(
          "text",
          { x: ml + iw - 4, y: by - 6, class: "baseline-label", "text-anchor": "end" },
          `Baseline ${basePct.toFixed(1)}%`
        )
      );
    }

    // Axis labels
    svg.appendChild(
      el("text", { x: ml + iw / 2, y: H - 8, class: "axis-title", "text-anchor": "middle" }, "Games played")
    );
    svg.appendChild(
      el(
        "text",
        {
          x: 14,
          y: mt + ih / 2,
          class: "axis-title",
          "text-anchor": "middle",
          transform: `rotate(-90 14 ${mt + ih / 2})`,
        },
        "Win rate"
      )
    );

    // Tick labels (min/max)
    svg.appendChild(
      el("text", { x: ml, y: mt + ih + 16, class: "tick", "text-anchor": "start" }, Math.round(x0).toLocaleString())
    );
    svg.appendChild(
      el(
        "text",
        { x: ml + iw, y: mt + ih + 16, class: "tick", "text-anchor": "end" },
        Math.round(x1).toLocaleString()
      )
    );
    svg.appendChild(el("text", { x: ml - 8, y: mt + 4, class: "tick", "text-anchor": "end" }, y1.toFixed(1) + "%"));
    svg.appendChild(
      el("text", { x: ml - 8, y: mt + ih, class: "tick", "text-anchor": "end" }, y0.toFixed(1) + "%")
    );

    const tip = document.createElement("div");
    tip.className = "pair-tooltip";
    tip.hidden = true;

    function showTip(pt, evt) {
      tip.hidden = false;
      tip.innerHTML =
        `<strong>${pt.name}</strong><br/>` +
        `${pt.rate.toFixed(1)}% win rate<br/>` +
        `${pt.games.toLocaleString()} games`;
      const rect = wrap.getBoundingClientRect();
      const tx = (evt.clientX || 0) - rect.left + 12;
      const ty = (evt.clientY || 0) - rect.top + 12;
      tip.style.left = Math.min(tx, rect.width - 160) + "px";
      tip.style.top = Math.min(ty, rect.height - 72) + "px";
    }
    function hideTip() {
      tip.hidden = true;
    }

    labels.forEach((pt) => {
      const g = el("g", { class: "pair-point", tabindex: "0", role: "img" });
      g.setAttribute(
        "aria-label",
        `${pt.name}: ${pt.rate.toFixed(1)} percent win rate, ${pt.games.toLocaleString()} games`
      );
      const dot = el("circle", {
        cx: pt.x,
        cy: pt.y,
        r: 7,
        fill: pt.color,
        class: "dot",
      });
      const label = el(
        "text",
        { x: pt.lx, y: pt.ly, class: "pair-label", fill: pt.color },
        pt.short
      );
      g.appendChild(dot);
      g.appendChild(label);
      g.addEventListener("mouseenter", (e) => showTip(pt, e));
      g.addEventListener("mousemove", (e) => showTip(pt, e));
      g.addEventListener("mouseleave", hideTip);
      g.addEventListener("focus", (e) => {
        const rect = wrap.getBoundingClientRect();
        showTip(pt, { clientX: rect.left + pt.x, clientY: rect.top + pt.y });
      });
      g.addEventListener("blur", hideTip);
      g.addEventListener("click", (e) => showTip(pt, e));
      svg.appendChild(g);
    });

    wrap.appendChild(svg);
    wrap.appendChild(tip);
    wrap.addEventListener("mouseleave", hideTip);
    host.appendChild(wrap);
  }

  if (summaryUrl) {
    fetch(summaryUrl)
      .then((r) => (r.ok ? r.json() : null))
      .then((summary) => {
        if (!summary) return;
        const stamp = $("#data-stamp");
        if (stamp && (summary.generated_at || (summary.meta && summary.meta.generated_at))) {
          const raw = summary.generated_at || summary.meta.generated_at;
          stamp.textContent = String(raw).slice(0, 10);
        }
        const host = $("#live-color-tops");
        if (host && summary.top_commons_uncommons_by_color) {
          renderColorTops(host, summary.top_commons_uncommons_by_color);
        }
        const pairHost = $("#live-pair-wrs");
        if (pairHost && summary.color_pairs) {
          renderPairs(
            pairHost,
            summary.color_pairs,
            summary.baseline_win_rate || (summary.meta && summary.meta.baseline && summary.meta.baseline.win_rate)
          );
        }
      })
      .catch(() => {});
  }

  window.copyDeck = function (btn) {
    const box = btn.closest(".decklist-box");
    const pre = box && box.querySelector("pre[data-deck]");
    if (!pre) return;
    const text = pre.textContent || "";
    const done = () => {
      const prevText = btn.textContent;
      btn.textContent = "Copied";
      btn.classList.add("copied");
      setTimeout(() => {
        btn.textContent = prevText;
        btn.classList.remove("copied");
      }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  };
  function fallbackCopy(text, done) {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
      done();
    } finally {
      ta.remove();
    }
  }
})();
