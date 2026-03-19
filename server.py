#!/usr/bin/env python3
"""
PULSE News Server
─────────────────
AI   : Groq  (free) → https://console.groq.com
News : GNews (free) → https://gnews.io  (optional)

Setup: Create a .env file with GROQ_API_KEY and GNEWS_API_KEY
Run  : python server.py
Open : http://localhost:8080
"""

import http.server, http.client, json, urllib.parse, socketserver, os, ssl, sys
from datetime import datetime

# ╔══════════════════════════════════════════╗
# ║   LOAD API KEYS FROM .env FILE          ║
# ╚══════════════════════════════════════════╝

def load_env(filepath=".env"):
    """Load environment variables from a .env file."""
    if not os.path.exists(filepath):
        return
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                # Remove optional surrounding quotes
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                    value = value[1:-1]
                os.environ.setdefault(key, value)

# Load .env before reading keys
load_env()

GROQ_API_KEY  = os.environ.get("GROQ_API_KEY", "")
GNEWS_API_KEY = os.environ.get("GNEWS_API_KEY", "")
PORT          = int(os.environ.get("PORT", "8080"))

GROQ_MODEL = "llama-3.1-8b-instant"

QUERIES = {
    "india":  "India news today",
    "tech":   "technology AI India startup",
    "social": "social media Twitter Instagram Meta viral",
    "world":  "international world news today",
    "all":    "India technology world news today",
}


def groq_call(messages, system_prompt):
    """
    Call Groq using http.client directly with browser-like headers.
    This avoids the Cloudflare 1010 block that urllib triggers.
    """
    payload = json.dumps({
        "model": GROQ_MODEL,
        "max_tokens": 1024,
        "messages": [{"role": "system", "content": system_prompt}] + messages
    }).encode("utf-8")

    headers = {
        "Host":              "api.groq.com",
        "Content-Type":      "application/json",
        "Authorization":     "Bearer " + GROQ_API_KEY,
        "Accept":            "application/json",
        "User-Agent":        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language":   "en-US,en;q=0.9",
        "Accept-Encoding":   "identity",
        "Connection":        "close",
        "Content-Length":    str(len(payload)),
    }

    ctx = ssl.create_default_context()
    conn = http.client.HTTPSConnection("api.groq.com", 443, timeout=30, context=ctx)
    try:
        conn.request("POST", "/openai/v1/chat/completions", body=payload, headers=headers)
        resp = conn.getresponse()
        body = resp.read().decode("utf-8", errors="replace")
        return resp.status, body
    finally:
        conn.close()


# MIME types for static file serving
MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css":  "text/css; charset=utf-8",
    ".js":   "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png":  "image/png",
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif":  "image/gif",
    ".svg":  "image/svg+xml",
    ".ico":  "image/x-icon",
    ".webp": "image/webp",
    ".woff": "font/woff",
    ".woff2":"font/woff2",
    ".ttf":  "font/ttf",
}


