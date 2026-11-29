document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    const input = document.getElementById(
        button.dataset.passwordToggle
    );

    if (!input) {
        return;
    }

    button.hidden = false;

    button.addEventListener("click", () => {
        const isVisible = input.type === "password";

        input.type = isVisible ? "text" : "password";
        button.textContent = isVisible ? "Hide" : "Show";
        button.setAttribute("aria-pressed", String(isVisible));
    });
});
