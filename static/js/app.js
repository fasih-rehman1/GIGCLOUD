document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".auto-toast").forEach((toastElement) => {
        const toast = new bootstrap.Toast(toastElement, { delay: 5000 });
        toast.show();
    });
});
