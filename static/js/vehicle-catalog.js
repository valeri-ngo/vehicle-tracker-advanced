function initializeCatalog() {
    const catalog = document.getElementById("catalog-fields");
    const brand = document.getElementById("id_catalog_brand");
    const model = document.getElementById("id_catalog_model");
    const generation = document.getElementById("id_catalog_generation");
    const engine = document.getElementById("id_catalog_engine");
    const year = document.getElementById("id_year");

    if (!catalog || !brand || !model || !generation || !engine || !year) {
        return;
    }

    const urls = {
        models: catalog.dataset.modelsUrl,
        generations: catalog.dataset.generationsUrl,
        engines: catalog.dataset.enginesUrl,
    };

    let requestId = 0;
    let generationItems = [];


    brand.addEventListener("change", async function () {
        requestId++;
        const currentRequestId = requestId;
        resetYearBounds(year);
        generationItems = [];

        populateSelect(model, [], "Select model", "name");
        populateSelect(generation, [], "Select generation", "name");
        populateSelect(engine, [], "Select engine", "label");


        if (!brand.value) {
            return;
        }
        try {
            const items = await fetchItems(urls.models, "brand_id", brand.value);

            if (currentRequestId !== requestId) {
                return;
            }

            populateSelect(model, items, "Select model", "name");
        } catch (error) {
            console.error(error);
        }
    });

    model.addEventListener("change", async function () {
        requestId++;
        const currentRequestId = requestId;
        resetYearBounds(year);
        generationItems = [];

        populateSelect(generation, [], "Select generation", "name");
        populateSelect(engine, [], "Select engine", "label");

        if (!model.value) {
            return;
        }

        try {
            const items = await fetchItems(urls.generations, "model_id", model.value);

            if (currentRequestId !== requestId) {
                return;
            }

            generationItems = items;

            populateSelect(generation, items, "Select generation", "generation");
        } catch (error) {
            console.error(error);
        }
    });

    generation.addEventListener("change", async function () {
        requestId++;
        const currentRequestId = requestId;
        resetYearBounds(year);

        populateSelect(engine, [], "Select engine", "label");

        if (!generation.value) {
            return;
        }

        const selectedGeneration = generationItems.find(item => item.id === Number(generation.value));

        setYearBounds(year, selectedGeneration);

        try {
            const items = await fetchItems(urls.engines, "generation_id", generation.value);

            if (currentRequestId !== requestId) {
                return;
            }

            populateSelect(engine, items, "Select engine", "label");
        } catch (error) {
            console.error(error);
        }
    });

    async function initializeYearBounds() {
        if (!model.value) {
            return;
        }
        const currentRequestId = requestId;

        try {
            const items = await fetchItems(urls.generations, "model_id", model.value);
            if (currentRequestId !== requestId) {
                return;
            }
            generationItems = items;
            const selectedGeneration = generationItems.find(item => item.id === Number(generation.value));
            setYearBounds(year, selectedGeneration);
        } catch (error) {
            console.error(error);
        }
    }

    initializeYearBounds();

}

initializeCatalog();

function resetYearBounds(year) {
    year.min = 1800;
    year.max = new Date().getFullYear();
}

async function fetchItems(url, parameter, value) {
    const requestUrl = new URL(url, window.location.origin);
    requestUrl.searchParams.set(parameter, value);
    const response = await fetch(requestUrl);

    if (!response.ok || response.redirected) {
        throw new Error("Failed to fetch items.");
    }

    const items = await response.json();

    if (!Array.isArray(items)) {
        throw new Error("Invalid catalog response.");
    }

    return items;
}

function populateSelect(select, items, placeholder, labelKey) {
    select.replaceChildren();
    const option = new Option(placeholder, "");
    select.add(option);

    for (const item of items) {
        const label = labelKey === "generation" ? generationLabel(item) : item[labelKey];
        const itemOption = new Option(label, item.id);
        select.add(itemOption);
    }
    select.disabled = items.length === 0;

}

function generationLabel(item) {
    const end = item.year_end ?? "Present";
    return `${item.name} - ${item.year_start} - ${end}`;

}

function setYearBounds(year, selectedGeneration) {
    if (selectedGeneration) {
        const currentYear = new Date().getFullYear();
        year.min = Math.max(selectedGeneration.year_start ?? 1800, 1800);
        year.max = Math.min(selectedGeneration.year_end ?? currentYear, currentYear);
    }
}
