import { getAll, getById, getCurrentSemester, getProfile, putItem } from '../db.js';
import { esc, semesterFullLabel, toast } from '../ui.js';

// B01.QT824-02. The last criterion has one shared cap for all awards.
const groups = [
    ['I. Ý thức tham gia học tập', [
        ['Đi học chuyên cần, đúng giờ, nghiêm túc và đủ điều kiện dự thi tất cả học phần',4],
        ['Tham gia câu lạc bộ học thuật và hoạt động học thuật, ngoại khóa',2],
        ['Đăng ký, thực hiện, báo cáo đề tài NCKH đúng tiến độ hoặc dự kỳ thi sinh viên giỏi các cấp',2],
        ['Không vi phạm quy chế thi và kiểm tra',6],
        ['Được tập thể lớp công nhận có tinh thần vượt khó, phấn đấu vươn lên trong học tập',2],
        ['Điểm trung bình chung học kỳ',4]]],
    ['II. Ý thức chấp hành nội quy, quy chế trong nhà trường', [
        ['Chấp hành văn bản chỉ đạo của ngành, cấp trên và ĐHĐN được triển khai trong nhà trường',6],
        ['Tham gia đầy đủ, đạt yêu cầu các cuộc vận động và sinh hoạt chính trị theo quy định',4],
        ['Chấp hành nội quy, quy chế và quy định của nhà trường',10],
        ['Đóng học phí và các khoản thu khác đầy đủ, đúng hạn',5]]],
    ['III. Hoạt động chính trị – xã hội, văn nghệ, thể thao, phòng chống tội phạm và tệ nạn xã hội', [
        ['Tham gia đầy đủ, đạt yêu cầu Tuần sinh hoạt công dân sinh viên đầu khóa, năm học và cuối khóa',10],
        ['Tham gia đầy đủ, nghiêm túc hoạt động chính trị, xã hội, văn hóa, văn nghệ, thể thao do trường và ĐHĐN tổ chức, điều động',6],
        ['Tham gia hoạt động công ích, tình nguyện và công tác xã hội trong nhà trường',2],
        ['Tuyên truyền, phòng chống tội phạm và các tệ nạn xã hội',2]]],
    ['IV. Ý thức công dân trong quan hệ với cộng đồng', [
        ['Chấp hành, tuyên truyền chủ trương của Đảng, chính sách, pháp luật của Nhà nước',4],
        ['Tham gia bảo hiểm y tế bắt buộc',10],
        ['Chấp hành, tuyên truyền quy định về an toàn giao thông và văn hóa giao thông',5],
        ['Tham gia hoạt động xã hội có thành tích được ghi nhận, biểu dương, khen thưởng',4],
        ['Chia sẻ, giúp đỡ người gặp khó khăn, hoạn nạn',2]]],
    ['V. Công tác cán bộ lớp, đoàn thể, tổ chức trong trường hoặc thành tích trong học tập, rèn luyện', [
        ['Có ý thức, uy tín và hoàn thành tốt nhiệm vụ quản lý lớp, chức vụ Đảng, Đoàn, Hội và tổ chức khác trong trường',3],
        ['Có kỹ năng tổ chức, quản lý lớp, các tổ chức Đảng, Đoàn, Hội và tổ chức khác trong trường',2],
        ['Hỗ trợ và tham gia tích cực hoạt động chung của lớp, tập thể, khoa, trường và Đại học Đà Nẵng',3],
        ['Đạt thành tích trong học tập, rèn luyện được tặng bằng khen, giấy khen, chứng nhận hoặc thư khen các cấp',2]]]
];
const identity = {name:'Họ và tên', id:'Mã sinh viên', dob:'Ngày sinh', cls:'Lớp sinh hoạt', faculty:'Khoa'};
const bands = ['Kém','Yếu','Trung bình','Khá','Tốt','Xuất sắc'];

