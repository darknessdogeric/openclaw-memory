import os, sys, json, time, uuid, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from email.parser import BytesParser
from email.policy import default as default_policy

HOST = "127.0.0.1"
PORT = int(os.environ.get("LOCAL_ASR_PORT", "8078"))
MODEL_NAME = os.environ.get("LOCAL_ASR_MODEL", "small")
LOG = os.environ.get("LOCAL_ASR_LOG", "D:/B166ER-openclaw/workspace/toolbox/_local_asr.log")
TERMS_FILE = os.environ.get("LOCAL_ASR_TERMS", "D:/B166ER-openclaw/workspace/toolbox/local_asr_terms.txt")
MAX_SEC = int(os.environ.get("LOCAL_ASR_MAX_SEC", "1800"))
LANG = os.environ.get("LOCAL_ASR_LANG", "zh")
CHUNK_SEC = int(os.environ.get("LOCAL_ASR_CHUNK_SEC", "180"))
WORKERS = int(os.environ.get("LOCAL_ASR_WORKERS", "4"))
_model = None
_model_lock = threading.Lock()
CRLF_BYTES = bytes([13, 10])
MAGIC = [(bytes([0x1a, 0x45, 0xdf, 0xa3]), 2), (b"ID3", 2), (b"RIFF", 2), (b"OggS", 2), (b"fLaC", 2)]
TERMS = ""

def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S") + " " + str(msg)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + chr(10))
    except Exception as e:
        try:
            sys.stderr.write("[local_asr] log write failed: " + repr(e) + chr(10))
            sys.stderr.flush()
        except Exception:
            pass

def load_terms():
    global TERMS
    try:
        with open(TERMS_FILE, encoding="utf-8") as f:
            TERMS = f.read().strip()
    except Exception:
        TERMS = ""

