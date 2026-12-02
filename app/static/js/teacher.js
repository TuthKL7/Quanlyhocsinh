
// ==========================================================
// 1. KHAI BÁO BIẾN VÀ CẤU HÌNH
// ==========================================================

const API_PHAN_CONG = "/teacher/api/phan-cong";
const API_HOC_SINH = "/teacher/api/hoc-sinh";
const API_LUU_DIEM = "/teacher/api/luu-diem";
const API_DIEM_TRUNG_BINH_LOP = "/teacher/api/diem-trung-binh-lop";

let danhSachPhanCong = [];
let danhSachHocSinh = [];

let soCotDiem = {
    "15P": 1,
    "1T": 1,
    "THI": 1
};

let phanCongDangChon = null;
let daCoBaoCaoMonHoc = false;
let daCoBaoCaoDiemTrungBinhLop = false;


// ==========================================================
// 2. HÀM HỖ TRỢ
// ==========================================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}


function showGradeFeedback(message, isError = false) {
    const box = document.getElementById("grade-feedback");

    if (!box) return;

    box.style.display = "block";
    box.textContent = message;

    box.style.background = isError ? "#fef2f2" : "#e9f9f1";
    box.style.color = isError ? "#b91c1c" : "#167c54";
    box.style.borderColor = isError ? "#fecaca" : "#b7ebd1";
}


function hideGradeFeedback() {
    const box = document.getElementById("grade-feedback");

    if (box) {
        box.style.display = "none";
    }
}


// Đọc JSON và xử lý cả trường hợp Flask trả về HTML lỗi
async function fetchJSON(url, options = {}) {
    const response = await fetch(url, {
        credentials: "same-origin",
        ...options
    });

    const responseText = await response.text();

    let data;

    try {
        data = JSON.parse(responseText);
    } catch (error) {
        throw new Error(
            `Máy chủ trả về dữ liệu không hợp lệ (HTTP ${response.status}).`
        );
    }

    if (!response.ok || data.success === false) {
        throw new Error(
            data.message || `Có lỗi xảy ra (HTTP ${response.status}).`
        );
    }

    return data;
}


// Chuyển dữ liệu điểm thành mảng số hợp lệ
function locDiemHopLe(danhSach) {
    if (!Array.isArray(danhSach)) return [];

    return danhSach
        .filter(value => value !== null && value !== undefined && value !== "")
        .map(Number)
        .filter(value => Number.isFinite(value));
}


// ==========================================================
// 3. TÍNH ĐIỂM TRUNG BÌNH
// ==========================================================

// Công thức:
// ĐTB = (ĐTB 15P + ĐTB 1T * 2 + Điểm thi * 3) / 6
//
// ĐTB 15P: trung bình tất cả điểm 15 phút
// ĐTB 1T: trung bình tất cả điểm 1 tiết
// Điểm thi: điểm thi duy nhất
//
// Chưa có đủ 3 loại điểm thì chưa tính ĐTB.

function tinhDiemTrungBinh(diem15P, diem1T, diemThi) {

    const ds15P = locDiemHopLe(diem15P);
    const ds1T = locDiemHopLe(diem1T);
    const dsThi = locDiemHopLe(diemThi);

    if (
        ds15P.length === 0 ||
        ds1T.length === 0 ||
        dsThi.length === 0
    ) {
        return null;
    }

    const trungBinh15P =
        ds15P.reduce((tong, diem) => tong + diem, 0) / ds15P.length;

    const trungBinh1T =
        ds1T.reduce((tong, diem) => tong + diem, 0) / ds1T.length;

    const diemThiCuoiKy = dsThi[0];

    return (
        trungBinh15P +
        trungBinh1T * 2 +
        diemThiCuoiKy * 3
    ) / 6;
}


function calcSubjectAvgFromRow(row) {

    const diem15P = Array.from(
        row.querySelectorAll(".g-fifteen")
    ).map(input => input.value);

    const diem1T = Array.from(
        row.querySelectorAll(".g-midterm")
    ).map(input => input.value);

    const diemThi = Array.from(
        row.querySelectorAll(".g-final")
    ).map(input => input.value);

    const avg = tinhDiemTrungBinh(
        diem15P,
        diem1T,
        diemThi
    );

    const avgEl = row.querySelector(".row-avg");

    if (avgEl) {
        avgEl.textContent =
            avg === null ? "—" : avg.toFixed(2);
    }

    return avg;
}


// ==========================================================
// 4. CHUYỂN TAB SIDEBAR
// ==========================================================