export async function renderConduct(root, navigate, params={}) {
    const [profile, semesters, current] = await Promise.all([getProfile(),getAll('semesters'),getCurrentSemester()]);
    const sem = semesters.find(s=>s.semesterId===params.semester) || current;
    const settingId = 'conduct:'+sem.semesterId;
    const draft = await getById('app_settings', settingId) || {};
    const data = {name:profile.fullName,id:profile.studentId,faculty:profile.faculty,...draft.values};
    const files = draft.files || [];
    const label = semesterFullLabel(sem);
    root.innerHTML = `<section class="hero-blue"><div class="hero-meta">B01.QT824-02 · Phiếu tự đánh giá</div>
        <h1 class="hero-title" id="score"></h1></section>
        <form id="conduct" class="stack">
        <div class="card form-grid">
            <label>Học kỳ<select class="select" id="term">${semesters.map(s=>`<option value="${esc(s.semesterId)}" ${s.semesterId===sem.semesterId?'selected':''}>${esc(semesterFullLabel(s))}</option>`).join('')}</select></label>
            ${Object.entries(identity).map(([k,l])=>`<label>${l}<input class="input" name="${k}" value="${esc(data[k]||'')}"></label>`).join('')}
            <label>Kỷ luật<select class="select" name="discipline">${['Không','Khiển trách','Cảnh cáo','Đình chỉ','Buộc thôi học'].map((x,i)=>`<option value="${i}" ${+data.discipline===i?'selected':''}>${x}</option>`).join('')}</select></label>
        </div>
        <section class="card stack"><strong>Minh chứng thành tích · Mục V.4</strong>
            <div class="row"><label class="btn btn-soft">+ Giấy chứng nhận<input hidden multiple type="file" accept="image/jpeg,image/png,image/webp,image/gif,application/pdf" data-kind="GCN"></label>
            <label class="btn btn-soft">+ Giấy khen<input hidden multiple type="file" accept="image/jpeg,image/png,image/webp,image/gif,application/pdf" data-kind="GK"></label></div>
            <div id="evidence"></div><p class="small muted">Mỗi tệp là một minh chứng. Chỉ chọn tệp hợp lệ. Có minh chứng được đề xuất 2 điểm chung, có thể sửa ở mục V.4. Tệp lưu trên máy này.</p>
        </section>
        ${groups.map(([title,items],i)=>`<section class="card stack"><strong>${title} · <output id="sum${i}"></output></strong>
            ${items.map(([text,max],j)=>{
                const key = 'p'+i+'_'+j;
                const options = key==='p0_5' ? ['Dưới 2,0 hoặc chưa rõ · 0','2,0 – 3,19 · 2','3,2 – 4,0 · 4'] : null;
                return `<label class="score-row">${text}${options?`<select class="select" name="${key}">${options.map((o,n)=>`<option value="${n*2}" ${+data[key]===n*2?'selected':''}>${o}</option>`).join('')}</select>`:
                    `<span><input class="input" style="width:76px" type="number" min="0" max="${max}" required name="${key}" value="${esc(data[key]||0)}"> / ${max}</span>`}</label>`;
            }).join('')}</section>`).join('')}
        <div class="card row-between"><strong id="result"></strong><button class="btn btn-primary">Lưu phiếu</button><button type="button" class="btn btn-outline" id="printSheet">In / Lưu PDF</button></div></form>`;
    const form = root.querySelector('#conduct');
    const values = () => Object.fromEntries(new FormData(form));
    function calculate() {
        const d = values();
        let total = 0;
        const tables = groups.map(([title,items],i)=>{
            let sum = 0, cap = 0;
            const lines = items.map(([text,max],j)=>{
                const value = Math.min(max,Math.max(0,Number(d['p'+i+'_'+j])||0));
                sum += value;
                cap += max;
                return `<tr><td>${text}${i===0&&j===5?' (từ 3,2 được 4, từ 2,0 đến dưới 3,2 được 2, dưới 2,0 được 0)':''} <i>(${max} điểm)</i></td><td>${value}</td><td></td></tr>`;
            }).join('');
            total += sum;
            form.querySelector('#sum'+i).textContent = sum+' / '+cap;
            return `<tr><th colspan="3">${title} (${cap} điểm)</th></tr>${lines}<tr><th>Cộng mục ${i+1}</th><th>${sum}</th><th></th></tr>`;
        });
        const level = [35,50,65,80,90].filter(n=>total>=n).length;
        const band = +d.discipline>=3?'Không đánh giá':bands[Math.min(level,[5,3,2][+d.discipline])];
        root.querySelector('#score').textContent = form.querySelector('#result').textContent = total+' / 100 · '+band;
        return {d,total,band,tables};
    }
    function evidence(update=false) {
        const box = form.querySelector('#evidence');
        box.innerHTML = ['GCN','GK'].map(k=>files.filter(f=>f.kind===k).length+' '+k).join(' · ')+
            files.map((f,i)=>`<div class="row-between"><span>${f.kind} · ${esc(f.name)} <button type="button" class="btn btn-soft btn-sm" data-file="${i}">Tải về</button></span><button type="button" class="btn btn-outline btn-sm" data-remove="${i}">Gỡ</button></div>`).join('');
        box.querySelectorAll('[data-file]').forEach(b=>b.onclick=()=>{
            const f = files[+b.dataset.file];
            if(!/^data:(?:image\/(?:webp|png|jpeg|gif)|application\/pdf);base64,/i.test(f.url)) return toast('Định dạng chưa hỗ trợ.', 'warning');
            const link = document.createElement('a');
            link.href = f.url;
            link.download = f.name;
            link.click();
        });
        box.querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{files.splice(+b.dataset.remove,1);evidence(true);});
        if(update) form.elements.p4_3.value = files.length?2:0;
        calculate();
    }
    evidence();
    form.querySelectorAll('[data-kind]').forEach(input=>input.onchange=async()=>{
        for (const file of input.files) {
            if (!/^(?:image\/(?:webp|png|jpeg|gif)|application\/pdf)$/i.test(file.type)) {toast('Chọn ảnh JPG, PNG, WebP, GIF hoặc PDF.','warning');continue;}
            if (files.some(f=>f.name===file.name && f.size===file.size)) continue;
            if (file.size>5*1024*1024 || files.length>=20) {toast('Tối đa 20 tệp, mỗi tệp 5 MB.', 'warning');continue;}
            const reader = new FileReader();
            const url = await new Promise((resolve,reject)=>{reader.onload=()=>resolve(reader.result); reader.onerror=reject; reader.readAsDataURL(file);});
            files.push({kind:input.dataset.kind,name:file.name,size:file.size,url});
        }
        input.value='';
        evidence(true);
    });
    form.oninput = calculate;
    async function save() {
        if (!form.reportValidity()) return false;
        try {
            await putItem('app_settings',{settingId,values:values(),files},true);
            return true;
        } catch {toast('Không lưu được. Hãy kiểm tra dung lượng thiết bị.','error');return false;}
    }
    form.onsubmit = async e => {e.preventDefault();if(await save())toast('Đã lưu phiếu và minh chứng trên máy.','success');};
    form.querySelector('#term').onchange = async e=>{
        if(await save()) navigate('conduct',{semester:e.target.value});
        else e.target.value=sem.semesterId;
    };
    form.querySelector('#printSheet').onclick = async ()=>{
        if(!await save())return;
        const {d,total,band,tables}=calculate();
        const paper=document.createElement('article');
        paper.id='conductPaper';
        const header = '<tr><th>NỘI DUNG ĐÁNH GIÁ</th><th style="width:11%">SV tự ĐG</th><th style="width:11%">Lớp ĐG</th></tr>';
        paper.innerHTML=`<section><div class="signatures"><b>ĐẠI HỌC ĐÀ NẴNG<br>TRƯỜNG ĐẠI HỌC SƯ PHẠM</b><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM<br>Độc lập – Tự do – Hạnh phúc</b></div>
            <center><h3>PHIẾU ĐÁNH GIÁ KẾT QUẢ RÈN LUYỆN CỦA SINH VIÊN</h3><b>${esc(label)}</b></center>
            <p>Họ và tên sinh viên: ${esc(d.name)} · MSSV: ${esc(d.id)} · Ngày sinh: ${esc(d.dob)}<br>Lớp sinh hoạt: ${esc(d.cls)} · Khoa: ${esc(d.faculty)}</p>
            <table>${header}${tables.slice(0,3).join('')}</table><p>B01.QT824-02</p></section>
            <section><table>${header}${tables.slice(3).join('')}<tr><th>Tổng số điểm</th><th>${total}</th><th></th></tr></table>
            <div class="signatures"><div>A. Sinh viên tự xếp loại: ${band}<br>Ngày … / … / …<br><b>Sinh viên</b><br><i>(Ký và ghi rõ họ tên)</i><br><br><br><br>${esc(d.name)}</div>
            <div>B. Xếp loại của tập thể lớp: …………<br>Ngày … / … / …<br><b>Lớp trưởng</b><br><i>(Ký và ghi rõ họ tên)</i></div></div>
            <p>C. Ý kiến của giáo viên chủ nhiệm lớp: ............................................................................</p><hr>
            <center>Ngày … / … / …<br><b>Giáo viên chủ nhiệm</b><br><i>(Ký và ghi rõ họ tên)</i></center></section>`;
        document.body.append(paper);
        window.addEventListener('afterprint',()=>paper.remove(),{once:true});
        window.print();
    };
}

