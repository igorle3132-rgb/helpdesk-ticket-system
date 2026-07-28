const toggle = document.querySelector("#menu-toggle");
const sidebar = document.querySelector("#sidebar");

if (toggle && sidebar) {
    toggle.addEventListener("click", () => {
        const isOpen = sidebar.classList.toggle("open");
        toggle.setAttribute("aria-expanded", String(isOpen));
    });

    document.addEventListener("click", (event) => {
        if (
            sidebar.classList.contains("open") &&
            !sidebar.contains(event.target) &&
            !toggle.contains(event.target)
        ) {
            sidebar.classList.remove("open");
            toggle.setAttribute("aria-expanded", "false");
        }
    });
}

document.querySelectorAll("[data-submit-form]").forEach((form) => {
    form.addEventListener("submit", (event) => {
        const confirmation = form.dataset.confirm;
        if (confirmation && !window.confirm(confirmation)) {
            event.preventDefault();
            return;
        }
        const button = form.querySelector("[data-submit-button]");
        if (button) {
            button.disabled = true;
            button.setAttribute("aria-busy", "true");
            button.textContent = button.dataset.loadingText || "Working…";
        }
    });
});
