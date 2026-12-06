function initializeAuthBackground() {
    const authBackground = document.getElementById("auth-background");

    if (!authBackground) {
        return;
    }

    const images = authBackground.dataset.images.split(",");
    const storageKey = "vehicle-tracker-auth-background";
    let previousImage = null;

    try {
        previousImage = sessionStorage.getItem(storageKey);
    } catch (error) {
        console.error(error);
    }

    const availableImages = images.filter(image => image !== previousImage);

    const imagePool = availableImages.length > 0 ? availableImages : images;
    const randomIndex = Math.floor(Math.random() * imagePool.length);
    const selectedImage = imagePool[randomIndex];
    authBackground.src = selectedImage;

    const positions = {
        "1.png": "50% 90%",
        "2.png": "50% 90%",
        "3.png": "50% 80%",
        "4.png": "50% 70%",
    };

    const filename = selectedImage.split("/").pop();
    authBackground.style.objectPosition = positions[filename];

    try {
        sessionStorage.setItem(storageKey, selectedImage);
    } catch (error) {
        console.error(error);
    }
}

initializeAuthBackground();