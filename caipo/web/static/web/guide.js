// The character at the bottom right: its eyes follow the pointer, and Escape
// closes the help panel. Without this script it looks ahead, and the panel
// opens and closes from its button. It sends nothing and stores nothing.
(function () {
  "use strict";
  var guide = document.querySelector(".guide");
  if (!guide) {
    return;
  }
  var panel = guide.closest("details");
  if (panel) {
    panel.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && panel.open) {
        panel.open = false;
        guide.focus();
      }
    });
  }

  // Only for a mouse, and never for someone who asked for less motion.
  var follows = window.matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)");
  var REACH = 4;
  var pointer = null;
  var waiting = false;

  function look() {
    waiting = false;
    var box = guide.getBoundingClientRect();
    var x = pointer.x - (box.left + box.width / 2);
    var y = pointer.y - (box.top + box.height / 2);
    var distance = Math.hypot(x, y) || 1;
    // Near the character its eyes move less, so that they never jump across.
    var reach = REACH * Math.min(1, distance / 120);
    guide.style.setProperty("--look-x", ((x / distance) * reach).toFixed(2) + "px");
    guide.style.setProperty("--look-y", ((y / distance) * reach).toFixed(2) + "px");
  }

  document.addEventListener(
    "pointermove",
    function (event) {
      if (!follows.matches || event.pointerType !== "mouse") {
        return;
      }
      pointer = { x: event.clientX, y: event.clientY };
      if (!waiting) {
        waiting = true;
        window.requestAnimationFrame(look);
      }
    },
    { passive: true }
  );
})();
