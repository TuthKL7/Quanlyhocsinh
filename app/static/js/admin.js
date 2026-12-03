
// ============================================
// 1. XỬ LÝ MỞ VÀ ĐÓNG MENU CON
// ============================================

const menuToggles = document.querySelectorAll(".menu-toggle");

menuToggles.forEach(button => {
    button.addEventListener("click", function () {
        const group = this.parentElement;

        group.classList.toggle("open");
    });
});


// ============================================
// 2. LẤY CÁC KHU VỰC NỘI DUNG
// ============================================

const dashboard = document.getElementById("dashboard");
const otherPage = document.getElementById("other-page");

const sectionTitle = document.getElementById("section-title");
const sectionDescription = document.getElementById("section-description");
const sectionName = document.getElementById("section-name");

const otherPageContent = document.getElementById("other-page-content");


// Các trang quản lý môn học
const subjectPages = {
    "subject-list": document.getElementById("subject-list-content"),
    "subject-add": document.getElementById("subject-add-content"),
    "subject-update": document.getElementById("subject-update-content"),
    "subject-delete": document.getElementById("subject-delete-content"),
    "subject-search": document.getElementById("subject-search-content")
};


// Các trang quản lý năm học
const yearPages = {
    "year-list": document.getElementById("year-list-content"),
    "year-add": document.getElementById("year-add-content"),
    "year-update": document.getElementById("year-update-content"),
    "year-delete": document.getElementById("year-delete-content"),
    "year-search": document.getElementById("year-search-content"),
    "year-current": document.getElementById("year-current-content")
};


// Các trang quản lý tài khoản
const accountPages = {
    "account-list": document.getElementById("account-list-content"),
    "account-teacher": document.getElementById("account-teacher-content"),
    "account-staff": document.getElementById("account-staff-content"),
    "account-update": document.getElementById("account-update-content"),
    "account-delete": document.getElementById("account-delete-content"),
    "account-search": document.getElementById("account-search-content"),
    "account-lock": document.getElementById("account-lock-content")
};


// Các trang cài đặt quy định
const rulePages = {
    "rule-min": document.getElementById("rule-min-content"),
    "rule-max": document.getElementById("rule-max-content"),
    "rule-size": document.getElementById("rule-size-content")
};


// Các trang báo cáo tổng kết môn học
const reportPages = {
    "report-create": document.getElementById("report-create-content"),
    "report-list": document.getElementById("report-list-content"),
    "report-export": document.getElementById("report-export-content")
};


// ============================================
// 3. HÀM ẨN TẤT CẢ NỘI DUNG CHỨC NĂNG
// ============================================

function hideAllContent() {

    // Ẩn các trang quản lý môn học
    Object.values(subjectPages).forEach(content => {
        if (content) {
            content.style.display = "none";
        }
    });

    // Ẩn các trang quản lý năm học
    Object.values(yearPages).forEach(content => {
        if (content) {
            content.style.display = "none";
        }
    });

    // Ẩn các trang quản lý tài khoản
    Object.values(accountPages).forEach(content => {
        if (content) {
            content.style.display = "none";
        }
    });

    // Ẩn các trang cài đặt quy định
    Object.values(rulePages).forEach(content => {
        if (content) {
            content.style.display = "none";
        }
    });

    // Ẩn các trang báo cáo
    Object.values(reportPages).forEach(content => {
        if (content) {
            content.style.display = "none";
        }
    });

    // Ẩn nội dung chức năng chung
    if (otherPageContent) {
        otherPageContent.style.display = "none";
    }
}


// ============================================
// 4. HÀM CHUYỂN TRANG
// ============================================

