function initializeMaintenancePicker() {
    const picker = document.getElementById("maintenance-picker");
    const filters = document.getElementById("maintenance-filters");

    if (!picker || !filters) {
        return;
    }

    const search = document.getElementById("maintenance-search");
    const category = document.getElementById("maintenance-category");
    const selectedOnly = document.getElementById("maintenance-selected");
    const count = document.getElementById("maintenance-count");
    const empty = document.getElementById("maintenance-no-results");
    const reset = document.getElementById("maintenance-reset");

    const groups = picker.querySelectorAll("[data-maintenance-group]");

    function updateFilters() {
        const query = search.value.trim().toLowerCase();
        let selected = 0;
        let visible = 0;

        for (const group of groups) {
            let groupVisible = false;
            const matchesCategory = (!category.value) || (category.value === group.dataset.maintenanceGroup);
            const items = group.querySelectorAll("[data-maintenance-item]");

            for (const item of items) {
                const checked = item.querySelector('input[type="checkbox"]').checked;
                const name = item.querySelector("[data-maintenance-name]").textContent.toLowerCase();
                const matchesSearch = name.includes(query);
                const matchesSelected = !selectedOnly.checked || checked;

                const show = matchesCategory && matchesSearch && matchesSelected;
                item.hidden = !show;

                if (checked) {
                    selected++;
                }

                if (show) {
                    visible++;
                    groupVisible = true;
                }
            }
            group.hidden = !groupVisible;
        }
        count.textContent = `${selected} selected`;
        empty.hidden = visible !== 0;
    }

    filters.addEventListener("input", updateFilters);
    picker.addEventListener("change", updateFilters);
    reset.addEventListener("click", () => {
        search.value = "";
        category.value = "";
        selectedOnly.checked = false;
        updateFilters();
    });

    filters.hidden = false;
    count.hidden = false;
    updateFilters();
}

initializeMaintenancePicker();