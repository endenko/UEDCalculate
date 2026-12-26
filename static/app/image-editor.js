/**
 * UED Calculate Interactive Canvas Image Preprocessor
 * Supports crop box drag, rotate (-90°/+90°/fine), zoom, brightness, contrast, and JPEG export.
 */
import { esc, icon, renderIcons } from './ui.js';

export function mountImageEditor(container, file, { onConfirm, onCancel }) {
    const state = {
        img: null,
        rotateDeg: 0,
        zoom: 1,
        brightness: 100,
        contrast: 105,
        crop: null, // normalized {x, y, w, h} on rotated image
        dragging: false,
        dragStart: null,
    };

    container.innerHTML = `
        <div class="stack">
            <div class="editor-stage">
                <canvas id="ocrEditCanvas"></canvas>
            </div>
            <div class="xs muted" style="text-align:center;">Kéo trực tiếp trên ảnh để chọn vùng cần quét OCR (tùy chọn). Để nguyên nếu muốn quét toàn ảnh.</div>
            <div class="grid grid-2" style="gap:10px;">
                <div class="field">
                    <label>Xoay mịn: <span id="lblRot">0°</span></label>
                    <input type="range" id="rngRot" min="-15" max="15" step="1" value="0" />
                </div>
                <div class="field">
                    <label>Phóng to: <span id="lblZoom">100%</span></label>
                    <input type="range" id="rngZoom" min="0.5" max="2.5" step="0.1" value="1" />
                </div>
                <div class="field">
                    <label>Độ sáng: <span id="lblBright">100%</span></label>
                    <input type="range" id="rngBright" min="60" max="160" step="5" value="100" />
                </div>
                <div class="field">
                    <label>Tương phản: <span id="lblContrast">105%</span></label>
                    <input type="range" id="rngContrast" min="70" max="200" step="5" value="105" />
                </div>
            </div>
            <div class="row-between">
                <div class="row">
                    <button type="button" class="btn btn-outline btn-sm" id="btnRotLeft">${icon('rotate-ccw')} Xoay trái 90°</button>
                    <button type="button" class="btn btn-outline btn-sm" id="btnRotRight">${icon('rotate-cw')} Xoay phải 90°</button>
                    <button type="button" class="btn btn-outline btn-sm" id="btnResetEdit">${icon('refresh-cw')} Đặt lại</button>
                </div>
                <div class="row">
                    <button type="button" class="btn btn-outline" id="btnCancelEdit">Chọn ảnh khác</button>
                    <button type="button" class="btn btn-primary" id="btnStartOcr">${icon('scan-text')} Bắt đầu quét OCR</button>
                </div>
            </div>
        </div>
    `;
    renderIcons(container);

    const canvas = container.querySelector('#ocrEditCanvas');
    const ctx = canvas.getContext('2d');
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
        state.img = img;
        draw();
    };
    img.onerror = () => {
        // Fallback: if browser cannot preview HEIC directly, still let user submit raw file to server (pillow-heif)
        container.innerHTML = `
            <div class="card">
                <div class="warn-strip">Trình duyệt không xem trước trực tiếp được định dạng ảnh này (${esc(file.name)}). Bạn vẫn có thể gửi trực tiếp để máy chủ xử lý.</div>
                <div class="row" style="margin-top:12px;justify-content:flex-end;">
                    <button class="btn btn-outline" id="btnHeicBack">Chọn ảnh khác</button>
                    <button class="btn btn-primary" id="btnHeicGo">${icon('scan-text')} Quét ảnh ngay</button>
                </div>
            </div>
        `;
        renderIcons(container);
        container.querySelector('#btnHeicBack').onclick = () => onCancel && onCancel();
        container.querySelector('#btnHeicGo').onclick = () => onConfirm && onConfirm(file, file);
    };
    img.src = url;

    function getTransformedCanvas(targetMax = 1600) {
        const iw = state.img.naturalWidth || state.img.width;
        const ih = state.img.naturalHeight || state.img.height;
        const rad = (state.rotateDeg * Math.PI) / 180;
        const sin = Math.abs(Math.sin(rad));
        const cos = Math.abs(Math.cos(rad));
        const rotW = iw * cos + ih * sin;
        const rotH = iw * sin + ih * cos;
        const scale = Math.min(1, targetMax / Math.max(rotW, rotH)) * (targetMax === 1600 ? 1 : state.zoom);
        const off = document.createElement('canvas');
        off.width = Math.max(1, Math.round(rotW * scale));
        off.height = Math.max(1, Math.round(rotH * scale));
        const octx = off.getContext('2d');
        octx.fillStyle = '#FFFFFF';
        octx.fillRect(0, 0, off.width, off.height);
        octx.filter = `brightness(${state.brightness}%) contrast(${state.contrast}%)`;
        octx.translate(off.width / 2, off.height / 2);
        octx.rotate(rad);
        octx.scale(scale, scale);
        octx.drawImage(state.img, -iw / 2, -ih / 2);
        return off;
    }

    function draw() {
        if (!state.img) return;
        const off = getTransformedCanvas(920);
        canvas.width = off.width;
        canvas.height = off.height;
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(off, 0, 0);
        if (state.crop && state.crop.w > 0.02 && state.crop.h > 0.02) {
            const x = state.crop.x * canvas.width;
            const y = state.crop.y * canvas.height;
            const w = state.crop.w * canvas.width;
            const h = state.crop.h * canvas.height;
            ctx.fillStyle = 'rgba(0,0,0,0.45)';
            ctx.fillRect(0, 0, canvas.width, y);
            ctx.fillRect(0, y + h, canvas.width, canvas.height - (y + h));
            ctx.fillRect(0, y, x, h);
            ctx.fillRect(x + w, y, canvas.width - (x + w), h);
            ctx.strokeStyle = '#FFE45C';
            ctx.lineWidth = 3;
            ctx.strokeRect(x, y, w, h);
        }
    }

    function pointerNorm(ev) {
        const rect = canvas.getBoundingClientRect();
        return {
            x: Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width)),
            y: Math.max(0, Math.min(1, (ev.clientY - rect.top) / rect.height)),
        };
    }

    canvas.addEventListener('pointerdown', (ev) => {
        state.dragging = true;
        state.dragStart = pointerNorm(ev);
        state.crop = { x: state.dragStart.x, y: state.dragStart.y, w: 0, h: 0 };
        canvas.setPointerCapture(ev.pointerId);
    });
    canvas.addEventListener('pointermove', (ev) => {
        if (!state.dragging || !state.dragStart) return;
        const p = pointerNorm(ev);
        state.crop = {
            x: Math.min(state.dragStart.x, p.x),
            y: Math.min(state.dragStart.y, p.y),
            w: Math.abs(p.x - state.dragStart.x),
            h: Math.abs(p.y - state.dragStart.y),
        };
        draw();
    });
    canvas.addEventListener('pointerup', () => {
        state.dragging = false;
        if (state.crop && (state.crop.w < 0.04 || state.crop.h < 0.04)) state.crop = null;
        draw();
    });

    const bindRange = (id, lblId, key, fmt) => {
        const el = container.querySelector(id);
        el.addEventListener('input', () => {
            state[key] = Number(el.value);
            container.querySelector(lblId).textContent = fmt(state[key]);
            draw();
        });
    };
    bindRange('#rngRot', '#lblRot', 'rotateDeg', (v) => `${v}°`);
    bindRange('#rngZoom', '#lblZoom', 'zoom', (v) => `${Math.round(v * 100)}%`);
    bindRange('#rngBright', '#lblBright', 'brightness', (v) => `${v}%`);
    bindRange('#rngContrast', '#lblContrast', 'contrast', (v) => `${v}%`);

    container.querySelector('#btnRotLeft').onclick = () => {
        state.rotateDeg -= 90;
        container.querySelector('#lblRot').textContent = `${state.rotateDeg}°`;
        state.crop = null;
        draw();
    };
    container.querySelector('#btnRotRight').onclick = () => {
        state.rotateDeg += 90;
        container.querySelector('#lblRot').textContent = `${state.rotateDeg}°`;
        state.crop = null;
        draw();
    };
    container.querySelector('#btnResetEdit').onclick = () => {
        state.rotateDeg = 0; state.zoom = 1; state.brightness = 100; state.contrast = 105; state.crop = null;
        container.querySelector('#rngRot').value = 0;
        container.querySelector('#rngZoom').value = 1;
        container.querySelector('#rngBright').value = 100;
        container.querySelector('#rngContrast').value = 105;
        container.querySelector('#lblRot').textContent = '0°';
        container.querySelector('#lblZoom').textContent = '100%';
        container.querySelector('#lblBright').textContent = '100%';
        container.querySelector('#lblContrast').textContent = '105%';
        draw();
    };
    container.querySelector('#btnCancelEdit').onclick = () => {
        URL.revokeObjectURL(url);
        if (onCancel) onCancel();
    };
    container.querySelector('#btnStartOcr').onclick = async () => {
        if (!state.img) {
            onConfirm && onConfirm(file, file);
            return;
        }
        const full = getTransformedCanvas(1600);
        let exportCanvas = full;
        if (state.crop && state.crop.w > 0.04 && state.crop.h > 0.04) {
            const c = document.createElement('canvas');
            c.width = Math.max(10, Math.round(state.crop.w * full.width));
            c.height = Math.max(10, Math.round(state.crop.h * full.height));
            c.getContext('2d').drawImage(
                full,
                Math.round(state.crop.x * full.width),
                Math.round(state.crop.y * full.height),
                c.width, c.height,
                0, 0, c.width, c.height
            );
            exportCanvas = c;
        }
        exportCanvas.toBlob((blob) => {
            const processed = blob ? new File([blob], (file.name || 'scan').replace(/\.[^.]+$/, '') + '.jpg', { type: 'image/jpeg' }) : file;
            URL.revokeObjectURL(url);
            onConfirm && onConfirm(processed, file);
        }, 'image/jpeg', 0.92);
    };
}
