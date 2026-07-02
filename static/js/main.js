// main.js - interaktivitas kecil di sisi client

document.addEventListener("DOMContentLoaded", () => {
    // Auto-hilangkan notifikasi flash setelah 4 detik
    document.querySelectorAll(".flash").forEach((el) => {
        setTimeout(() => {
            el.style.transition = "opacity 0.4s ease";
            el.style.opacity = "0";
            setTimeout(() => el.remove(), 400);
        }, 4000);
    });

    // Konfirmasi sebelum menandai pengaduan selesai
    document.querySelectorAll('form[action*="/selesaikan/"]').forEach((form) => {
        form.addEventListener("submit", (e) => {
            if (!confirm("Tandai pengaduan ini sebagai selesai?")) {
                e.preventDefault();
            }
        });
    });
});