class Handler(http.server.BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        try:
            msg = fmt % args
            sys.stderr.write(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
            sys.stderr.flush()
        except Exception:
            pass

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        if p.path in ('/', '/index.html'):
            self._file('index.html', 'text/html; charset=utf-8')
        elif p.path == '/api/test':
            self._test()
        elif p.path == '/api/news':
            cat = urllib.parse.parse_qs(p.query).get('category', ['all'])[0]
            self._news(cat)
        else:
            # Try to serve static files
            safe_path = p.path.lstrip('/')
            if '..' not in safe_path and os.path.isfile(safe_path):
                ext = os.path.splitext(safe_path)[1].lower()
                ct = MIME_TYPES.get(ext, 'application/octet-stream')
                self._file(safe_path, ct)
            else:
                self.send_error(404)

    def do_POST(self):
        if self.path == '/api/chat':
            self._chat()
        else:
            self.send_error(404)

    # ── static file ────────────────────────────────────────────────────
    def _file(self, name, ct):
        try:
            with open(name, 'rb') as f:
                body = f.read()
            self.send_response(200)
            self.send_header('Content-Type', ct)
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self._cors()
            self.end_headers()
            self.wfile.write(body)
        except FileNotFoundError:
            self.send_error(404)

    # ── news ───────────────────────────────────────────────────────────
    def _news(self, cat):
        articles = []

        if GNEWS_API_KEY and GNEWS_API_KEY != 'YOUR_GNEWS_API_KEY':
            try:
                q = urllib.parse.quote(QUERIES.get(cat, QUERIES['all']))
                ctx = ssl.create_default_context()
                conn = http.client.HTTPSConnection("gnews.io", 443, timeout=10, context=ctx)
                conn.request("GET",
                    f"/api/v4/search?q={q}&lang=en&country=in&max=10&apikey={GNEWS_API_KEY}",
                    headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Connection": "close"})
                resp = conn.getresponse()
                body = resp.read().decode("utf-8", errors="replace")
                conn.close()
                if resp.status == 200:
                    articles = json.loads(body).get('articles', [])
            except Exception:
                pass

        self._json({'articles': articles})

    # ── chat ───────────────────────────────────────────────────────────
    def _chat(self):
        if not GROQ_API_KEY or GROQ_API_KEY == 'YOUR_GROQ_API_KEY':
            self._json({'reply': 'Please add your Groq API key in .env file\n\nGet one free at: https://console.groq.com'})
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
            data   = json.loads(self.rfile.read(length))
            msgs   = data.get('messages', [])
            ctx    = data.get('newsContext', '')

            system = (
                "You are Pulse AI, a sharp news assistant for an Indian audience. "
                "You have today's live headlines. Be concise, use bullet points for summaries. "
                f"Today: {datetime.now().strftime('%A, %d %B %Y')}.\n\nTODAY'S HEADLINES:\n{ctx}"
            )

            status, body = groq_call(msgs[-12:], system)
            print(f'[Groq] HTTP {status}')

            if status == 200:
                reply = json.loads(body)['choices'][0]['message']['content']
                self._json({'reply': reply})
            else:
                try:
                    err = json.loads(body).get('error', {}).get('message', body[:200])
                except Exception:
                    err = body[:200]
                if status == 401:
                    err = 'Invalid API key. Get a fresh one at https://console.groq.com'
                elif status == 429:
                    err = 'Rate limit hit. Wait a moment and try again.'
                print(f'[Groq] Error: {err}')
                self._json({'reply': f'Groq error ({status}): {err}'})

        except Exception as e:
            print(f'[Chat] Exception: {e}')
            self._json({'reply': f'Server error: {e}'})

    # ── test ───────────────────────────────────────────────────────────
    def _test(self):
        if not GROQ_API_KEY or GROQ_API_KEY == 'YOUR_GROQ_API_KEY':
            self._json({'ok': False, 'msg': 'No API key set. Add GROQ_API_KEY to .env file'})
            return
        try:
            status, body = groq_call([{"role": "user", "content": "Say OK"}], "Reply with one word: OK")
            print(f'[Test] Groq status {status}')
            if status == 200:
                reply = json.loads(body)['choices'][0]['message']['content']
                self._json({'ok': True, 'msg': f'Connected! Model: {GROQ_MODEL}. Reply: {reply}'})
            else:
                self._json({'ok': False, 'msg': f'HTTP {status}: {body[:300]}'})
        except Exception as e:
            self._json({'ok': False, 'msg': str(e)})

    # ── helpers ────────────────────────────────────────────────────────
    def _json(self, obj):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin',  '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    bar = '=' * 50
    print(f'\n{bar}')
    print('  PULSE - Live News Intelligence v3')
    print(bar)
    key_status = 'SET (OK)' if (GROQ_API_KEY and GROQ_API_KEY != 'YOUR_GROQ_API_KEY') else 'NOT SET -> add to .env'
    gnews_status = 'SET (OK)' if (GNEWS_API_KEY and GNEWS_API_KEY != 'YOUR_GNEWS_API_KEY') else 'NOT SET (optional) -> add to .env'
    print(f'  Groq key:  {key_status}')
    print(f'  GNews key: {gnews_status}')
    print(f'\n  Open -> http://localhost:{PORT}')
    print(f'  Ctrl+C to stop\n{bar}\n')
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('', PORT), Handler) as s:
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            print('\n  Stopped.')
