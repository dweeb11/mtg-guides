/* Shared guide behavior: path filter, search, TOC spy, checklist, Scryfall hover. */
(function () {
  "use strict";

  const root = document.documentElement;
  const storageKey = root.dataset.storageKey || "mtg-guide";
  const cardmapUrl = root.dataset.cardmap;

  function $(sel, el) {
    return (el || document).querySelector(sel);
  }
  function $$(sel, el) {
    return Array.from((el || document).querySelectorAll(sel));
  }

  /* -  - Path toggle -  - */
  function setPath(path) {
    root.classList.remove("path-both", "path-draft", "path-sealed");
    root.classList.add("path-" + path);
    $$(".tab[data-path]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.path === path);
    });
    try {
      localStorage.setItem(storageKey + "-path", path);
    } catch (_) {}
  }

  $$(".tab[data-path]").forEach((btn) => {
    btn.addEventListener("click", () => setPath(btn.dataset.path));
  });
  try {
    setPath(localStorage.getItem(storageKey + "-path") || "both");
  } catch (_) {
    setPath("both");
  }

  /* -  - Section panes (draft/sealed tabs) -  - */
  window.pane = function (group, id) {
    $$(`[data-pane-group="${group}"] .pane`).forEach((p) => {
      p.classList.toggle("active", p.id === `${group}-${id}`);
    });
    $$(`[data-pane-group="${group}"] .tab[data-pane]`).forEach((t) => {
      t.classList.toggle("active", t.dataset.pane === id);
    });
  };

  $$("[data-pane-group] .tab[data-pane]").forEach((btn) => {
    btn.addEventListener("click", () => pane(btn.closest("[data-pane-group]").dataset.paneGroup, btn.dataset.pane));
  });

  /* -  - Smooth go -  - */
  window.go = function (id) {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  /* -  - Search -  - */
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

  /* -  - Color filter tabs -  - */
  $$(".color-tabs .tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const color = btn.dataset.color;
      $$(".color-tabs .tab").forEach((b) => b.classList.toggle("active", b === btn));
      $$(".color-pane").forEach((p) => p.classList.toggle("active", p.dataset.color === color));
    });
  });

  /* Archetype speed filter */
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

  /* -  - TOC spy -  - */
  const tocLinks = $$(".toc a[href^='#']");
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
      { rootMargin: "-30% 0px -55% 0px", threshold: 0 }
    );
    sections.forEach((s) => io.observe(s));
  }

  /* -  - Checklist -  - */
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

  /* -  - Scryfall hover preview -  - */
  let cardmap = {};
  const prev = document.createElement("div");
  prev.id = "prev";
  prev.innerHTML = '<img alt=""/><span class="pl"></span>';
  document.body.appendChild(prev);
  const prevImg = prev.querySelector("img");
  const prevLabel = prev.querySelector(".pl");

  function wireCard(a) {
    const name = a.dataset.cname || a.textContent.trim();
    const meta = cardmap[name] || cardmap[name.replace(/^⧉\s*/, "")];
    if (meta) {
      if (meta.uri && !a.getAttribute("href")) a.href = meta.uri;
      if (meta.small) a.dataset.small = meta.small;
      if (meta.normal) a.dataset.normal = meta.normal;
    }
    if (!a.getAttribute("target")) a.target = "_blank";
    if (!a.getAttribute("rel")) a.rel = "noopener";

    function show(e) {
      const src = a.dataset.normal || a.dataset.small;
      if (!src) return;
      prevImg.src = src;
      prevLabel.textContent = name;
      prev.style.display = "block";
      move(e);
    }
    function hide() {
      prev.style.display = "none";
      prevImg.removeAttribute("src");
    }
    function move(e) {
      const x = (e.clientX || 0) + 16;
      const y = (e.clientY || 0) + 16;
      const w = prev.offsetWidth || 220;
      const h = prev.offsetHeight || 300;
      prev.style.left = Math.min(x, window.innerWidth - w - 8) + "px";
      prev.style.top = Math.min(y, window.innerHeight - h - 8) + "px";
    }
    a.addEventListener("mouseenter", show);
    a.addEventListener("mousemove", move);
    a.addEventListener("mouseleave", hide);
    a.addEventListener("focus", show);
    a.addEventListener("blur", hide);
  }

  function enhanceCards() {
    $$("a.c").forEach(wireCard);
  }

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

  /* -  - Inject tiers from summary.json if present -  - */
  const summaryUrl = root.dataset.summary;
  if (summaryUrl) {
    fetch(summaryUrl)
      .then((r) => (r.ok ? r.json() : null))
      .then((summary) => {
        if (!summary) return;
        const stamp = $("#data-stamp");
        if (stamp && summary.generated_at) {
          const d = summary.generated_at.slice(0, 10);
          const games = summary.baseline_games
            ? ` · ${Number(summary.baseline_games).toLocaleString()} games`
            : "";
          const base = summary.baseline_win_rate
            ? ` · baseline ${(summary.baseline_win_rate * 100).toFixed(1)}%`
            : "";
          stamp.textContent = `Data generated ${d}${games}${base}`;
        }
        const host = $("#live-color-tops");
        if (host && summary.top_commons_uncommons_by_color) {
          renderColorTops(host, summary.top_commons_uncommons_by_color);
        }
        const pairHost = $("#live-pair-wrs");
        if (pairHost && summary.color_pairs) {
          renderPairs(pairHost, summary.color_pairs, summary.baseline_win_rate);
        }
      })
      .catch(() => {});
  }

  function pct(n) {
    return (n * 100).toFixed(1) + "%";
  }

  function renderColorTops(host, byColor) {
    const order = ["W", "U", "B", "R", "G", ""];
    const labels = { W: "White", U: "Blue", B: "Black", R: "Red", G: "Green", "": "Colorless" };
    const tabs = document.createElement("div");
    tabs.className = "color-tabs";
    order.forEach((c, i) => {
      if (!byColor[c] || !byColor[c].length) return;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "tab" + (i === 0 || (i === 1 && !byColor.W) ? " active" : "");
      btn.dataset.color = c || "C";
      btn.textContent = labels[c];
      tabs.appendChild(btn);
    });
    host.innerHTML = "";
    host.appendChild(tabs);
    let first = true;
    order.forEach((c) => {
      const rows = byColor[c];
      if (!rows || !rows.length) return;
      const pane = document.createElement("div");
      pane.className = "color-pane" + (first ? " active" : "");
      pane.dataset.color = c || "C";
      first = false;
      const list = document.createElement("div");
      list.className = "card-list";
      rows.forEach((row) => {
        const el = document.createElement("div");
        el.className = "card-row";
        el.dataset.search = row.name;
        const tier = row.tier || "unrated";
        const href = row.scryfall_uri || "#";
        el.innerHTML =
          `<span class="tier ${tier}">${tier === "unrated" ? "?" : tier}</span>` +
          `<div><a class="c name" href="${href}" data-cname="${row.name}" data-small="${row.image_small || ""}" data-normal="${row.image_normal || ""}">${row.name}</a>` +
          `<div class="sub">${row.rarity}${row.metric === "deck_win_rate" ? " · deck WR" : row.metric === "ever_drawn_win_rate" ? " · GIH" : ""}</div></div>` +
          `<div class="stat">${pct(row.win_rate != null ? row.win_rate : row.ever_drawn_win_rate)}<div class="sub">n=${row.games != null ? row.games : row.ever_drawn_game_count}</div></div>`;
        list.appendChild(el);
      });
      pane.appendChild(list);
      host.appendChild(pane);
    });
    tabs.querySelectorAll(".tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        tabs.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b === btn));
        host.querySelectorAll(".color-pane").forEach((p) =>
          p.classList.toggle("active", p.dataset.color === btn.dataset.color)
        );
      });
    });
    enhanceCards();
  }

  /* -  - Arena decklist copy -  - */
  window.copyDeck = function (btn) {
    const box = btn.closest(".decklist-box");
    const pre = box && box.querySelector("pre[data-deck]");
    if (!pre) return;
    const text = pre.textContent || "";
    const done = () => {
      const prev = btn.textContent;
      btn.textContent = "Copied";
      btn.classList.add("copied");
      setTimeout(() => {
        btn.textContent = prev;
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

})();