function khoiTaoChuyenTab() {

    const menuLinks = document.querySelectorAll(
        ".sidebar-menu [data-page]"
    );

    const pageSections = document.querySelectorAll(".page-section");

    menuLinks.forEach(link => {

        link.addEventListener("click", function (event) {

            event.preventDefault();

            const pageId = this.dataset.page;

            menuLinks.forEach(item => {
                item.classList.remove("active");
            });

            this.classList.add("active");

            pageSections.forEach(section => {
                section.classList.remove("active");
            });

            const targetSection = document.getElementById(pageId);

            if (targetSection) {
                targetSection.classList.add("active");
            }
        });
    });
}


// ==========================================================
// 5. TẢI DANH SÁCH PHÂN CÔNG TỪ DATABASE
// ==========================================================

async function taiDanhSachPhanCong() {

    try {

        const result = await fetchJSON(API_PHAN_CONG);

        danhSachPhanCong = Array.isArray(result.data)
            ? result.data
            : [];

        doDuLieuVaoBoLoc();

        if (danhSachPhanCong.length === 0) {
            showGradeFeedback(
                "Giáo viên hiện chưa có phân công giảng dạy.",
                true
            );
        }

    } catch (error) {

        console.error("Lỗi lấy phân công:", error);

        showGradeFeedback(
            error.message || "Không thể tải danh sách phân công.",
            true
        );
    }
}


// ==========================================================
// 6. ĐỔ DỮ LIỆU VÀO CÁC SELECT
// ==========================================================

function themOption(select, value, text) {

    if (!select) return;

    const option = document.createElement("option");

    option.value = value;
    option.textContent = text;

    select.appendChild(option);
}


function doDuLieuVaoSelect(
    selectId,
    danhSach,
    valueKey,
    textKey
) {

    const select = document.getElementById(selectId);

    if (!select) return;

    const giaTriCu = select.value;

    select.innerHTML = "";

    themOption(select, "", "-- Chọn --");

    danhSach.forEach(item => {

        themOption(
            select,
            item[valueKey],
            item[textKey]
        );
    });

    // Giữ lựa chọn cũ nếu vẫn còn hợp lệ
    if (
        giaTriCu &&
        Array.from(select.options).some(
            option => option.value === giaTriCu
        )
    ) {
        select.value = giaTriCu;
    }
}


function layDanhSachKhongTrung(field, labelField) {

    const map = new Map();

    danhSachPhanCong.forEach(item => {

        const value = String(item[field] ?? "");

        if (value && !map.has(value)) {

            map.set(value, {
                value: value,
                label: item[labelField] || value
            });
        }
    });

    return Array.from(map.values());
}


// ==========================================================
// 6.1. ĐỔ DỮ LIỆU VÀO BỘ LỌC
// ==========================================================

function doDuLieuVaoBoLoc() {

    const dsLop = layDanhSachKhongTrung(
        "tenLop",
        "tenLop"
    );

    const dsMon = layDanhSachKhongTrung(
        "maMonHoc",
        "tenMonHoc"
    );

    const dsNam = layDanhSachKhongTrung(
        "namHoc",
        "namHoc"
    );

    const dsLopOptions = dsLop.map(item => ({
        ma: item.value,
        ten: item.label
    }));

    const dsMonOptions = dsMon.map(item => ({
        ma: item.value,
        ten: item.label
    }));

    const dsNamOptions = dsNam.map(item => ({
        ma: item.value,
        ten: item.label
    }));

    // Bộ lọc nhập điểm
    doDuLieuVaoSelect(
        "lookup-class",
        dsLopOptions,
        "ma",
        "ten"
    );

    doDuLieuVaoSelect(
        "lookup-subject",
        dsMonOptions,
        "ma",
        "ten"
    );

    doDuLieuVaoSelect(
        "lookup-year",
        dsNamOptions,
        "ma",
        "ten"
    );

    // Bộ lọc xuất điểm môn học
    doDuLieuVaoSelect(
        "export-sub-class",
        dsLopOptions,
        "ma",
        "ten"
    );

    doDuLieuVaoSelect(
        "export-sub-subject",
        dsMonOptions,
        "ma",
        "ten"
    );

    doDuLieuVaoSelect(
        "export-sub-year",
        dsNamOptions,
        "ma",
        "ten"
    );

    // Bộ lọc điểm trung bình lớp
    doDuLieuVaoSelect(
        "export-avg-class",
        dsLopOptions,
        "ma",
        "ten"
    );

    doDuLieuVaoSelect(
        "export-avg-year",
        dsNamOptions,
        "ma",
        "ten"
    );
}


