/**
 * UED Calculate Searchable UED Course Catalog (Danh mục học phần)
 * Accent-insensitive + RapidFuzz search across all UED faculties via /api/academic/courses.
 */
import { getAll, getCurrentSemester, putItem, uid } from '../db.js';
import { closeModal, esc, icon, openModal, renderIcons, semesterFullLabel, toast } from '../ui.js';

export async function renderCatalog(container) {
    const semesters = await getAll('semesters');
    const curSem = await getCurrentSemester();
    const state = { q: '', khoa: '', courses: [], faculties: [], total: 0, loading: false, offline: false };

    async function search() {
        state.loading = true;
        paint();
        try {
            const params = new URLSearchParams({ limit: '40' });
            if (state.q.trim()) params.set('q', state.q.trim());
            if (state.khoa) params.set('khoa', state.khoa);
            const res = await fetch(`/api/academic/courses?${params.toString()}`);
            if (!res.ok) throw new Error('offline');
            const json = await res.json();
            state.courses = json.courses || [];
            state.faculties = json.faculties || state.faculties;
            state.total = json.total || 0;
            state.offline = false;
        } catch (_e) {
            state.offline = true;
        }
        state.loading = false;
        paint();
    }

    function addCourseModal(course) {
        openModal({
            title: `Thêm: ${course.ten_mon}`,
            html: `
                <form id="catAddForm" class="stack">
                    <div class="field"><label>Học kỳ</label>
                        <select class="select" id="caSem">${semesters.map((s) => `<option value="${esc(s.semesterId)}" ${s.semesterId === curSem?.semesterId ? 'selected' : ''}>${esc(semesterFullLabel(s))}</option>`).join('')}</select>
                    </div>
                    <div class="field"><label>Trạng thái học phần</label>
                        <select class="select" id="caStatus">
                            <option value="in_progress">Đang học</option>
                            <option value="completed">Đã hoàn thành (nhập điểm sau)</option>
                            <option value="failed">Chưa đạt / Học lại</option>
                        </select>
                    </div>
                    <div class="field"><label>Ghi chú cá nhân</label><input class="input" id="caNote" placeholder="Tài liệu, giảng viên gợi ý..." /></div>
                    <div class="row" style="justify-content:flex-end;">
                        <button type="button" class="btn btn-outline" data-modal-close>Hủy</button>
                        <button type="submit" class="btn btn-primary">${icon('plus')} Thêm vào bảng điểm</button>
                    </div>
                </form>
            `,
            onMount: (root) => {
                root.querySelector('#catAddForm').onsubmit = async (ev) => {
                    ev.preventDefault();
                    const sem = semesters.find((s) => s.semesterId === root.querySelector('#caSem').value) || curSem;
                    await putItem('student_courses', {
                        recordId: uid('sc'),
                        semesterId: sem.semesterId,
                        academicYear: sem.academicYear,
                        semesterType: sem.semesterType,
                        courseCode: course.ma_hp || '',
                        courseName: course.ten_mon,
                        credits: Number(course.tin_chi) || 3,
                        score10: null,
                        letterGrade: '',
                        gradePoint: null,
                        courseStatus: root.querySelector('#caStatus').value,
                        attemptNumber: 1,
                        notes: root.querySelector('#caNote').value.trim(),
                        source: 'catalog',
                    });
                    closeModal();
                    toast(`Đã thêm "${course.ten_mon}" vào ${semesterFullLabel(sem)}`, 'success');
                };
            },
        });
    }

    function paint() {
        container.innerHTML = `
            <section class="hero-blue">
                <div class="hero-meta">Tìm kiếm không dấu &amp; khớp mờ toàn bộ chương trình đào tạo UED</div>
                <h1 class="hero-title">Danh mục học phần</h1>
            </section>

            <div class="card" style="margin-bottom:16px;">
                <form id="catSearchForm" class="form-grid" style="align-items:end;">
                    <div class="field">
                        <label>Từ khóa (mã HP hoặc tên môn không dấu)</label>
                        <input class="input" id="catQ" value="${esc(state.q)}" placeholder="vd: giai tich, cau truc du lieu, 31241014..." />
                    </div>
                    <div class="field">
                        <label>Khoa</label>
                        <div class="row" style="flex-wrap:nowrap;">
                            <select class="select" id="catKhoa">
                                <option value="">Tất cả các khoa</option>
                                ${state.faculties.map((f) => `<option value="${esc(f)}" ${state.khoa === f ? 'selected' : ''}>${esc(f)}</option>`).join('')}
                            </select>
                            <button class="btn btn-primary" type="submit">${icon('search')} Tìm</button>
                        </div>
                    </div>
                </form>
                ${state.offline ? `<div class="warn-strip" style="margin-top:10px;">${icon('wifi-off')} Đang ngoại tuyến — không thể tra cứu danh mục trên máy chủ.</div>` : ''}
            </div>

            <div class="card">
                <div class="card-title"><span>Kết quả (${state.total} học phần)</span></div>
                ${state.loading ? `<div class="empty-state"><p>Đang tìm kiếm...</p></div>` : (state.courses.length ? `
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead><tr><th>Mã HP</th><th>Tên học phần</th><th>TC</th><th>Khoa</th><th></th></tr></thead>
                            <tbody>
                                ${state.courses.map((c, i) => `
                                    <tr>
                                        <td class="tabular xs fw-600">${esc(c.ma_hp || '—')}</td>
                                        <td class="fw-700">${esc(c.ten_mon)}</td>
                                        <td class="tabular">${c.tin_chi ?? '—'}</td>
                                        <td class="small muted">${esc(c.khoa || '')}</td>
                                        <td><button class="btn btn-soft btn-sm" data-add-cat="${i}">${icon('plus')} Thêm</button></td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                ` : `<div class="empty-state"><p>Không tìm thấy học phần phù hợp.</p></div>`)}
            </div>
        `;
        renderIcons(container);

        container.querySelector('#catSearchForm').onsubmit = (e) => {
            e.preventDefault();
            state.q = container.querySelector('#catQ').value;
            state.khoa = container.querySelector('#catKhoa').value;
            search();
        };
        container.querySelector('#catKhoa').onchange = (e) => {
            state.khoa = e.target.value;
            state.q = container.querySelector('#catQ').value;
            search();
        };
        container.querySelectorAll('[data-add-cat]').forEach((btn) => {
            btn.onclick = () => addCourseModal(state.courses[Number(btn.dataset.addCat)]);
        });
    }

    await search();
}
