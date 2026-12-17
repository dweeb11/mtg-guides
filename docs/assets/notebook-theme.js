/* Charcoal (default) ↔ cool off-white page toggle. */
(function () {
  "use strict";
  var KEY = "mtg-notebook-page";
  var root = document.documentElement;

  function labelFor(mode) {
    return mode === "cool" ? "charcoal page" : "cool page";
  }

  function apply(mode) {
    if (mode !== "cool") mode = "charcoal";
    if (mode === "cool") root.setAttribute("data-page", "cool");
    else root.removeAttribute("data-page");
    try {
      localStorage.setItem(KEY, mode);
    } catch (_) {}
    document.querySelectorAll("[data-page-toggle]").forEach(function (el) {
      el.textContent = labelFor(mode);
    });
  }

  var start = "charcoal";
  try {
    start = localStorage.getItem(KEY) || "charcoal";
  } catch (_) {}
  apply(start);

  document.querySelectorAll("[data-page-toggle]").forEach(function (el) {
    el.addEventListener("click", function (e) {
      e.preventDefault();
      var cur = root.getAttribute("data-page") === "cool" ? "cool" : "charcoal";
      apply(cur === "cool" ? "charcoal" : "cool");
    });
  });
})();