// ==========================================================
// 7. TÌM PHÂN CÔNG THEO BỘ LỌC
// ==========================================================

function timPhanCong(prefix) {

    let tenLop;
    let maMon;
    let hocKy;
    let namHoc;

    if (prefix === "lookup") {

        tenLop = document.getElementById("lookup-class")?.value;
        maMon = document.getElementById("lookup-subject")?.value;
        hocKy = document.getElementById("lookup-semester")?.value;
        namHoc = document.getElementById("lookup-year")?.value;

    } else {

        tenLop = document.getElementById("export-sub-class")?.value;
        maMon = document.getElementById("export-sub-subject")?.value;
        hocKy = document.getElementById("export-sub-semester")?.value;
        namHoc = document.getElementById("export-sub-year")?.value;
    }

    if (!tenLop || !maMon || !hocKy || !namHoc) {
        return null;
    }

    return danhSachPhanCong.find(item =>
        String(item.tenLop) === String(tenLop) &&
        String(item.maMonHoc) === String(maMon) &&
        String(item.hocKy) === String(hocKy) &&
        String(item.namHoc) === String(namHoc)
    ) || null;
}


// ==========================================================
// 8. TRA CỨU LỚP VÀ LẤY DANH SÁCH HỌC SINH
// ==========================================================

async function timKiemLop() {

    hideGradeFeedback();

    const phanCong = timPhanCong("lookup");

    if (!phanCong) {

        phanCongDangChon = null;
        danhSachHocSinh = [];

        document.getElementById("grade-entry-tbody").innerHTML = "";

        showGradeFeedback(
            "Không tìm thấy phân công phù hợp với lớp, môn, học kỳ và năm học đã chọn.",
            true
        );

        return;
    }

    phanCongDangChon = phanCong;
    danhSachHocSinh = [];

    const title = document.getElementById("grade-table-title");

    if (title) {
        title.textContent =
            `Danh sách điểm - ${phanCong.tenLop} | ${phanCong.tenMonHoc}`;
    }

    const tbody = document.getElementById("grade-entry-tbody");

    if (tbody) {
        tbody.innerHTML = `
            <tr>
                <td colspan="20" class="empty-cell">
                    Đang tải danh sách học sinh...
                </td>
            </tr>
        `;
    }

    try {

        const params = new URLSearchParams({
            maPhanCong: phanCong.maPhanCong
        });

        const result = await fetchJSON(
            `${API_HOC_SINH}?${params.toString()}`
        );

        danhSachHocSinh = Array.isArray(result.data)
            ? result.data
            : [];

        soCotDiem = {
            "15P": Math.max(
                1,
                ...danhSachHocSinh.map(
                    hs => (hs.diem15P || []).length
                )
            ),

            "1T": Math.max(
                1,
                ...danhSachHocSinh.map(
                    hs => (hs.diem1T || []).length
                )
            ),

            "THI": 1
        };

        renderGradeTable();

        apDungLocHocSinh();

        showGradeFeedback(
            `Đã tải ${danhSachHocSinh.length} học sinh của lớp ${phanCong.tenLop}.`,
            false
        );

    } catch (error) {

        console.error("Lỗi tải học sinh:", error);

        danhSachHocSinh = [];

        if (tbody) {
            tbody.innerHTML = "";
        }

        showGradeFeedback(error.message, true);
    }
}


// ==========================================================
// 9. TẠO TIÊU ĐỀ BẢNG ĐIỂM
// ==========================================================

function renderGradeHeader() {

    const thead = document.getElementById("grade-entry-thead");

    if (!thead) return;

    let html = `
        <tr>
            <th rowspan="2">STT</th>
            <th rowspan="2">Mã HS</th>
            <th rowspan="2">Họ và tên</th>

            <th colspan="${soCotDiem["15P"]}">
                Điểm 15 phút
                <button type="button"
                        class="add-score-column"
                        data-add-score="15P"
                        title="Thêm cột điểm 15 phút">
                    +
                </button>
            </th>

            <th colspan="${soCotDiem["1T"]}">
                Điểm 1 tiết
                <button type="button"
                        class="add-score-column"
                        data-add-score="1T"
                        title="Thêm cột điểm 1 tiết">
                    +
                </button>
            </th>

            <th rowspan="2">Điểm thi</th>
            <th rowspan="2">ĐTB</th>
        </tr>

        <tr>
    `;

    for (let i = 0; i < soCotDiem["15P"]; i++) {
        html += `<th>15P ${i + 1}</th>`;
    }

    for (let i = 0; i < soCotDiem["1T"]; i++) {
        html += `<th>1T ${i + 1}</th>`;
    }

    html += `</tr>`;

    thead.innerHTML = html;
}


