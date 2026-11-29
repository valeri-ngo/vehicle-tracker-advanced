const authBackground = document.getElementById("auth-background");

if (authBackground) {
    const images = authBackground.dataset.images.split(",");
    const storageKey = "vehicle-tracker-auth-background";

    let previousImage = null;

    try {
        previousImage = sessionStorage.getItem(storageKey);
    } catch {
        // Storage may be unavailable.
    }

    const availableImages = images.filter(
        image => image !== previousImage
    );

    const selectedImage = availableImages[
        Math.floor(Math.random() * availableImages.length)
        ];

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
    } catch {
        // Continue without storing the selection.
    }
}
