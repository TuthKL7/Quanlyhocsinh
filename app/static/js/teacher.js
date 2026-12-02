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

    onePeriodCount = Math.max(
        1,
        ...students.map(student => student.one_period.length)
    );

    createGradeHeader();

    let html = '';

    students.forEach((student, index) => {

        html += `
            <tr data-student-id="${student.id}">
                <td>${index + 1}</td>
                <td>${student.student_code}</td>
                <td>${student.fullname}</td>
        `;

        // Hiển thị điểm 15 phút
        for (let i = 0; i < fifteenCount; i++) {
            html += createScoreInput(
                'g-fifteen',
                i + 1,
                student.fifteen[i] ?? ''
            );
        }

        // Hiển thị điểm 1 tiết
        for (let i = 0; i < onePeriodCount; i++) {
            html += createScoreInput(
                'g-one-period',
                i + 1,
                student.one_period[i] ?? ''
            );
        }

        // Hiển thị điểm thi
        html += createScoreInput(
            'g-final',
            1,
            student.final ?? ''
        );

        html += '</tr>';
    });

    gradeTbody.innerHTML = html;
});


// 9. Tra cứu danh sách học sinh
const btnSearchClass = document.getElementById('btn-search-class');

if (btnSearchClass) {
    btnSearchClass.addEventListener('click', async function () {

        const classId = lookupClass.value;
        const subjectId = lookupSubject.value;
        const schoolYearId = gradeYear.value;
        const semesterId = gradeSemester.value;
        const keyword = lookupKeyword.value.trim();

        // Kiểm tra thông tin tra cứu
        if (!classId || !subjectId || !schoolYearId || !semesterId) {
            showGradeFeedback(
                'Vui lòng chọn đầy đủ năm học, lớp, môn học và học kỳ!',
                true
            );
            return;
        }

        const params = new URLSearchParams({
            class_id: classId,
            subject_id: subjectId,
            school_year_id: schoolYearId,
            semester_id: semesterId,
            keyword: keyword
        });

        try {

            btnSearchClass.disabled = true;
            btnSearchClass.textContent = 'Đang tải...';

            const response = await fetch(
                `${teacherApi.gradeData}?${params.toString()}`
            );

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || 'Không thể lấy dữ liệu!');
            }

            // Hiển thị danh sách học sinh
            displayGradeStudents(data.students);

            showGradeFeedback('Tra cứu dữ liệu thành công!');

        } catch (error) {

            showGradeFeedback(error.message, true);

            gradeTbody.innerHTML = `
                <tr>
                    <td colspan="10" class="empty-row">
                        Không thể tải dữ liệu
                    </td>
                </tr>
            `;

        } finally {

            btnSearchClass.disabled = false;
            btnSearchClass.innerHTML = `
                <i class="fa-solid fa-magnifying-glass"></i>
                Tra cứu
            `;
        }
    });
}


// 10. Thêm cột điểm
const btnAddScoreColumn = document.getElementById('btn-add-score-column');

if (btnAddScoreColumn) {
    btnAddScoreColumn.addEventListener('click', function () {

        const rows = gradeTbody.querySelectorAll('tr[data-student-id]');

        if (rows.length === 0) {
            showGradeFeedback('Vui lòng tra cứu danh sách học sinh trước!', true);
            return;
        }

        // Ưu tiên thêm cột điểm 15 phút
        if (fifteenCount < 5) {
            fifteenCount++;

        } else if (onePeriodCount < 3) {
            onePeriodCount++;

        } else {
            showGradeFeedback('Đã đạt số cột điểm tối đa!', true);
            return;
        }

        // Tạo lại tiêu đề
        createGradeHeader();

        // Thêm cột điểm vào từng học sinh
        rows.forEach(row => {

            const studentId = row.dataset.studentId;

            const student = row.querySelector('td:nth-child(2)').textContent;
            const fullname = row.querySelector('td:nth-child(3)').textContent;

            let html = `
                <td>${studentId}</td>
                <td>${student}</td>
                <td>${fullname}</td>
            `;

            const oldFifteen = Array.from(
                row.querySelectorAll('.g-fifteen')
            ).map(input => input.value);

            const oldOnePeriod = Array.from(
                row.querySelectorAll('.g-one-period')
            ).map(input => input.value);

            const oldFinal = row.querySelector('.g-final')?.value ?? '';

            for (let i = 0; i < fifteenCount; i++) {
                html += createScoreInput(
                    'g-fifteen',
                    i + 1,
                    oldFifteen[i] ?? ''
                );
            }

            for (let i = 0; i < onePeriodCount; i++) {
                html += createScoreInput(
                    'g-one-period',
                    i + 1,
                    oldOnePeriod[i] ?? ''
                );
            }

            html += createScoreInput('g-final', 1, oldFinal);

            row.innerHTML = `
                <td>${Array.from(gradeTbody.children).indexOf(row) + 1}</td>
                ${html}
            `;
        });

        showGradeFeedback('Đã thêm cột điểm!');
    });
}


