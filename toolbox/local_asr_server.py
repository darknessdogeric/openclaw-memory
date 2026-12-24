import os, sys, json, time, uuid, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from email.parser import BytesParser
from email.policy import default as default_policy

HOST = "127.0.0.1"
PORT = int(os.environ.get("LOCAL_ASR_PORT", "8078"))
MODEL_NAME = os.environ.get("LOCAL_ASR_MODEL", "small")
LOG = os.environ.get("LOCAL_ASR_LOG", "D:/B166ER-openclaw/workspace/toolbox/_local_asr.log")
_model = None

def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " " + str(msg) + chr(10))
    except Exception:
        pass

def get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        t = time.time()
        _model = WhisperModel(MODEL_NAME, device=os.environ.get("LOCAL_ASR_DEVICE", "cpu"), compute_type=os.environ.get("LOCAL_ASR_COMPUTE", "int8"))
        log("model loaded " + MODEL_NAME + " in " + str(round(time.time() - t, 1)) + "s")
    return _model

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
            self._json(200, {"ok": True, "model": MODEL_NAME, "port": PORT})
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
        suffix = os.path.splitext(filename)[1] or ".bin"
        tmp = os.path.join(tempfile.gettempdir(), "asr_" + uuid.uuid4().hex + suffix)
        with open(tmp, "wb") as f:
            f.write(data)
        lang = (fields.get("language") or "").strip()
        if lang in ("auto", ""):
            lang = os.environ.get("LOCAL_ASR_LANG", "zh")
        prompt = (fields.get("prompt") or "").strip()
        t0 = time.time()
        try:
            m = get_model()
            segs, info = m.transcribe(tmp, language=lang, vad_filter=True, beam_size=1, initial_prompt=prompt or None)
            text = "".join(s.text for s in segs).strip()
            dur = round(time.time() - t0, 1)
            log("OK dur=" + str(dur) + "s bytes=" + str(len(data)) + " mime=" + str(mime) + " text=" + text[:150])
            self._json(200, {"text": text, "model": MODEL_NAME, "language": lang, "duration": dur})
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
    log("server start port=" + str(PORT) + " model=" + MODEL_NAME)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()