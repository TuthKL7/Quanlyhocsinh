// Chuyển tab trên thanh menu bên trái
const menuLinks = document.querySelectorAll(".sidebar-menu [data-page]");
const pageSections = document.querySelectorAll(".page-section");

menuLinks.forEach(link => {
    link.addEventListener("click", function (event) {
        event.preventDefault();

        const pageId = this.dataset.page;

        menuLinks.forEach(item => item.classList.remove("active"));
        this.classList.add("active");

        pageSections.forEach(section => section.classList.remove("active"));

        const targetSection = document.getElementById(pageId);
        if (targetSection) {
            targetSection.classList.add("active");
        }
    });
});

const params = new URLSearchParams(window.location.search);
const activeSectionId = params.get("tab");
if (activeSectionId) {
    const targetLink = document.querySelector(`.sidebar-menu [data-page="${activeSectionId}"]`);
    const targetSection = document.getElementById(activeSectionId);
    if (targetLink && targetSection) {
        menuLinks.forEach(item => item.classList.remove("active"));
        pageSections.forEach(section => section.classList.remove("active"));
        targetLink.classList.add("active");
        targetSection.classList.add("active");
    }
}

function showFeedback(elementId, message, isError = false) {
    const box = document.getElementById(elementId);
    if (!box) return;
    box.style.display = "block";
    box.textContent = message;
    box.style.background = isError ? "#fef2f2" : "#e9f9f1";
    box.style.color = isError ? "#b91c1c" : "#167c54";
    box.style.borderColor = isError ? "#fecaca" : "#b7ebd1";
}

// Tính tuổi theo ngày sinh để kiểm tra quy định 15 - 20 tuổi
function calculateAge(dobString) {
    if (!dobString) return null;
    const dob = new Date(dobString);
    if (Number.isNaN(dob.getTime())) return null;

    const today = new Date();
    let age = today.getFullYear() - dob.getFullYear();
    const monthDiff = today.getMonth() - dob.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
        age--;
    }
    return age;
}

// 1. Tiếp nhận học sinh (kiểm tra tuổi từ 15 đến 20)
document.getElementById("form-student-intake")?.addEventListener("submit", function (event) {
    const fullname = document.getElementById("intake-fullname").value.trim();
    const gender = document.getElementById("intake-gender").value;
    const dob = document.getElementById("intake-dob").value;
    const address = document.getElementById("intake-address").value.trim();
    const phone = document.getElementById("intake-phone").value.trim();
    const email = document.getElementById("intake-email").value.trim();

    if (!fullname || !gender || !dob || !address || !phone || !email) {
        event.preventDefault();
        showFeedback("intake-feedback", "Vui lòng nhập đầy đủ thông tin Hồ sơ học sinh.", true);
        return;
    }

    const age = calculateAge(dob);
    if (age === null || age < 15 || age > 20) {
        event.preventDefault();
        showFeedback(
            "intake-feedback",
            "Quy định: học sinh tiếp nhận phải có độ tuổi từ 15 đến 20 tuổi.",
            true
        );
    }
});

// 2. Lập danh sách lớp & cập nhật nhãn Lớp / Sĩ số
document.getElementById("btn-build-class-list")?.addEventListener("click", function () {
    const selectedClass = document.getElementById("class-list-select").value;
    const classNameEl = document.getElementById("report-class-name");

    if (classNameEl) {
        classNameEl.textContent = `Lớp: ${selectedClass || ""}`;
    }

    showFeedback(
        "class-list-feedback",
        selectedClass
            ? `Đã lập danh sách lớp ${selectedClass} (tối đa 40 học sinh).`
            : "Vui lòng chọn lớp học để lập danh sách.",
        !selectedClass
    );
});

// 3. Tra cứu học sinh
document.getElementById("btn-search-student")?.addEventListener("click", function () {
    const classVal = document.getElementById("lookup-student-class").value;
    const keyword = document.getElementById("lookup-student-keyword").value.trim();

    const parts = [];
    if (classVal) parts.push(`lớp ${classVal}`);
    if (keyword) parts.push(`từ khóa "${keyword}"`);

    showFeedback(
        "lookup-student-feedback",
        parts.length ? `Đang tra cứu học sinh theo ${parts.join(", ")}.` : "Đang hiển thị danh sách học sinh.",
        false
    );
});

document.getElementById("btn-clear-search-student")?.addEventListener("click", function () {
    document.getElementById("lookup-student-class").value = "";
    document.getElementById("lookup-student-keyword").value = "";
    const feedback = document.getElementById("lookup-student-feedback");
    if (feedback) feedback.style.display = "none";
});

// 4. Phân công giảng dạy
document.getElementById("form-teaching-assignment")?.addEventListener("submit", function (event) {
    event.preventDefault();

    const classVal = document.getElementById("assign-class").value;
    const subjectVal = document.getElementById("assign-subject").value;
    const teacherVal = document.getElementById("assign-teacher").value;

    if (!classVal || !subjectVal || !teacherVal) {
        showFeedback("assignment-feedback", "Vui lòng chọn đầy đủ Lớp học, Môn học và Giáo viên.", true);
        return;
    }

    showFeedback("assignment-feedback", `Đã lưu phân công: ${teacherVal} - ${subjectVal} - Lớp ${classVal}.`, false);
});

// 5. Tạo lớp học (quy định 3 khối 10, 11, 12; tối đa 40 học sinh/lớp)
document.getElementById("form-create-class")?.addEventListener("submit", function (event) {
    const gradeVal = document.getElementById("class-grade").value;
    const className = document.getElementById("class-name").value.trim();
    const maxSize = parseInt(document.getElementById("class-max-size").value, 10);

    if (!gradeVal || !className) {
        event.preventDefault();
        showFeedback("create-class-feedback", "Vui lòng chọn Khối lớp (10, 11, 12) và nhập Tên lớp.", true);
        return;
    }

    if (!Number.isFinite(maxSize) || maxSize < 1 || maxSize > 40) {
        event.preventDefault();
        showFeedback("create-class-feedback", "Quy định: sĩ số tối đa của mỗi lớp không quá 40 học sinh.", true);
    }
});