// 11. Lấy dữ liệu điểm từ bảng
function getGradeData() {

    const rows = gradeTbody.querySelectorAll('tr[data-student-id]');

    const students = [];

    rows.forEach(row => {

        const fifteen = Array.from(
            row.querySelectorAll('.g-fifteen')
        ).map(input => input.value.trim());

        const onePeriod = Array.from(
            row.querySelectorAll('.g-one-period')
        ).map(input => input.value.trim());

        const finalScore = row.querySelector('.g-final')?.value.trim() ?? '';

        students.push({
            student_id: Number(row.dataset.studentId),
            fifteen: fifteen,
            one_period: onePeriod,
            final: finalScore
        });
    });

    return students;
}


// 12. Lưu điểm
const btnSaveGrades = document.getElementById('btn-save-grades');

if (btnSaveGrades) {
    btnSaveGrades.addEventListener('click', async function () {

        const classId = lookupClass.value;
        const subjectId = lookupSubject.value;
        const schoolYearId = gradeYear.value;
        const semesterId = gradeSemester.value;

        // Kiểm tra thông tin
        if (!classId || !subjectId || !schoolYearId || !semesterId) {
            showGradeFeedback('Vui lòng chọn đầy đủ thông tin!', true);
            return;
        }

        const students = getGradeData();

        if (students.length === 0) {
            showGradeFeedback('Không có học sinh để lưu điểm!', true);
            return;
        }

        // Kiểm tra các cột điểm
        for (const student of students) {

            const allScores = [
                ...student.fifteen,
                ...student.one_period,
                student.final
            ];

            for (const value of allScores) {

                if (value === '') {
                    showGradeFeedback('Vui lòng nhập đầy đủ điểm cho tất cả học sinh!', true);
                    return;
                }

                const number = Number(value);

                if (Number.isNaN(number) || number < 0 || number > 10) {
                    showGradeFeedback('Điểm phải nằm trong khoảng từ 0 đến 10!', true);
                    return;
                }
            }
        }

        const payload = {
            class_id: Number(classId),
            subject_id: Number(subjectId),
            school_year_id: Number(schoolYearId),
            semester_id: Number(semesterId),
            students: students
        };

        try {

            btnSaveGrades.disabled = true;
            btnSaveGrades.textContent = 'Đang lưu...';

            const response = await fetch(teacherApi.saveGrades, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || 'Lưu điểm thất bại!');
            }

            showGradeFeedback(data.message);

        } catch (error) {

            showGradeFeedback(error.message, true);

        } finally {

            btnSaveGrades.disabled = false;
            btnSaveGrades.innerHTML = `
                <i class="fa-solid fa-floppy-disk"></i>
                Lưu điểm
            `;
        }
    });
}


// 13. Lọc thông tin phần xuất điểm môn học
const exportSubYear = document.getElementById('export-sub-year');
const exportSubClass = document.getElementById('export-sub-class');
const exportSubSubject = document.getElementById('export-sub-subject');
const exportSubSemester = document.getElementById('export-sub-semester');

if (exportSubYear) {
    exportSubYear.addEventListener('change', function () {

        filterSelectByYear(
            exportSubYear,
            exportSubClass,
            exportSubSubject,
            exportSubSemester
        );
    });
}

if (exportSubClass) {
    exportSubClass.addEventListener('change', function () {

        filterSelectByYear(
            exportSubYear,
            exportSubClass,
            exportSubSubject,
            exportSubSemester
        );
    });
}


// 14. Xem bảng điểm môn học
const btnPreviewSubject = document.getElementById('btn-preview-subject');
const exportSubjectTbody = document.getElementById('export-subject-tbody');

if (btnPreviewSubject) {
    btnPreviewSubject.addEventListener('click', async function () {

        const classId = exportSubClass.value;
        const subjectId = exportSubSubject.value;
        const schoolYearId = exportSubYear.value;
        const semesterId = exportSubSemester.value;

        if (!classId || !subjectId || !schoolYearId || !semesterId) {
            alert('Vui lòng chọn đầy đủ thông tin!');
            return;
        }

        const params = new URLSearchParams({
            class_id: classId,
            subject_id: subjectId,
            school_year_id: schoolYearId,
            semester_id: semesterId
        });

        try {

            btnPreviewSubject.disabled = true;
            btnPreviewSubject.textContent = 'Đang tải...';

            const response = await fetch(
                `${teacherApi.subjectReport}?${params.toString()}`
            );

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || 'Không thể lấy bảng điểm!');
            }

            if (data.students.length === 0) {
                exportSubjectTbody.innerHTML = `
                    <tr>
                        <td colspan="7" class="empty-row">
                            Lớp chưa có học sinh
                        </td>
                    </tr>
                `;
                return;
            }

            let html = '';

            data.students.forEach((student, index) => {

                html += `
                    <tr>
                        <td>${index + 1}</td>
                        <td>${student.student_code}</td>
                        <td>${student.fullname}</td>
                        <td>${student.fifteen.join(', ')}</td>
                        <td>${student.one_period.join(', ')}</td>
                        <td>${student.final ?? ''}</td>
                        <td>${student.average ?? ''}</td>
                    </tr>
                `;
            });

            exportSubjectTbody.innerHTML = html;

        } catch (error) {

            alert(error.message);

        } finally {

            btnPreviewSubject.disabled = false;
            btnPreviewSubject.innerHTML = `
                <i class="fa-solid fa-eye"></i>
                Xem bảng điểm
            `;
        }
    });
}