export async function renderNews(root) {
    root.innerHTML = `<section class="hero-blue"><div class="hero-meta">Trường Đại học Sư phạm · Đại học Đà Nẵng</div><h1 class="hero-title">Tin tức UED</h1></section>
        <div class="card stack"><div class="row">
        <a class="btn btn-soft" target="_blank" rel="noopener" href="https://ued.udn.vn/">Trang trường ↗</a>
        <a class="btn btn-soft" target="_blank" rel="noopener" href="https://ued.udn.vn/about/phong-chuc-nang/phong-chuc-cong-tac-sinh-vien/">Phòng CTSV ↗</a>
        ${[['ueddn','UED'],['CTSV.UED','CTSV']].map(([id,name])=>`<a target="_blank" rel="noopener" class="btn btn-outline" href="https://www.facebook.com/${id}">Facebook ${name} ↗</a>`).join('')}</div>
        <div class="row"><button class="btn btn-outline" id="reload">Tải lại</button><span id="newsState" role="status"></span></div>
        <div class="form-grid"><input class="input" type="search" placeholder="Tìm học bổng, lịch thi, học phí…" id="newsQuery"><select id="category" class="select"></select></div></div>
        <section id="articles" class="stack" style="margin-top:16px"></section>`;
    const box = root.querySelector('#articles'), status = root.querySelector('#newsState');
    const q = root.querySelector('#newsQuery'), category = root.querySelector('#category');
    let posts = [];
    const fold = s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('đ','d');
    function paint(){
        const visible = posts.filter(p=>(!category.value || category.value===p.category_label || (category.value==='ctsv' && p.student_affairs)) &&
            fold(p.title+' '+p.excerpt).includes(fold(q.value)));
        box.innerHTML=visible.map(p=>`<article class="card stack">
            <div class="small muted">${esc(p.date)} · ${esc(p.category_label)}</div>
            <strong>${esc(p.title)}</strong><div class="small">${esc(p.excerpt)}</div>
            <a href="${esc(p.url)}" target="_blank" rel="noopener">Đọc toàn văn và tệp đính kèm ↗</a></article>`).join('') || '<p>Chưa có tin phù hợp.</p>';
    }
    q.oninput=category.onchange=paint;
    async function load(){
        status.textContent='Đang tải tin…';
        let board;
        try {
            const res = await fetch('/api/news',{signal:AbortSignal.timeout(25000)});
            board=await res.json();
            if(!res.ok || !board.posts?.length) throw Error();
            if(!board.stale) await putItem('app_settings',{settingId:'news-cache',posts:board.posts},true);
            status.textContent=board.stale?'Bản lưu trên máy chủ':'Nguồn ued.udn.vn';
        } catch {
            board=await getById('app_settings','news-cache');
            status.textContent=board?'Đang xem bản lưu trên máy':'Không tải được tin. Mở trực tiếp nguồn ở trên.';
        }
        posts=(board?.posts||[]).filter(p=>/^https:\/\/(?:[\w-]+\.)*ued\.udn\.vn\//i.test(p.url));
        category.innerHTML='<option value="">Tất cả chủ đề</option><option value="ctsv">Tin liên quan CTSV</option>'+[...new Set(posts.map(p=>p.category_label))].map(c=>`<option>${esc(c)}</option>`).join('');
        paint();
    }
    root.querySelector('#reload').onclick=load;
    await load();
}
