// ============================================
// 1. XỬ LÝ MỞ VÀ ĐÓNG MENU CON + MŨI TÊN
// ============================================

const menuToggles = document.querySelectorAll(".menu-toggle");

function syncGroupArrow(group) {
  if (!group) return;
  const isOpen = group.classList.contains("open");
  const toggle = group.querySelector(".menu-toggle");
  if (toggle) {
    toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
  }
}

menuToggles.forEach((button) => {
  button.addEventListener("click", function () {
    const group = this.parentElement;
    group.classList.toggle("open");
    syncGroupArrow(group);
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

const accountInfoPage = document.getElementById("account-info-content");

// Các trang quản lý môn học
const subjectPages = {
  "subject-list": document.getElementById("subject-list-content"),
  "subject-add": document.getElementById("subject-add-content"),
  "subject-update": document.getElementById("subject-update-content"),
  "subject-delete": document.getElementById("subject-delete-content"),
  "subject-search": document.getElementById("subject-search-content"),
};

// Các trang quản lý năm học
const yearPages = {
  "year-list": document.getElementById("year-list-content"),
  "year-add": document.getElementById("year-add-content"),
  "year-update": document.getElementById("year-update-content"),
  "year-delete": document.getElementById("year-delete-content"),
  "year-search": document.getElementById("year-search-content"),
  "year-current": document.getElementById("year-current-content"),
};

// Các trang quản lý tài khoản (đã xóa mục khóa/mở khóa)
const accountPages = {
  "account-list": document.getElementById("account-list-content"),
  "account-teacher": document.getElementById("account-teacher-content"),
  "account-staff": document.getElementById("account-staff-content"),
  "account-update": document.getElementById("account-update-content"),
  "account-delete": document.getElementById("account-delete-content"),
  "account-search": document.getElementById("account-search-content"),
};

// Các trang cài đặt quy định
const rulePages = {
  "rule-min": document.getElementById("rule-min-content"),
  "rule-max": document.getElementById("rule-max-content"),
  "rule-size": document.getElementById("rule-size-content"),
};

// Các trang báo cáo tổng kết môn học
const reportPages = {
  "report-create": document.getElementById("report-create-content"),
  "report-list": document.getElementById("report-list-content"),
  "report-export": document.getElementById("report-export-content"),
};

const pageMap = {
  ...subjectPages,
  ...yearPages,
  ...accountPages,
  ...rulePages,
  ...reportPages,
  "account-info": accountInfoPage,
};

// ============================================
// 3. HÀM ẨN TẤT CẢ NỘI DUNG CHỨC NĂNG
// ============================================

function hideAllContent() {
  Object.values(pageMap).forEach((content) => {
    if (content) {
      content.style.display = "none";
    }
  });
}

// ============================================
// 4. HÀM CHUYỂN TRANG
// ============================================

function showPage(page, title) {
  const targetContent = pageMap[page];

  // Nếu mã page không hợp lệ thì về dashboard
  if (page !== "dashboard" && !targetContent) {
    page = "dashboard";
  }

  // Xóa trạng thái active của tất cả menu
  document.querySelectorAll("[data-page]").forEach((item) => {
    item.classList.remove("active");
  });

  // Tìm menu được chọn
  const selectedMenu = document.querySelector(`[data-page="${page}"]`);
  if (selectedMenu) {
    selectedMenu.classList.add("active");
    const menuGroup = selectedMenu.closest(".menu-group");
    if (menuGroup) {
      menuGroup.classList.add("open");
      syncGroupArrow(menuGroup);
    }
  }

  // Ẩn toàn bộ nội dung cũ
  hideAllContent();

  // Hiển thị trang tổng quan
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

  // Hiển thị khu vực chức năng
  if (dashboard) {
    dashboard.classList.remove("active");
    dashboard.style.display = "none";
  }
  if (otherPage) {
    otherPage.classList.add("active");
    otherPage.style.display = "block";
  }

  const resolvedTitle =
    title || (selectedMenu ? selectedMenu.textContent.trim() : "");

  if (sectionTitle && resolvedTitle) {
    sectionTitle.textContent = resolvedTitle;
  }
  if (sectionDescription && resolvedTitle) {
    sectionDescription.textContent = "Khu vực chức năng: " + resolvedTitle;
  }
  if (sectionName && page === "account-info") {
    sectionName.textContent = resolvedTitle || "Thông tin tài khoản";
  }

  if (targetContent) {
    targetContent.style.display = "block";
  }
}

// ============================================
// 5. XỬ LÝ KHI NHẤN VÀO MENU
// ============================================

const menuItems = document.querySelectorAll("[data-page]");

menuItems.forEach((item) => {
  item.addEventListener("click", function (event) {
    event.preventDefault();

    const page = this.dataset.page;
    const title = this.textContent.trim();

    showPage(page, title);
  });
});

// ============================================
// 6. TỰ ĐỘNG MỞ TRANG THEO URL / THAM SỐ
// ============================================

document.addEventListener("DOMContentLoaded", function () {
  const params = new URLSearchParams(window.location.search);
  let page = params.get("page");

  // Hỗ trợ tự mở trang tìm kiếm tài khoản khi gọi trực tiếp route tìm kiếm
  if (
    !page &&
    (window.location.pathname.includes("timKiemTaiKhoanAdmin") ||
      params.has("tuKhoaTaiKhoan"))
  ) {
    page = "account-search";
  }

  if (page && pageMap[page]) {
    const menuItem = document.querySelector(`[data-page="${page}"]`);
    const title = menuItem ? menuItem.textContent.trim() : "";
    showPage(page, title);
  } else {
    showPage("dashboard", "Tổng quan");
  }
});
