"""Lambda-specific request handlers, included by the ZIP builder."""
import time
from integrations import cloud_jobs
from pymongo.errors import PyMongoError

cloud_jobs.MODES.update({"auto", "grade_summary", "cpa", "transcript"})
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024


@app.errorhandler(PyMongoError)
def atlas_unavailable(exc):
    app.logger.error("Atlas request failed (%s)", type(exc).__name__)
    return jsonify(success=False, error="MongoDB unavailable"), 503


@app.route('/health')
def health():
    db.mongo().command("ping")
    return jsonify(success=True, status="ok", queue="sqs", database=db.db_status())


@app.post('/api/ocr/uploads')
@limiter.limit(os.environ.get("OCR_RATE_LIMIT", "5 per minute; 30 per hour"))
def prepare_ocr():
    return cloud_jobs.prepare(request.get_json(silent=True))


def send_image(mode):
    image = request.files.get("file_anh")
    if not image or mode not in cloud_jobs.MODES:
        return {"success": False, "error": "Ảnh hoặc chế độ không hợp lệ"}, 400
    data = image.read()
    if not data.startswith((b'\xff\xd8\xff', b'\x89PNG\r\n\x1a\n', b'RIFF', b'BM')) and data[4:8] != b'ftyp':
        return {"success": False, "error": "Định dạng ảnh không hợp lệ"}, 400
    ticket, code = cloud_jobs.prepare({"mode": mode})
    if code != 201:
        return ticket, code
    cloud_jobs.client("s3").put_object(Bucket=os.environ["OCR_BUCKET"],
                                      Key="uploads/" + ticket["id"], Body=data)
    return cloud_jobs.submit({"id": ticket["id"]})


@app.post('/api/ocr/jobs')
@ocr_limit
def ocr_job_submit():
    if request.is_json:
        return cloud_jobs.submit(request.get_json(silent=True))
    return send_image(request.form.get("mode", "computer"))


@app.get('/api/ocr/jobs/<job_id>')
def ocr_job_status(job_id):
    record = cloud_jobs.status(job_id)
    return jsonify(record), 200 if record["found"] else 404


def _dispatch_sync_ocr(mode):
    deadline = time.monotonic() + 23
    ticket, code = send_image(mode)
    if code != 202:
        return ticket, code
    delay = 0.35
    while time.monotonic() < deadline:
        time.sleep(delay)
        delay = min(1.4, delay * 1.5)
        job = cloud_jobs.status(ticket["id"])
        if job.get("status") == "done":
            return jsonify(job["result"])
        if job.get("status") == "error":
            return jsonify(success=False, error="Không đọc được ảnh OCR."), 422
    return jsonify(success=False, id=ticket["id"], error="OCR đang xử lý, hãy kiểm tra trạng thái tác vụ."), 202


@app.post('/api/scan_detail_score')
@ocr_limit
def scan_detail_score():
    return _dispatch_sync_ocr("detail")
