/**
 * UED Calculate Academic Progress & UED Curriculum Roadmap (Tiến độ học tập)
 * Reuses /api/programs & /api/academic/roadmap backed by ke_hoach_dao_tao.json.
 */
import { getAll, getProfile, putItem } from '../db.js';
import { esc, icon, renderIcons, toast } from '../ui.js';

export async function renderRoadmap(container) {
    const [profile, courses] = await Promise.all([getProfile(), getAll('student_courses')]);
    let programs = [];
    let road = null;
    let offlineErr = '';

    try {
        const res = await fetch('/api/programs');
        if (res.ok) programs = await res.json();
    } catch (_e) {
        offlineErr = 'Đang ngoại tuyến — cần kết nối mạng để tải danh sách 68 chương trình đào tạo UED.';
    }

    async function loadProgram(nganh) {
        if (!nganh) { road = null; paint(); return; }
        profile.programId = nganh;
        await putItem('student_profile', profile, true);
        try {
            const res = await fetch('/api/academic/roadmap', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    nganh,
                    courses: courses.map((c) => ({
                        ma_hp: c.courseCode,
                        ten_mon: c.courseName,
                        tin_chi: c.credits,
                        diem_10: c.score10,
                        diem_he_4: c.letterGrade,
                        in_progress: c.courseStatus === 'in_progress',
                        pass_only: c.passOnly,
                    })),
                }),
            });
            if (res.ok) road = await res.json();
        } catch (_e) {
            offlineErr = 'Không thể tải lộ trình CTĐT khi ngoại tuyến.';
        }
        paint();
    }

    function paint() {
        const selected = profile?.programId || '';
        container.innerHTML = `
            <section class="hero-blue">
                <div class="hero-meta">Đối chiếu chương trình đào tạo chính thức UED (${programs.length || 68} ngành)</div>
                <h1 class="hero-title">Tiến độ học tập</h1>
            </section>

            <div class="card" style="margin-bottom:16px;">
                <div class="form-grid" style="align-items:end;">
                    <div class="field">
                        <label>Chọn chương trình đào tạo (ngành học)</label>
                        <select class="select" id="rmProgramSel">
                            <option value="">— Chọn ngành đào tạo UED —</option>
                            ${programs.map((p) => `<option value="${esc(p.nganh)}" ${p.nganh === selected ? 'selected' : ''}>${esc(p.nganh)} (${esc(p.khoa)})</option>`).join('')}
                        </select>
                    </div>
                    <div class="field">
                        <label>Tổng tín chỉ yêu cầu (tự động hoặc tùy chỉnh)</label>
                        <div class="row">
                            <input class="input tabular" id="rmTargetCr" type="number" value="${esc(road?.tin_chi_toi_thieu || profile?.programCredits || 130)}" />
                            <button class="btn btn-soft btn-sm" id="btnSaveCr">Lưu</button>
                        </div>
                    </div>
                </div>
                ${offlineErr ? `<div class="warn-strip" style="margin-top:10px;">${icon('wifi-off')} ${esc(offlineErr)}</div>` : ''}
            </div>

            ${road && road.found ? `
                <section class="grid grid-4" style="margin-bottom:16px;">
                    <div class="kpi-card">
                        <div class="kpi-label">Tiến độ tốt nghiệp</div>
                        <div class="kpi-val tabular" style="color:var(--blue);">${road.percent}%</div>
                        <div class="progress-track" style="margin-top:6px;"><div class="progress-fill" style="width:${road.percent}%;"></div></div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-label">TC đã hoàn thành</div>
                        <div class="kpi-val tabular" style="color:var(--green);">${road.done_credits}</div>
                        <div class="kpi-sub">Bắt buộc: ${road.required_done_credits} · Tự chọn: ${road.elective_done_credits}</div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-label">TC còn lại</div>
                        <div class="kpi-val tabular">${road.remaining_credits}</div>
                        <div class="kpi-sub">Mục tiêu: ${road.tin_chi_toi_thieu || road.required_credits} TC</div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-label">Học phần còn thiếu</div>
                        <div class="kpi-val tabular" style="color:var(--orange);">${road.missing_count}</div>
                        <div class="kpi-sub">Đã đạt ${road.done_count} học phần</div>
                    </div>
                </section>

                <div class="card small" style="margin-bottom:16px;">${esc(road.note)}</div>

                ${(road.semesters || []).length ? `
                    <div class="stack">
                        ${road.semesters.map((s) => `
                            <div class="card">
                                <div class="card-title"><span>Học kỳ ${s.hoc_ky}</span><span class="badge badge-blue tabular">${s.tin_chi_dat} / ${s.tin_chi} TC đạt</span></div>
                                <div class="grid grid-2" style="gap:8px;">
                                    ${[...(s.bat_buoc || []), ...(s.tu_chon || [])].map((row) => {
                                        const stBadge = row.status === 'dat' ? 'badge-green' : (row.status === 'dang_hoc' ? 'badge-blue' : 'badge-muted');
                                        const stText = row.status === 'dat' ? 'Đã đạt' : (row.status === 'dang_hoc' ? 'Đang học' : 'Chưa học');
                                        return `
                                            <div class="row-between small" style="border:1px solid var(--border);border-radius:12px;padding:8px 10px;">
                                                <div>
                                                    <div class="fw-700">${esc(row.ten_mon)}</div>
                                                    <div class="xs muted tabular">${esc(row.ma_hp || '—')} · ${row.tin_chi} TC · ${row.loai === 'tu_chon' ? 'Tự chọn' : 'Bắt buộc'}</div>
                                                </div>
                                                <span class="badge ${stBadge}">${stText}</span>
                                            </div>
                                        `;
                                    }).join('')}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                ` : ''}
            ` : `
                <div class="card empty-state">
                    <div class="empty-icon">${icon('map')}</div>
                    <h4>Chọn ngành học của bạn để xem tiến độ tốt nghiệp</h4>
                    <p>Mỗi ngành tại UED có cấu trúc tín chỉ bắt buộc &amp; tự chọn khác nhau. Hệ thống sẽ đối chiếu chính xác với bảng điểm của bạn.</p>
                </div>
            `}
        `;
        renderIcons(container);

        container.querySelector('#rmProgramSel').onchange = (e) => loadProgram(e.target.value);
        container.querySelector('#btnSaveCr').onclick = async () => {
            profile.programCredits = Number(container.querySelector('#rmTargetCr').value) || 130;
            await putItem('student_profile', profile);
            toast('Đã cập nhật tổng tín chỉ chương trình!', 'success');
        };
    }

    if (profile?.programId) {
        await loadProgram(profile.programId);
    } else {
        paint();
    }
}