// ==========================================================
// 10. TẠO CÁC DÒNG HỌC SINH
// ==========================================================

function renderGradeTable() {

    renderGradeHeader();

    const tbody = document.getElementById("grade-entry-tbody");

    if (!tbody) return;

    if (!danhSachHocSinh.length) {

        tbody.innerHTML = `
            <tr>
                <td colspan="20" class="empty-cell">
                    Lớp học chưa có học sinh.
                </td>
            </tr>
        `;

        return;
    }

    tbody.innerHTML = danhSachHocSinh.map((hs, index) => {

        const diem15P = hs.diem15P || [];
        const diem1T = hs.diem1T || [];
        const diemThi = hs.diemThi || [];

        let html = `
            <tr data-code="${escapeHTML(hs.maHocSinh)}">

                <td>${index + 1}</td>

                <td>${escapeHTML(hs.maHocSinh)}</td>

                <td>${escapeHTML(hs.hoTen)}</td>
        `;

        for (let i = 0; i < soCotDiem["15P"]; i++) {

            html += `
                <td>
                    <input type="number"
                           class="grade-input g-fifteen"
                           data-type="15P"
                           min="0"
                           max="10"
                           step="0.1"
                           value="${escapeHTML(diem15P[i] ?? "")}">
                </td>
            `;
        }

        for (let i = 0; i < soCotDiem["1T"]; i++) {

            html += `
                <td>
                    <input type="number"
                           class="grade-input g-midterm"
                           data-type="1T"
                           min="0"
                           max="10"
                           step="0.1"
                           value="${escapeHTML(diem1T[i] ?? "")}">
                </td>
            `;
        }

        html += `
            <td>
                <input type="number"
                       class="grade-input g-final"
                       data-type="THI"
                       min="0"
                       max="10"
                       step="0.1"
                       value="${escapeHTML(diemThi[0] ?? "")}">
            </td>

            <td class="row-avg">—</td>

            </tr>
        `;

        return html;

    }).join("");

    tbody.querySelectorAll("tr[data-code]").forEach(row => {

        row.querySelectorAll(".grade-input").forEach(input => {

            input.addEventListener("input", () => {
                calcSubjectAvgFromRow(row);
            });
        });

        calcSubjectAvgFromRow(row);
    });
}


// ==========================================================
// 11. THÊM CỘT ĐIỂM
// ==========================================================

function khoiTaoThemCotDiem() {

    const thead = document.getElementById("grade-entry-thead");

    if (!thead) return;

    thead.addEventListener("click", function (event) {

        const button = event.target.closest("[data-add-score]");

        if (!button) return;

        const loaiDiem = button.dataset.addScore;

        if (loaiDiem === "15P" && soCotDiem["15P"] >= 5) {

            showGradeFeedback(
                "Chỉ được nhập tối đa 5 cột điểm 15 phút.",
                true
            );

            return;
        }

        if (loaiDiem === "1T" && soCotDiem["1T"] >= 3) {

            showGradeFeedback(
                "Chỉ được nhập tối đa 3 cột điểm 1 tiết.",
                true
            );

            return;
        }

        capNhatDuLieuDiemTuBang();

        soCotDiem[loaiDiem]++;

        renderGradeTable();

        apDungLocHocSinh();
    });
}


// ==========================================================
// 12. ĐỌC ĐIỂM TỪ BẢNG
// ==========================================================

function capNhatDuLieuDiemTuBang() {

    const rows = document.querySelectorAll(
        "#grade-entry-tbody tr[data-code]"
    );

    rows.forEach(row => {

        const maHocSinh = row.dataset.code;

        const hocSinh = danhSachHocSinh.find(
            item => String(item.maHocSinh) === String(maHocSinh)
        );

        if (!hocSinh) return;

        hocSinh.diem15P = Array.from(
            row.querySelectorAll(".g-fifteen")
        ).map(input => input.value);

        hocSinh.diem1T = Array.from(
            row.querySelectorAll(".g-midterm")
        ).map(input => input.value);

        hocSinh.diemThi = Array.from(
            row.querySelectorAll(".g-final")
        ).map(input => input.value);
    });
}


