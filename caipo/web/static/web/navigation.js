// Collapses the primary navigation behind a menu button on narrow screens,
// and closes an open menu on Escape, on a click elsewhere, or when the focus
// leaves it. The button is made here: without this script there is no button,
// the navigation is shown in full, and a menu closes from its own button.
(function () {
  "use strict";
  var nav = document.getElementById("primary-nav");
  if (!nav) {
    return;
  }
  var toggle = document.createElement("button");
  toggle.type = "button";
  toggle.className = "nav-toggle button--ghost button--small";
  toggle.textContent = nav.getAttribute("data-menu-label") || "Menu";
  toggle.setAttribute("aria-controls", "primary-nav");
  toggle.setAttribute("aria-expanded", "false");
  nav.parentNode.insertBefore(toggle, nav);
  nav.classList.add("is-collapsible");

  function close() {
    nav.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
  }

  toggle.addEventListener("click", function () {
    var open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  });

  var menus = Array.prototype.slice.call(nav.querySelectorAll(".nav-menu"));
  function closeMenusWithout(target) {
    menus.forEach(function (menu) {
      if (menu.open && !menu.contains(target)) {
        menu.open = false;
      }
    });
  }
  menus.forEach(function (menu) {
    menu.addEventListener("focusout", function (event) {
      // With no new target, the pointer or another window has the focus.
      if (event.relatedTarget) {
        closeMenusWithout(event.relatedTarget);
      }
    });
  });
  document.addEventListener("pointerdown", function (event) {
    closeMenusWithout(event.target);
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") {
      return;
    }
    var open = menus.filter(function (menu) {
      return menu.open && menu.contains(document.activeElement);
    })[0];
    if (open) {
      open.open = false;
      open.querySelector("summary").focus();
    } else if (nav.classList.contains("is-open")) {
      close();
      toggle.focus();
    }
  });
})();
