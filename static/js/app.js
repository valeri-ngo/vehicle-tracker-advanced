function initializePasswordToggle() {
    const buttons = document.querySelectorAll("[data-password-toggle]");

    for (const button of buttons) {
        const input = document.getElementById(button.dataset.passwordToggle);

        if (!input) {
            continue;
        }
        button.hidden = false;

        button.addEventListener("click", function () {
            const isHidden = input.type === "password";
            input.type = isHidden ? "text" : "password";
            button.textContent = isHidden ? "Hide" : "Show";
            button.setAttribute("aria-pressed", String(isHidden));
        });
    }
}

initializePasswordToggle();