// ==========================================================
// 13. KIỂM TRA ĐIỂM TRƯỚC KHI LƯU
// ==========================================================

function kiemTraDiemTrenBang() {

    const rows = document.querySelectorAll(
        "#grade-entry-tbody tr[data-code]"
    );

    for (const row of rows) {

        const inputs = row.querySelectorAll(".grade-input");

        for (const input of inputs) {

            const value = input.value.trim();

            if (value === "") continue;

            const diem = Number(value);

            if (
                !Number.isFinite(diem) ||
                diem < 0 ||
                diem > 10
            ) {

                input.focus();

                return false;
            }
        }
    }

    return true;
}


// ==========================================================
// 14. LƯU ĐIỂM VÀO DATABASE
// ==========================================================

async function luuDiem() {

    if (!phanCongDangChon) {

        showGradeFeedback(
            "Vui lòng tra cứu lớp trước khi lưu điểm.",
            true
        );

        return;
    }

    if (!danhSachHocSinh.length) {

        showGradeFeedback(
            "Không có học sinh để lưu điểm.",
            true
        );

        return;
    }

    if (!kiemTraDiemTrenBang()) {

        showGradeFeedback(
            "Điểm phải nằm trong khoảng từ 0 đến 10.",
            true
        );

        return;
    }

    capNhatDuLieuDiemTuBang();

    const dsDiem = danhSachHocSinh.map(hs => ({

        maHocSinh: hs.maHocSinh,

        "15P": hs.diem15P || [],

        "1T": hs.diem1T || [],

        "THI": hs.diemThi || []

    }));

    const button = document.getElementById("btn-save-grades");

    if (!button) return;

    const noiDungCu = button.innerHTML;

    button.disabled = true;
    button.textContent = "Đang lưu...";

    try {

        const result = await fetchJSON(API_LUU_DIEM, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                maPhanCong: phanCongDangChon.maPhanCong,

                dsDiem: dsDiem

            })
        });

        showGradeFeedback(
            result.message || "Đã lưu điểm thành công.",
            false
        );

    } catch (error) {

        console.error("Lỗi lưu điểm:", error);

        showGradeFeedback(error.message, true);

    } finally {

        button.disabled = false;
        button.innerHTML = noiDungCu;
    }
}


// ==========================================================
// 15. TÌM KIẾM HỌC SINH THEO MÃ HOẶC HỌ TÊN
// ==========================================================

function apDungLocHocSinh() {

    const keyword = (
        document.getElementById("lookup-keyword")?.value || ""
    ).trim().toLowerCase();

    const rows = document.querySelectorAll(
        "#grade-entry-tbody tr[data-code]"
    );

    rows.forEach(row => {

        const maHocSinh = row.dataset.code.toLowerCase();

        const hoTen = row.cells[2]?.textContent.toLowerCase() || "";

        row.style.display =
            maHocSinh.includes(keyword) ||
            hoTen.includes(keyword)
                ? ""
                : "none";
    });
}


function khoiTaoTimKiemHocSinh() {

    document.getElementById("lookup-keyword")?.addEventListener(
        "input",
        apDungLocHocSinh
    );
}


// ==========================================================
// 16. XUẤT BẢNG DỮ LIỆU RA CSV
// ==========================================================

