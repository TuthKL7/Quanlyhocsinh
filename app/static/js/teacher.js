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

function showGradeFeedback(message, isError = false) {
    const box = document.getElementById("grade-feedback");
    if (!box) return;
    box.style.display = "block";
    box.textContent = message;
    box.style.background = isError ? "#fef2f2" : "#e9f9f1";
    box.style.color = isError ? "#b91c1c" : "#167c54";
    box.style.borderColor = isError ? "#fecaca" : "#b7ebd1";
}

function calcSubjectAvgFromRow(row) {
    const fifteen = parseFloat(row.querySelector(".g-fifteen")?.value) || 0;
    const midterm = parseFloat(row.querySelector(".g-midterm")?.value) || 0;
    const finalScore = parseFloat(row.querySelector(".g-final")?.value) || 0;

    const avg = (fifteen + midterm * 2 + finalScore * 3) / 6;
    const avgEl = row.querySelector(".row-avg");
    if (avgEl) {
        avgEl.textContent = Number.isFinite(avg) ? avg.toFixed(2) : "0.00";
    }
}

// Gắn tự động tính ĐTB môn cho các dòng hiện có trên bảng nhập điểm
document.querySelectorAll("#grade-entry-tbody tr").forEach(row => {
    row.querySelectorAll(".grade-input").forEach(input => {
        input.addEventListener("input", () => calcSubjectAvgFromRow(row));
    });
});

//  Tra cứu lớp
document.getElementById("btn-search-class")?.addEventListener("click", function () {
    const classVal = document.getElementById("lookup-class").value;
    const subjectVal = document.getElementById("lookup-subject").value;
    const keyword = document.getElementById("lookup-keyword").value.trim();

    if (!classVal || !subjectVal) {
        showGradeFeedback("Vui lòng chọn lớp học và môn học trước khi tra cứu.", true);
        return;
    }

    document.getElementById("grade-table-title").textContent =
        `Danh sách điểm - Lớp ${classVal} | Môn: ${subjectVal}`;

    const infoText = keyword
        ? `Đã tra cứu lớp ${classVal}, môn ${subjectVal} với từ khóa "${keyword}".`
        : `Đã tra cứu lớp ${classVal}, môn ${subjectVal}.`;
    showGradeFeedback(infoText, false);
});

// Lưu điểm
document.getElementById("btn-save-grades")?.addEventListener("click", function () {
    const rows = document.querySelectorAll("#grade-entry-tbody tr[data-code]");
    if (!rows.length) {
        showGradeFeedback("Chưa có danh sách học sinh để lưu điểm.", true);
        return;
    }

    for (const row of rows) {
        const inputs = row.querySelectorAll(".grade-input");
        for (const inp of inputs) {
            const val = parseFloat(inp.value);
            if (Number.isNaN(val) || val < 0 || val > 10) {
                showGradeFeedback("Điểm nhập vào phải nằm trong khoảng từ 0 đến 10.", true);
                return;
            }
        }
        calcSubjectAvgFromRow(row);
    }

    showGradeFeedback("Đã lưu điểm thành công.", false);
});

function downloadTableAsCSV(tableSelector, filename) {
    const table = document.querySelector(tableSelector);
    if (!table) return;

    const rows = [];
    table.querySelectorAll("tr").forEach(tr => {
        const cells = Array.from(tr.querySelectorAll("th, td")).map(cell => {
            const input = cell.querySelector("input");
            const text = input ? input.value : cell.textContent.trim();
            return `"${text.replace(/"/g, '""')}"`;
        });
        if (cells.length) rows.push(cells.join(","));
    });

    const csvContent = "\uFEFF" + rows.join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}


function syncExportAvgYearLabel() {
    const yearVal = document.getElementById("export-avg-year")?.value || "";
    const yearValueEl = document.getElementById("export-avg-year-value");
    if (yearValueEl) {
        yearValueEl.textContent = yearVal;
    }
    return yearVal;
}

// Tự động cập nhật năm học khi người dùng chọn hoặc bấm Xem biểu mẫu
document.getElementById("export-avg-year")?.addEventListener("change", syncExportAvgYearLabel);
document.getElementById("btn-preview-class-avg")?.addEventListener("click", syncExportAvgYearLabel);

// Xem bảng điểm môn học & Xuất điểm môn học
document.getElementById("btn-download-class-avg-csv")?.addEventListener("click", function () {
    const yearVal = syncExportAvgYearLabel();
    const classVal = document.getElementById("export-avg-class").value || "lop";
    const table = document.getElementById("class-avg-report-table");
    if (!table) return;

    const lines = [
        `"BẢNG ĐIỂM MÔN HỌC"`,
        `"Năm học: ${yearVal}"`,
        ""
    ];

    table.querySelectorAll("tr").forEach(tr => {
        const cells = Array.from(tr.querySelectorAll("th, td")).map(cell => {
            const text = cell.textContent.trim();
            return `"${text.replace(/"/g, '""')}"`;
        });
        if (cells.length) lines.push(cells.join(","));
    });

    const csvContent = "\uFEFF" + lines.join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `bang_diem_tb_${classVal}${yearVal ? "_" + yearVal : ""}.csv`;
    a.click();
    URL.revokeObjectURL(url);
});