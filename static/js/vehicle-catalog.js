(() => {
    "use strict";

    const catalog = document.getElementById("catalog-fields");

    if (!catalog) {
        return;
    }

    const brand = document.getElementById("id_catalog_brand");
    const model = document.getElementById("id_catalog_model");
    const generation = document.getElementById("id_catalog_generation");
    const engine = document.getElementById("id_catalog_engine");
    const yearInput = document.getElementById("id_year");

    if (!brand || !model || !generation || !engine || !yearInput) {
        return;
    }

    const urls = {
        models: catalog.dataset.modelsUrl,
        generations: catalog.dataset.generationsUrl,
        engines: catalog.dataset.enginesUrl,
    };

    const initial = {
        model: model.value,
        generation: generation.value,
        year: yearInput.value,
        engine: engine.value,
    };

    const generationData = new Map();

    let activeController = null;
    let yearField = yearInput;

    const originalMin = yearInput.getAttribute("min");
    const originalMax = yearInput.getAttribute("max");

    const yearSelect = document.createElement("select");

    for (const attribute of yearInput.attributes) {
        if (
            ["id", "name", "class", "required"].includes(attribute.name) ||
            attribute.name.startsWith("aria-")
        ) {
            yearSelect.setAttribute(attribute.name, attribute.value);
        }
    }

    const status = document.createElement("p");

    status.className = "text-sm text-slate-400";
    status.setAttribute("role", "status");
    status.hidden = true;

    catalog.append(status);

    brand.required = true;
    model.required = true;
    generation.required = true;
    engine.required = true;

    function setStatus(message = "") {
        status.textContent = message;
        status.hidden = !message;
    }

    function resetSelect(select, placeholder) {
        select.replaceChildren(new Option(placeholder, ""));
        select.disabled = true;
    }

    function populateSelect(
        select,
        items,
        placeholder,
        getLabel,
        selectedValue = "",
    ) {
        resetSelect(select, placeholder);

        for (const item of items) {
            select.add(
                new Option(getLabel(item), String(item.id)),
            );
        }

        select.value = String(selectedValue);

        if (select.selectedIndex === -1) {
            select.value = "";
        }

        select.disabled = items.length === 0;
    }

    function generationLabel(item) {
        const start = item.year_start;
        const end = item.year_end;

        let label = item.name;

        if (item.body_type) {
            label += ` · ${item.body_type}`;
        }

        if (start && end) {
            label += ` · ${start}–${end}`;
        } else if (start) {
            label += ` · ${start}–`;
        } else if (end) {
            label += ` · Until ${end}`;
        }

        return label;
    }

    function switchYearField(element) {
        if (yearField !== element) {
            yearField.replaceWith(element);
            yearField = element;
        }
    }

    function restoreYearBounds() {
        if (originalMin === null) {
            yearInput.removeAttribute("min");
        } else {
            yearInput.setAttribute("min", originalMin);
        }

        if (originalMax === null) {
            yearInput.removeAttribute("max");
        } else {
            yearInput.setAttribute("max", originalMax);
        }
    }

    function resetYear() {
        switchYearField(yearInput);
        restoreYearBounds();

        yearInput.value = "";
        yearInput.disabled = true;
    }

    function configureYear(item, selectedYear = "") {
        const start = item.year_start;
        const end = item.year_end;

        const hasCompleteRange =
            Number.isInteger(start) &&
            Number.isInteger(end) &&
            end >= start &&
            end - start <= 200;

        if (hasCompleteRange) {
            switchYearField(yearSelect);

            yearSelect.replaceChildren(
                new Option("Select production year", ""),
            );

            for (let year = start; year <= end; year++) {
                yearSelect.add(
                    new Option(String(year), String(year)),
                );
            }

            yearSelect.required = true;
            yearSelect.disabled = false;
            yearSelect.value = String(selectedYear);

            if (yearSelect.selectedIndex === -1) {
                yearSelect.value = "";
            }
        } else {
            switchYearField(yearInput);
            restoreYearBounds();

            if (Number.isInteger(start)) {
                yearInput.min = String(start);
            }

            if (Number.isInteger(end)) {
                yearInput.max = String(end);
            }

            yearInput.required = true;
            yearInput.disabled = false;
            yearInput.value = selectedYear;
        }
    }

    function hasValidYear() {
        return (
            !yearField.disabled &&
            yearField.value !== "" &&
            yearField.checkValidity()
        );
    }

    function updateEngineState() {
        engine.disabled =
            !hasValidYear() || engine.options.length <= 1;
    }

    function resetGenerationFields() {
        resetSelect(generation, "Select generation");
        resetSelect(engine, "Select engine");

        generationData.clear();

        resetYear();
    }

    function resetModelFields() {
        resetSelect(model, "Select model");
        resetGenerationFields();
    }

    async function fetchItems(url, parameter, value, signal) {
        const requestUrl = new URL(url, window.location.origin);

        requestUrl.searchParams.set(parameter, value);

        const response = await fetch(requestUrl, {
            signal,
            headers: {
                Accept: "application/json",
            },
        });

        if (!response.ok || response.redirected) {
            throw new Error(
                `Catalog request failed: ${response.status}`,
            );
        }

        const items = await response.json();

        if (!Array.isArray(items)) {
            throw new Error("Invalid catalog response.");
        }

        signal.throwIfAborted();

        return items;
    }

    async function runRequest(callback) {
        activeController?.abort();

        const controller = new AbortController();

        activeController = controller;

        setStatus("Loading catalog...");

        try {
            await callback(controller.signal);

            if (!controller.signal.aborted) {
                setStatus();
            }
        } catch (error) {
            if (controller.signal.aborted) {
                return;
            }

            console.error(error);

            setStatus(
                "Unable to load catalog data. Please try again.",
            );
        }
    }

    async function loadModels(signal, selectedValue = "") {
        if (!brand.value) {
            return;
        }

        const items = await fetchItems(
            urls.models,
            "brand_id",
            brand.value,
            signal,
        );

        populateSelect(
            model,
            items,
            "Select model",
            (item) => item.name,
            selectedValue,
        );
    }

    async function loadGenerations(signal, selectedValue = "") {
        if (!model.value) {
            return;
        }

        const items = await fetchItems(
            urls.generations,
            "model_id",
            model.value,
            signal,
        );

        generationData.clear();

        for (const item of items) {
            generationData.set(String(item.id), item);
        }

        populateSelect(
            generation,
            items,
            "Select generation",
            generationLabel,
            selectedValue,
        );
    }

    async function loadEngines(signal, selectedValue = "") {
        if (!generation.value) {
            return;
        }

        const items = await fetchItems(
            urls.engines,
            "generation_id",
            generation.value,
            signal,
        );

        populateSelect(
            engine,
            items,
            "Select engine",
            (item) => item.label,
            selectedValue,
        );

        updateEngineState();
    }

    brand.addEventListener("change", () => {
        resetModelFields();

        runRequest(async (signal) => {
            await loadModels(signal);
        });
    });

    model.addEventListener("change", () => {
        resetGenerationFields();

        runRequest(async (signal) => {
            await loadGenerations(signal);
        });
    });

    generation.addEventListener("change", () => {
        resetYear();
        resetSelect(engine, "Select engine");

        runRequest(async (signal) => {
            const item = generationData.get(generation.value);

            if (!item) {
                return;
            }

            configureYear(item);

            await loadEngines(signal);
        });
    });

    catalog.addEventListener("change", (event) => {
        if (event.target.id !== "id_year") {
            return;
        }

        if (!hasValidYear()) {
            engine.value = "";
        }

        updateEngineState();
    });

    async function initialize() {
        resetModelFields();

        await runRequest(async (signal) => {
            if (!brand.value) {
                return;
            }

            await loadModels(signal, initial.model);

            if (!model.value) {
                return;
            }

            await loadGenerations(signal, initial.generation);

            if (!generation.value) {
                return;
            }

            const item = generationData.get(generation.value);

            if (!item) {
                return;
            }

            configureYear(item, initial.year);

            await loadEngines(signal, initial.engine);
        });
    }

    initialize();
})();