def get_model():
    global _model
    with _model_lock:
        if _model is None:
            from faster_whisper import WhisperModel
            t = time.time()
            cores = os.cpu_count() or 4
            ct = max(2, cores // max(1, WORKERS))
            _model = WhisperModel(MODEL_NAME, device=os.environ.get("LOCAL_ASR_DEVICE", "cpu"), compute_type=os.environ.get("LOCAL_ASR_COMPUTE", "int8"), cpu_threads=ct)
            log("model loaded " + MODEL_NAME + " in " + str(round(time.time() - t, 1)) + "s (cpu_threads=" + str(ct) + ")")
    return _model

def warmup():
    try:
        t = time.time()
        get_model()
        log("warmup done in " + str(round(time.time() - t, 1)) + "s")
    except Exception as e:
        log("warmup failed " + repr(e))

def strip_leading_crlf(data):
    if data.startswith(CRLF_BYTES):
        for magic, skip in MAGIC:
            if data[skip:skip + len(magic)] == magic:
                return data[skip:], True
    return data, False

def parse_multipart(body, ctype):
    head = b"Content-Type: " + ctype.encode("utf-8") + bytes([13, 10, 13, 10])
    msg = BytesParser(policy=default_policy).parsebytes(head + body)
    fields = {}
    files = []
    if msg.is_multipart():
        for part in msg.get_payload():
            name = part.get_param("name", header="content-disposition")
            filename = part.get_filename()
            payload = part.get_payload(decode=True)
            if filename:
                files.append((name, filename, payload or b"", part.get_content_type()))
            else:
                fields[name] = (payload or b"").decode("utf-8", "replace")
    return fields, files

def _transcribe_array(m, audio, lang, ip, offset):
    segs, info = m.transcribe(audio, language=lang, vad_filter=True, beam_size=1, initial_prompt=ip)
    items = []
    for s in segs:
        items.append({"start": round(s.start + offset, 2), "end": round(s.end + offset, 2), "text": s.text,
                      "avg_logprob": round(getattr(s, "avg_logprob", 0.0), 3),
                      "no_speech_prob": round(getattr(s, "no_speech_prob", 0.0), 3)})
    return items

def run_transcribe(path, lang, prompt):
    ip = (prompt + chr(10) + TERMS).strip() if TERMS else (prompt or None)
    from faster_whisper import decode_audio
    m = get_model()
    audio = decode_audio(path, sampling_rate=16000)
    total = len(audio) / 16000.0
    if total <= CHUNK_SEC or WORKERS <= 1:
        items = _transcribe_array(m, audio, lang, ip, 0.0)
        return {"segments": items, "text": "".join(i["text"] for i in items).strip(), "lang": lang, "mode": "single", "total": round(total, 1)}
    step = int(CHUNK_SEC * 16000)
    chunks = [audio[i:i + step] for i in range(0, len(audio), step)]
    offsets = [i / 16000.0 for i in range(0, len(audio), step)]
    log("chunked: total=" + str(round(total, 1)) + "s into " + str(len(chunks)) + " chunks, workers=" + str(WORKERS))
    out = []
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = [ex.submit(_transcribe_array, m, c, lang, ip, off) for c, off in zip(chunks, offsets)]
        for f in futs:
            out.extend(f.result())
    out.sort(key=lambda x: x["start"])
    return {"segments": out, "text": "".join(i["text"] for i in out).strip(), "lang": lang, "mode": "chunked-" + str(len(chunks)), "total": round(total, 1)}

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.endswith("/models"):
            self._json(200, {"object": "list", "data": [{"id": MODEL_NAME, "object": "model", "owned_by": "local"}]})
        elif self.path.endswith("/health"):
            self._json(200, {"ok": True, "model": MODEL_NAME, "port": PORT, "loaded": _model is not None, "maxSec": MAX_SEC, "chunkSec": CHUNK_SEC, "workers": WORKERS, "termsBytes": len(TERMS)})
        else:
            self._json(404, {"error": {"message": "not found"}})

    def do_POST(self):
        if "transcriptions" not in self.path:
            self._json(404, {"error": {"message": "not found"}})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except Exception:
            length = 0
        body = self.rfile.read(length) if length else b""
        ctype = self.headers.get("Content-Type", "application/octet-stream")
        try:
            fields, files = parse_multipart(body, ctype)
        except Exception as e:
            log("parse error " + repr(e))
            self._json(400, {"error": {"message": "bad multipart"}})
            return
        if not files:
            self._json(400, {"error": {"message": "no file field"}})
            return
        name, filename, data, mime = files[0]
        data, trimmed = strip_leading_crlf(data)
        if trimmed:
            log("trimmed leading CRLF from payload")
        suffix = os.path.splitext(filename)[1] or ".bin"
        tmp = os.path.join(tempfile.gettempdir(), "asr_" + uuid.uuid4().hex + suffix)
        with open(tmp, "wb") as f:
            f.write(data)
        lang = (fields.get("language") or "").strip()
        if lang in ("auto", ""):
            lang = LANG
        prompt = (fields.get("prompt") or "").strip()
        t0 = time.time()
        try:
            box = run_transcribe(tmp, lang, prompt)
            dur = round(time.time() - t0, 1)
            text = box.get("text", "")
            log("OK dur=" + str(dur) + "s total=" + str(box.get("total")) + "s mode=" + str(box.get("mode")) + " bytes=" + str(len(data)) + " mime=" + str(mime) + " segs=" + str(len(box.get("segments", []))) + " text=" + text[:120])
            self._json(200, {"text": text, "model": MODEL_NAME, "language": box.get("lang", lang),
                             "duration": dur, "segments": box.get("segments", []),
                             "mode": box.get("mode"), "audioSeconds": box.get("total"),
                             "elapsed": dur, "bytes": len(data)})
        except TimeoutError as e:
            log("TIMEOUT " + repr(e))
            self._json(504, {"error": {"message": str(e)}})
        except Exception as e:
            log("FAIL " + repr(e))
            self._json(500, {"error": {"message": str(e)}})
        finally:
            try:
                os.remove(tmp)
            except Exception:
                pass

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    load_terms()
    log("server start port=" + str(PORT) + " model=" + MODEL_NAME + " maxSec=" + str(MAX_SEC) + " chunkSec=" + str(CHUNK_SEC) + " workers=" + str(WORKERS) + " terms=" + str(len(TERMS)) + "B")
    threading.Thread(target=warmup, daemon=True).start()
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()