function showPage(page, title) {

    // Xóa trạng thái active của tất cả menu
    document.querySelectorAll("[data-page]").forEach(item => {
        item.classList.remove("active");
    });

    // Tìm menu được chọn
    const selectedMenu = document.querySelector(
        `[data-page="${page}"]`
    );

    // Đánh dấu menu đang được chọn
    if (selectedMenu) {
        selectedMenu.classList.add("active");
    }

    // Ẩn toàn bộ nội dung cũ
    hideAllContent();


    // ========================================
    // 4.1. HIỂN THỊ TRANG TỔNG QUAN
    // ========================================

    if (page === "dashboard") {

        if (dashboard) {
            dashboard.classList.add("active");
            dashboard.style.display = "block";
        }

        if (otherPage) {
            otherPage.classList.remove("active");
            otherPage.style.display = "none";
        }

        return;
    }


    // ========================================
    // 4.2. HIỂN THỊ CÁC TRANG CHỨC NĂNG
    // ========================================

    if (dashboard) {
        dashboard.classList.remove("active");
        dashboard.style.display = "none";
    }

    if (otherPage) {
        otherPage.classList.add("active");
        otherPage.style.display = "block";
    }


    // Cập nhật tiêu đề trang
    if (sectionTitle) {
        sectionTitle.textContent = title;
    }

    if (sectionDescription) {
        sectionDescription.textContent =
            "Khu vực chức năng: " + title;
    }

    if (sectionName) {
        sectionName.textContent = title;
    }


    // ========================================
    // 5. HIỂN THỊ CÁC CHỨC NĂNG MÔN HỌC
    // ========================================

    if (subjectPages[page]) {

        subjectPages[page].style.display = "block";

        return;
    }


    // ========================================
    // 6. HIỂN THỊ CÁC CHỨC NĂNG NĂM HỌC
    // ========================================

    if (yearPages[page]) {

        yearPages[page].style.display = "block";

        return;
    }


    // ========================================
    // 7. HIỂN THỊ CÁC CHỨC NĂNG TÀI KHOẢN
    // ========================================

    if (accountPages[page]) {

        accountPages[page].style.display = "block";

        return;
    }


    // ========================================
    // 8. HIỂN THỊ CÁC TRANG CÀI ĐẶT QUY ĐỊNH
    // ========================================

    if (rulePages[page]) {

        rulePages[page].style.display = "block";

        return;
    }


    // ========================================
    // 9. HIỂN THỊ CÁC TRANG BÁO CÁO
    // ========================================

    if (reportPages[page]) {

        reportPages[page].style.display = "block";

        return;
    }


    // ========================================
    // 10. CÁC CHỨC NĂNG KHÁC
    // ========================================

    if (otherPageContent) {
        otherPageContent.style.display = "block";
    }
}


// ============================================
// 11. XỬ LÝ KHI NHẤN VÀO MENU
// ============================================

const menuItems = document.querySelectorAll("[data-page]");

menuItems.forEach(item => {

    item.addEventListener("click", function (event) {

        event.preventDefault();

        // Lấy mã trang từ thuộc tính data-page
        const page = this.dataset.page;

        // Lấy tên chức năng từ nội dung menu
        const title = this.textContent.trim();

        // Chuyển sang trang được chọn
        showPage(page, title);

        // Mở menu cha nếu menu được chọn nằm trong menu con
        const menuGroup = this.closest(".menu-group");

        if (menuGroup) {
            menuGroup.classList.add("open");
        }

    });

});


// ============================================
// 12. TỰ ĐỘNG MỞ TRANG THEO URL
// ============================================

document.addEventListener("DOMContentLoaded", function () {

    const params = new URLSearchParams(window.location.search);

    const page = params.get("page");

    // Nếu URL có tham số page thì mở đúng trang đó
    if (page) {

        const menuItem = document.querySelector(
            `[data-page="${page}"]`
        );

        if (menuItem) {

            const title = menuItem.textContent.trim();

            showPage(page, title);

            // Mở menu cha nếu có
            const menuGroup = menuItem.closest(".menu-group");

            if (menuGroup) {
                menuGroup.classList.add("open");
            }

        } else {
            showPage("dashboard", "Tổng quan");
        }

    } else {
        showPage("dashboard", "Tổng quan");
    }

});
