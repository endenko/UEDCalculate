/**
 * UED Calculate Application Entry & Router
 * Initializes IndexedDB, Service Worker v3, PWA install prompt, offline indicator, and theme.
 */
import { ensureBootstrap, getAll, getCurrentSemester, getSettings, putItem } from './db.js';
import { renderIcons, syncServiceWorkerReminders, toast } from './ui.js';
import { renderDashboard } from './views/dashboard.js';
import { renderOcrCenter } from './views/ocr-center.js';
import { renderTimetable } from './views/timetable.js';
import { renderExams } from './views/exams.js';
import { renderSemesters } from './views/semesters.js';
import { renderGrades } from './views/grades.js';
import { renderSimulator } from './views/simulator.js';
import { renderRoadmap } from './views/roadmap.js';
import { renderCatalog } from './views/catalog.js';
import { renderReminders } from './views/reminders.js';
import { renderSettings } from './views/settings.js';
import { renderStudyHub } from './views/study-hub.js';
import { renderCampusMap } from './views/campus-map.js';

const ROUTES = {
    dashboard: { title: 'Tổng quan học tập', render: renderDashboard },
    timetable: { title: 'Thời khóa biểu', render: renderTimetable },
    exams: { title: 'Lịch thi & Hạn', render: renderExams },
    grades: { title: 'Bảng điểm & CPA', render: renderGrades },
    ocr: { title: 'OCR thông minh', render: renderOcrCenter },
    semesters: { title: 'Quản lý học kỳ', render: renderSemesters },
    simulator: { title: 'Tính điểm dự kiến', render: renderSimulator },
    roadmap: { title: 'Tiến độ học tập', render: renderRoadmap },
    catalog: { title: 'Danh mục học phần', render: renderCatalog },
    reminders: { title: 'Nhắc nhở học tập', render: renderReminders },
    study: { title: 'Tự học & Tiện ích SV', render: renderStudyHub },
    campus: { title: 'Bản đồ & Phòng học UED', render: renderCampusMap },
    settings: { title: 'Cá nhân & Cài đặt', render: renderSettings },
};

let activeRoute = 'dashboard';
let deferredPrompt = null;

async function navigate(route, params = {}, pushHash = true) {
    const key = ROUTES[route] ? route : 'dashboard';
    activeRoute = key;
    if (pushHash && location.hash !== `#${key}`) {
        history.replaceState(null, '', `#${key}`);
    }
    const meta = ROUTES[key];
    document.getElementById('topbarTitle').textContent = meta.title;

    document.querySelectorAll('[data-route]').forEach((el) => {
        const r = el.dataset.route;
        el.classList.toggle('active', r === key);
    });

    const container = document.getElementById('viewContainer');
    container.scrollTop = 0;
    window.scrollTo({ top: 0, behavior: 'instant' });
    try {
        await meta.render(container, navigate, params);
    } catch (err) {
        console.error('[UED Calculate] Render error:', err);
        container.innerHTML = `<div class="card error-strip">Lỗi hiển thị trang: ${String(err.message || err)}</div>`;
    }
    renderIcons(container);
}

function updateNetworkStatus() {
    const pill = document.getElementById('netStatusPill');
    const txt = document.getElementById('netStatusText');
    if (!pill || !txt) return;
    if (navigator.onLine) {
        pill.classList.remove('offline');
        txt.textContent = 'Trực tuyến';
    } else {
        pill.classList.add('offline');
        txt.textContent = 'Ngoại tuyến';
    }
}

async function syncRemindersToSW() {
    try {
        const [exams, reminders, settings, classes, currentSem] = await Promise.all([
            getAll('examinations'),
            getAll('reminders'),
            getSettings(),
            getAll('timetables'),
            getCurrentSemester(),
        ]);
        syncServiceWorkerReminders(exams, reminders, settings, classes, currentSem);
    } catch (_e) { /* ignore */ }
}

async function boot() {
    // 1. Initialize IndexedDB & safe legacy migration
    await ensureBootstrap();
    const settings = await getSettings();
    if (settings?.theme === 'dark') {
        document.documentElement.dataset.theme = 'dark';
    }

    // 2. Bind navigation buttons
    document.querySelectorAll('[data-route]').forEach((el) => {
        el.addEventListener('click', () => navigate(el.dataset.route));
    });

    // 3. Theme toggle
    document.getElementById('btnThemeToggle')?.addEventListener('click', async () => {
        const st = await getSettings();
        const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = next;
        st.theme = next;
        await putItem('app_settings', st, true);
    });

    // 4. Online/offline indicators
    updateNetworkStatus();
    window.addEventListener('online', () => { updateNetworkStatus(); toast('Đã kết nối mạng trở lại!', 'success'); });
    window.addEventListener('offline', () => { updateNetworkStatus(); toast('Đang ngoại tuyến — dữ liệu trên máy vẫn sẵn sàng.', 'warning'); });

    // 5. PWA install prompt
    const installBtn = document.getElementById('btnInstallPwa');
    window.addEventListener('beforeinstallprompt', (e) => {
        e.preventDefault();
        deferredPrompt = e;
        if (installBtn) installBtn.hidden = false;
    });
    if (installBtn) {
        installBtn.addEventListener('click', async () => {
            if (!deferredPrompt) return;
            deferredPrompt.prompt();
            await deferredPrompt.userChoice;
            deferredPrompt = null;
            installBtn.hidden = true;
        });
    }

    // 6. Register Service Worker v3
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js', { scope: '/' })
            .then(() => setTimeout(syncRemindersToSW, 1500))
            .catch((e) => console.warn('[SW] register failed:', e));
    }

    // 7. Sync reminders whenever data changes
    window.addEventListener('uedcalc:data-changed', (ev) => {
        const s = ev.detail?.store;
        if (s === 'examinations' || s === 'reminders' || s === 'timetables' || s === 'semesters' || s === 'app_settings' || s === '*') {
            syncRemindersToSW();
        }
    });

    // 8. Hash routing
    window.addEventListener('hashchange', () => {
        const h = (location.hash || '#dashboard').slice(1);
        if (ROUTES[h] && h !== activeRoute) navigate(h, {}, false);
    });

    const initialHash = (location.hash || '#dashboard').slice(1);
    renderIcons(document);
    await navigate(ROUTES[initialHash] ? initialHash : 'dashboard', {}, false);
}

boot();
