const navToggle = document.querySelector("[data-nav-toggle]");
const navPanel = document.querySelector("[data-nav-panel]");

if (navToggle && navPanel) {
  navToggle.addEventListener("click", () => {
    const isOpen = navPanel.getAttribute("data-open") === "true";
    navPanel.setAttribute("data-open", String(!isOpen));
    navToggle.setAttribute("aria-expanded", String(!isOpen));
  });
}

document.querySelectorAll("[data-dismiss-flash]").forEach((button) => {
  button.addEventListener("click", () => {
    const flash = button.closest(".flash");
    if (flash) {
      flash.remove();
    }
  });
});

document.querySelectorAll("[data-auto-dismiss]").forEach((flash) => {
  window.setTimeout(() => {
    flash.remove();
  }, 5000);
});

document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    const message = form.getAttribute("data-confirm") || "Are you sure?";
    if (!window.confirm(message)) {
      event.preventDefault();
    }
  });
});
