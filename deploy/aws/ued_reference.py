"""Run from project root with openpyxl and pymupdf. Only provisional data.
Review any upstream changes and verify dates before deploying to S3.
"""
from pathlib import Path
from urllib.request import urlopen
from tempfile import TemporaryDirectory
import pymupdf
import os
out=Path("static").resolve()
with TemporaryDirectory() as tmp:
    os.chdir(tmp)
    for name, url in [
        ("tkb.xlsx","https://ued.udn.vn/wp-content/uploads/2026/07/TKB-du-kien-HK-Thu-26-27.xlsx"),
        ("room.pdf","https://ttth.ued.udn.vn/vi/news/tin-hoat-dong/thong-bao-danh-sach-thi-va-lich-thi-chinh-thuc-ky-thi-cap-chung-chi-udcnttcb-khoa-thi-ngay-23-02-2025-153.html?download=1&id=3")
    ]:
        with urlopen(url,timeout=60) as source:
            Path(name).write_bytes(source.read())
    with pymupdf.open("room.pdf") as doc:
        assert len(doc)==1 and "NHÀ C3" in doc[0].get_text()
        doc[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(str(out/"ued-rooms.png"))
    import openpyxl,json,re,collections
    s=openpyxl.load_workbook("tkb.xlsx",read_only=True,data_only=True).active
    rows=[]
    for r in s.iter_rows(min_row=9,values_only=True):
        _,code,name,g,tc,gv,cls,_,room,day,shift,start,count=[str(x).strip() if x is not None else "" for x in r]
        if not code.isdigit() or len(code)>8 or not name or not g:continue
        rows.append([code.zfill(8),name,g,tc,gv,cls,room,day,shift,start,count])
    assert len(rows)>900
    print(len(rows),len(set(x[0] for x in rows)),len(set(x[6] for x in rows if x[6])),len(set(x[4] for x in rows if x[4])),collections.Counter(x[7] for x in rows))
    print([x for x in rows if x[0]=="31621056"][:2])
    json.dump(rows,open(out/"ued-thu-2026.json","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
    os.chdir(out.parent)
