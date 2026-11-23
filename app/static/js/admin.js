
// Xử lý mở và đóng menu con
const menuToggles = document.querySelectorAll(".menu-toggle");

menuToggles.forEach(button => {
    button.addEventListener("click", function () {
        const group = this.parentElement;
        group.classList.toggle("open");
    });
});

// Chuyển nội dung khi chọn menu
const menuLinks = document.querySelectorAll("[data-page]");

menuLinks.forEach(link => {
    link.addEventListener("click", function (event) {
        event.preventDefault();

        const page = this.dataset.page;

        // Bỏ trạng thái active cũ
        menuLinks.forEach(item => {
            item.classList.remove("active");
        });

        this.classList.add("active");

        // Trang tổng quan
        if (page === "dashboard") {
            document.getElementById("dashboard").classList.add("active");
            document.getElementById("other-page").classList.remove("active");
            return;
        }

        // Hiển thị nội dung mục được chọn
        document.getElementById("dashboard").classList.remove("active");
        document.getElementById("other-page").classList.add("active");

        const title = this.textContent.trim();

        document.getElementById("section-title").textContent = title;
        document.getElementById("section-name").textContent = title;
        document.getElementById("section-description").textContent =
            "Khu vực giao diện: " + title;
    });
});