function downloadTableAsCSV(
    tableSelector,
    filename,
    title = ""
) {

    const table = document.querySelector(tableSelector);

    if (!table) {

        alert("Không tìm thấy bảng dữ liệu.");

        return;
    }

    const lines = [];

    if (title) {

        lines.push(
            `"${String(title).replace(/"/g, '""')}"`
        );

        lines.push("");
    }

    table.querySelectorAll("tr").forEach(tr => {

        const cells = Array.from(
            tr.querySelectorAll("th, td")
        ).map(cell => {

            const input = cell.querySelector("input");

            const text = input
                ? input.value
                : cell.textContent.trim();

            return `"${String(text).replace(/"/g, '""')}"`;
        });

        if (cells.length) {
            lines.push(cells.join(","));
        }
    });

    const csvContent = "\uFEFF" + lines.join("\n");

    const blob = new Blob(
        [csvContent],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");

    a.href = url;
    a.download = filename;

    document.body.appendChild(a);

    a.click();

    a.remove();

    URL.revokeObjectURL(url);
}


// ==========================================================
// 17. XEM BẢNG ĐIỂM MÔN HỌC
// ==========================================================

async function xemBaoCaoMonHoc() {

    const phanCong = timPhanCong("export-sub");

    if (!phanCong) {

        alert(
            "Vui lòng chọn đầy đủ lớp, môn học, học kỳ và năm học."
        );

        return;
    }

    try {

        const params = new URLSearchParams({
            maPhanCong: phanCong.maPhanCong
        });

        const result = await fetchJSON(
            `${API_HOC_SINH}?${params.toString()}`
        );

        renderSubjectReport(
            result.data || [],
            phanCong
        );

        daCoBaoCaoMonHoc = true;

    } catch (error) {

        console.error("Lỗi xem báo cáo môn học:", error);

        daCoBaoCaoMonHoc = false;

        alert(error.message);
    }
}


function renderSubjectReport(dsHocSinh, phanCong) {

    const thead = document.getElementById("export-subject-thead");

    const tbody = document.getElementById("export-subject-tbody");

    if (!thead || !tbody) return;

    const max15P = Math.max(
        1,
        ...dsHocSinh.map(
            hs => (hs.diem15P || []).length
        )
    );

    const max1T = Math.max(
        1,
        ...dsHocSinh.map(
            hs => (hs.diem1T || []).length
        )
    );

    let header = `
        <tr>
            <th>STT</th>
            <th>Họ tên</th>
    `;

    for (let i = 0; i < max15P; i++) {
        header += `<th>15P ${i + 1}</th>`;
    }

    for (let i = 0; i < max1T; i++) {
        header += `<th>1T ${i + 1}</th>`;
    }

    header += `
            <th>Điểm thi</th>
            <th>ĐTB</th>
        </tr>
    `;

    thead.innerHTML = header;

    if (!dsHocSinh.length) {

        tbody.innerHTML = `
            <tr>
                <td colspan="20" class="empty-cell">
                    Không có học sinh.
                </td>
            </tr>
        `;

        return;
    }

    tbody.innerHTML = dsHocSinh.map((hs, index) => {

        const diem15P = hs.diem15P || [];
        const diem1T = hs.diem1T || [];
        const diemThi = hs.diemThi || [];

        const avg = tinhDiemTrungBinh(
            diem15P,
            diem1T,
            diemThi
        );

        let row = `
            <tr>
                <td>${index + 1}</td>

                <td>${escapeHTML(hs.hoTen)}</td>
        `;

        for (let i = 0; i < max15P; i++) {

            row += `
                <td>${escapeHTML(diem15P[i] ?? "")}</td>
            `;
        }

        for (let i = 0; i < max1T; i++) {

            row += `
                <td>${escapeHTML(diem1T[i] ?? "")}</td>
            `;
        }

        row += `
                <td>${escapeHTML(diemThi[0] ?? "")}</td>

                <td>${avg === null ? "—" : avg.toFixed(2)}</td>
            </tr>
        `;

        return row;

    }).join("");

    const classEl = document.getElementById("subject-report-class");
    const subjectEl = document.getElementById("subject-report-subject");
    const semesterEl = document.getElementById("subject-report-semester");
    const yearEl = document.getElementById("subject-report-year");

    if (classEl) {
        classEl.textContent = phanCong.tenLop;
    }

    if (subjectEl) {
        subjectEl.textContent = phanCong.tenMonHoc;
    }

    if (semesterEl) {
        semesterEl.textContent = `Học kỳ ${phanCong.hocKy}`;
    }

    if (yearEl) {
        yearEl.textContent = phanCong.namHoc;
    }
}


// ==========================================================
// 18. XUẤT BẢNG ĐIỂM MÔN HỌC
// ==========================================================

function xuatBaoCaoMonHoc() {

    if (!daCoBaoCaoMonHoc) {

        alert("Vui lòng xem bảng điểm môn học trước khi xuất.");

        return;
    }

    const tenLop =
        document.getElementById("subject-report-class")?.textContent.trim();

    const tenMon =
        document.getElementById("subject-report-subject")?.textContent.trim();

    const namHoc =
        document.getElementById("subject-report-year")?.textContent.trim();

    if (!tenLop || !tenMon || !namHoc) {

        alert("Không tìm thấy thông tin bảng điểm.");

        return;
    }

    downloadTableAsCSV(
        "#export-subject-table",
        `bang_diem_${tenLop}_${tenMon}_${namHoc}.csv`,
        "BẢNG ĐIỂM MÔN HỌC"
    );
}


// ==========================================================
// 19. CẬP NHẬT THÔNG TIN BÁO CÁO ĐIỂM TRUNG BÌNH
// ==========================================================

function syncExportAvgYearLabel() {

    const yearVal =
        document.getElementById("export-avg-year")?.value || "";

    const classVal =
        document.getElementById("export-avg-class")?.value || "";

    const yearEl =
        document.getElementById("export-avg-year-value");

    const classEl =
        document.getElementById("export-avg-class-value");

    if (yearEl) {
        yearEl.textContent = yearVal;
    }

    if (classEl) {
        classEl.textContent = classVal;
    }

    return {
        year: yearVal,
        lop: classVal
    };
}


// ==========================================================
// 20. HIỂN THỊ BẢNG ĐIỂM TRUNG BÌNH LỚP
// ==========================================================

function renderDiemTrungBinhLop(data) {

    const tbody = document.getElementById(
        "export-class-avg-tbody"
    );

    if (!tbody) return;

    const table = tbody.closest("table");
    const thead = table?.querySelector("thead");

    if (!thead) {
        throw new Error(
            "Không tìm thấy phần tiêu đề bảng điểm trung bình lớp."
        );
    }

    const dsMonHoc = data.dsMonHoc || [];
    const dsHocSinh = data.dsHocSinh || [];

    let header = `
        <tr>
            <th>STT</th>
            <th>Mã học sinh</th>
            <th>Họ và tên</th>
    `;

    dsMonHoc.forEach(mon => {
        header += `<th>${escapeHTML(mon.tenMonHoc)}</th>`;
    });

    header += `<th>ĐTB chung</th></tr>`;

    thead.innerHTML = header;

    if (dsHocSinh.length === 0) {

        tbody.innerHTML = `
            <tr>
                <td colspan="${dsMonHoc.length + 4}"
                    class="empty-cell">
                    Không có học sinh trong lớp.
                </td>
            </tr>
        `;

        return;
    }

    let html = "";

    dsHocSinh.forEach((hs, index) => {

        html += `
            <tr>
                <td>${index + 1}</td>
                <td>${escapeHTML(hs.maHocSinh)}</td>
                <td>${escapeHTML(hs.hoTen)}</td>
        `;

        dsMonHoc.forEach(mon => {

            const diem = hs.diemTheoMon?.[mon.maMonHoc];

            html += `
                <td>
                    ${
                        diem === null || diem === undefined
                            ? "—"
                            : Number(diem).toFixed(2)
                    }
                </td>
            `;
        });

        html += `
                <td>
                    ${
                        hs.dtbChung === null ||
                        hs.dtbChung === undefined
                            ? "—"
                            : Number(hs.dtbChung).toFixed(2)
                    }
                </td>
            </tr>
        `;
    });

    // Dòng điểm trung bình toàn lớp
    html += `
        <tr class="class-average-summary">
            <td colspan="3">
                <strong>ĐTB toàn lớp</strong>
            </td>
    `;

    dsMonHoc.forEach(mon => {

        const diem = data.dtbToanLopTheoMon?.[mon.maMonHoc];

        html += `
            <td>
                <strong>
                    ${
                        diem === null || diem === undefined
                            ? "—"
                            : Number(diem).toFixed(2)
                    }
                </strong>
            </td>
        `;
    });

    html += `
            <td>
                <strong>
                    ${
                        data.dtbChungToanLop === null ||
                        data.dtbChungToanLop === undefined
                            ? "—"
                            : Number(data.dtbChungToanLop).toFixed(2)
                    }
                </strong>
            </td>
        </tr>
    `;

    tbody.innerHTML = html;
}


// ==========================================================
// 21. XEM ĐIỂM TRUNG BÌNH LỚP
// ==========================================================

async function xemDiemTrungBinhLop() {

    const info = syncExportAvgYearLabel();

    if (!info.year || !info.lop) {

        alert("Vui lòng chọn năm học và lớp học.");

        return;
    }

    const tbody = document.getElementById(
        "export-class-avg-tbody"
    );

    if (tbody) {
        tbody.innerHTML = `
            <tr>
                <td colspan="20" class="empty-cell">
                    Đang tải báo cáo điểm trung bình...
                </td>
            </tr>
        `;
    }

    daCoBaoCaoDiemTrungBinhLop = false;

    try {

        const params = new URLSearchParams({
            tenLop: info.lop,
            namHoc: info.year
        });

        const result = await fetchJSON(
            `${API_DIEM_TRUNG_BINH_LOP}?${params.toString()}`
        );

        if (!result.data) {
            throw new Error("API không trả về dữ liệu báo cáo.");
        }

        renderDiemTrungBinhLop(result.data);

        daCoBaoCaoDiemTrungBinhLop = true;

        showGradeFeedback(
            `Đã tải báo cáo điểm trung bình lớp ${result.data.tenLop || info.lop}, năm học ${result.data.namHoc || info.year}.`,
            false
        );

    } catch (error) {

        console.error("Lỗi xem điểm trung bình lớp:", error);

        if (tbody) {
            tbody.innerHTML = "";
        }

        daCoBaoCaoDiemTrungBinhLop = false;

        alert(error.message);
    }
}


// ==========================================================
// 22. XUẤT ĐIỂM TRUNG BÌNH LỚP RA CSV
// ==========================================================

function xuatDiemTrungBinhLop() {

    if (!daCoBaoCaoDiemTrungBinhLop) {

        alert(
            "Vui lòng xem báo cáo điểm trung bình lớp trước khi xuất."
        );

        return;
    }

    const tbody = document.getElementById(
        "export-class-avg-tbody"
    );

    const table = tbody?.closest("table");

    if (!table) {

        alert("Không tìm thấy bảng điểm trung bình lớp.");

        return;
    }

    const tenLop =
        document.getElementById("export-avg-class-value")
            ?.textContent.trim();

    const namHoc =
        document.getElementById("export-avg-year-value")
            ?.textContent.trim();

    if (!tenLop || !namHoc) {

        alert("Không tìm thấy thông tin lớp hoặc năm học.");

        return;
    }

    const lines = [];

    lines.push('"BẢNG ĐIỂM TRUNG BÌNH CẢ NĂM CỦA LỚP"');
    lines.push(`"Lớp: ${tenLop}"`);
    lines.push(`"Năm học: ${namHoc}"`);
    lines.push("");

    table.querySelectorAll("tr").forEach(tr => {

        const cells = Array.from(
            tr.querySelectorAll("th, td")
        ).map(cell => {

            const text = cell.textContent.trim();

            return `"${text.replace(/"/g, '""')}"`;
        });

        if (cells.length > 0) {
            lines.push(cells.join(","));
        }
    });

    const csvContent = "\uFEFF" + lines.join("\n");

    const blob = new Blob(
        [csvContent],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");

    a.href = url;
    a.download = `diem_trung_binh_lop_${tenLop}_${namHoc}.csv`;

    document.body.appendChild(a);

    a.click();

    a.remove();

    URL.revokeObjectURL(url);
}


// ==========================================================
// 23. KHỞI TẠO CÁC SỰ KIỆN
// ==========================================================

function khoiTaoTeacherPage() {

    // Chuyển tab
    khoiTaoChuyenTab();

    // Tìm kiếm lớp
    document.getElementById("btn-search-class")?.addEventListener(
        "click",
        timKiemLop
    );

    // Lưu điểm
    document.getElementById("btn-save-grades")?.addEventListener(
        "click",
        luuDiem
    );

    // Thêm cột điểm
    khoiTaoThemCotDiem();

    // Tìm kiếm học sinh
    khoiTaoTimKiemHocSinh();

    // Xem báo cáo môn học
    document.getElementById("btn-preview-subject")?.addEventListener(
        "click",
        xemBaoCaoMonHoc
    );

    // Xuất báo cáo môn học
    document.getElementById("btn-download-subject-csv")?.addEventListener(
        "click",
        xuatBaoCaoMonHoc
    );

    // Cập nhật thông tin báo cáo điểm trung bình lớp
    document.getElementById("export-avg-year")?.addEventListener(
        "change",
        syncExportAvgYearLabel
    );

    document.getElementById("export-avg-class")?.addEventListener(
        "change",
        syncExportAvgYearLabel
    );

    // Xem điểm trung bình lớp
    document.getElementById("btn-preview-class-avg")?.addEventListener(
        "click",
        xemDiemTrungBinhLop
    );

    // Xuất điểm trung bình lớp
    document.getElementById("btn-download-class-avg-csv")?.addEventListener(
        "click",
        xuatDiemTrungBinhLop
    );

    // Tải danh sách phân công
    taiDanhSachPhanCong();
}


// ==========================================================
// 24. CHẠY KHI TRANG ĐÃ TẢI XONG
// ==========================================================

if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        khoiTaoTeacherPage
    );

} else {

    khoiTaoTeacherPage();
}
