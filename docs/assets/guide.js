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

  /* —— Path toggle —— */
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

  /* —— Section panes (draft/sealed tabs) —— */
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

  /* —— Smooth go —— */
  window.go = function (id) {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  /* —— Search —— */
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

  /* —— Color filter tabs —— */
  $$(".color-tabs .tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const color = btn.dataset.color;
      $$(".color-tabs .tab").forEach((b) => b.classList.toggle("active", b === btn));
      $$(".color-pane").forEach((p) => p.classList.toggle("active", p.dataset.color === color));
    });
  });

  /* —— Archetype speed filter —— */
  window.filtArch = function (tag) {
    $$(".arch[data-tags]").forEach((el) => {
      if (tag === "all") {
        el.hidden = false;
        return;
      }
      const tags = (el.dataset.tags || "").split(/\s+/);
      el.hidden = !tags.includes(tag);
    });
  };

  /* —— TOC spy —— */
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

  /* —— Checklist —— */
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

  /* —— Scryfall hover preview —— */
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

  /* —— Inject tiers from summary.json if present —— */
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

  /* —— Arena decklist copy —— */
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

  function renderPairs(host, pairs, baseline) {
    const table = document.createElement("div");
    table.className = "table-wrap";
    const rows = pairs
      .map((p) => {
        const wr = p.win_rate;
        let cls = "mid";
        if (baseline != null) {
          if (wr >= baseline + 0.01) cls = "";
          else if (wr < baseline - 0.02) cls = "low";
        }
        return `<tr><td>${p.colors}</td><td>${p.name || ""}</td><td><span class="wr-pill ${cls}">${pct(wr)}</span></td><td>${p.games.toLocaleString()}</td></tr>`;
      })
      .join("");
    table.innerHTML = `<table><thead><tr><th>Pair</th><th>Name</th><th>Win rate</th><th>Games</th></tr></thead><tbody>${rows}</tbody></table>`;
    host.innerHTML = "";
    host.appendChild(table);
  }
})();
