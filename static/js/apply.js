// The online Teacher Application Form (public page, no sign-in). R87 (lead, 21 Dec 2026): qualification and
// experience boxes are added one by one with "+ Add"; without JavaScript every box simply shows.
(function () {
  "use strict";
  Array.prototype.forEach.call(document.querySelectorAll("[data-more]"), function (wrap) {
    var boxes = Array.prototype.slice.call(wrap.querySelectorAll("[data-box]"));
    var add = wrap.querySelector("[data-add]");
    var none = wrap.querySelector("[data-none]");
    var more = add ? add.textContent : "";
    function update() {
      var used = boxes.filter(function (b) { return b.hasAttribute("data-used"); }).length;
      if (add) {
        add.hidden = used === boxes.length;
        add.textContent = used === 0 && add.getAttribute("data-first") ? add.getAttribute("data-first") : more;
      }
      if (none) none.hidden = used > 0;
      var n = 0;  // number the open boxes 1, 2, 3 … in the order they show
      wrap.querySelectorAll("[data-box][data-used] legend").forEach(function (lg) { n++; lg.textContent = lg.textContent.replace(/\d+\s*$/, String(n)); });
    }
    if (add) add.addEventListener("click", function () {
      var next = boxes.filter(function (b) { return !b.hasAttribute("data-used"); })[0];
      if (!next) return;
      next.setAttribute("data-used", "");
      wrap.insertBefore(next, add);  // the new box comes right above the button, after the ones already open
      var first = next.querySelector("input, select, textarea");
      if (first) first.focus();
      update();
    });
    boxes.forEach(function (b) {
      var rm = b.querySelector("[data-remove]");
      if (!rm) return;
      rm.addEventListener("click", function () {
        b.querySelectorAll("input, select, textarea").forEach(function (f) { f.value = ""; });
        b.querySelectorAll(".error").forEach(function (e) { e.remove(); });
        b.removeAttribute("data-used");
        if (add) add.focus();
        update();
      });
    });
    update();
  });
})();
