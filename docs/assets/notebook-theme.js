/* Dark (charcoal) ↔ Light (cool) page tone. */
(function () {
  "use strict";
  var KEY = "mtg-notebook-page";
  var root = document.documentElement;

  function apply(mode) {
    if (mode !== "cool") mode = "charcoal";
    if (mode === "cool") root.setAttribute("data-page", "cool");
    else root.removeAttribute("data-page");
    try {
      localStorage.setItem(KEY, mode);
    } catch (_) {}
    document.querySelectorAll("[data-page-set]").forEach(function (el) {
      var on = el.getAttribute("data-page-set") === mode;
      el.classList.toggle("active", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  var start = "charcoal";
  try {
    start = localStorage.getItem(KEY) || "charcoal";
  } catch (_) {}
  apply(start);

  document.querySelectorAll("[data-page-set]").forEach(function (el) {
    el.addEventListener("click", function (e) {
      e.preventDefault();
      apply(el.getAttribute("data-page-set") || "charcoal");
    });
  });
})();