// 15. Xuất bảng điểm môn học
const btnDownloadSubject = document.getElementById('btn-download-subject-csv');

if (btnDownloadSubject) {
    btnDownloadSubject.addEventListener('click', function () {

        const classId = exportSubClass.value;
        const subjectId = exportSubSubject.value;
        const schoolYearId = exportSubYear.value;
        const semesterId = exportSubSemester.value;

        if (!classId || !subjectId || !schoolYearId || !semesterId) {
            alert('Vui lòng chọn đầy đủ thông tin!');
            return;
        }

        const params = new URLSearchParams({
            class_id: classId,
            subject_id: subjectId,
            school_year_id: schoolYearId,
            semester_id: semesterId
        });

        window.location.href =
            `${teacherApi.exportSubject}?${params.toString()}`;
    });
}


// 16. Lọc thông tin phần điểm trung bình lớp
const exportAvgYear = document.getElementById('export-avg-year');
const exportAvgClass = document.getElementById('export-avg-class');

if (exportAvgYear) {
    exportAvgYear.addEventListener('change', function () {

        filterSelectByYear(
            exportAvgYear,
            exportAvgClass,
            null,
            null
        );
    });
}


// 17. Xem điểm trung bình lớp
const btnPreviewClassAvg = document.getElementById('btn-preview-class-avg');
const exportClassAvgTbody = document.getElementById('export-class-avg-tbody');

if (btnPreviewClassAvg) {
    btnPreviewClassAvg.addEventListener('click', async function () {

        const classId = exportAvgClass.value;
        const schoolYearId = exportAvgYear.value;

        if (!classId || !schoolYearId) {
            alert('Vui lòng chọn năm học và lớp!');
            return;
        }

        const params = new URLSearchParams({
            class_id: classId,
            school_year_id: schoolYearId
        });

        try {

            btnPreviewClassAvg.disabled = true;
            btnPreviewClassAvg.textContent = 'Đang tải...';

            const response = await fetch(
                `${teacherApi.classAverage}?${params.toString()}`
            );

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || 'Không thể lấy dữ liệu!');
            }

            if (data.students.length === 0) {
                exportClassAvgTbody.innerHTML = `
                    <tr>
                        <td colspan="6" class="empty-row">
                            Lớp chưa có học sinh
                        </td>
                    </tr>
                `;
                return;
            }

            let html = '';

            data.students.forEach((student, index) => {

                html += `
                    <tr>
                        <td>${index + 1}</td>
                        <td>${student.student_code}</td>
                        <td>${student.fullname}</td>
                        <td>${student.class_name}</td>
                        <td>${student.hk1 ?? ''}</td>
                        <td>${student.hk2 ?? ''}</td>
                    </tr>
                `;
            });

            exportClassAvgTbody.innerHTML = html;

            const selectedYear = exportAvgYear.selectedOptions[0].textContent;

            document.getElementById('report-school-year').textContent =
                `Năm học ${selectedYear}`;

        } catch (error) {

            alert(error.message);

        } finally {

            btnPreviewClassAvg.disabled = false;
            btnPreviewClassAvg.innerHTML = `
                <i class="fa-solid fa-eye"></i>
                Xem điểm trung bình
            `;
        }
    });
}


// 18. Xuất điểm trung bình lớp
const btnDownloadClassAvg = document.getElementById('btn-download-class-avg-csv');

if (btnDownloadClassAvg) {
    btnDownloadClassAvg.addEventListener('click', function () {

        const classId = exportAvgClass.value;
        const schoolYearId = exportAvgYear.value;

        if (!classId || !schoolYearId) {
            alert('Vui lòng chọn năm học và lớp!');
            return;
        }

        const params = new URLSearchParams({
            class_id: classId,
            school_year_id: schoolYearId
        });

        window.location.href =
            `${teacherApi.exportClassAverage}?${params.toString()}`;
    });
}


function loadDashboardStatistics() {

    const classElement = document.getElementById('stat-classes');
    if (classElement && assignments.length > 0) {
        classElement.textContent = new Set(
            assignments.map(item => item.class_id)
        ).size;
    }

}


// 20. Khởi tạo trang
document.addEventListener('DOMContentLoaded', function () {

    loadDashboardStatistics();

    // Lọc các danh sách theo năm học ban đầu
    filterSelectByYear(
        gradeYear,
        lookupClass,
        lookupSubject,
        gradeSemester
    );

    filterSelectByYear(
        exportSubYear,
        exportSubClass,
        exportSubSubject,
        exportSubSemester
    );

    filterSelectByYear(
        exportAvgYear,
        exportAvgClass,
        null,
        null
    );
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