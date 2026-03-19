import http.server, http.client, json, urllib.parse, os, ssl, sys
from datetime import datetime

# Load env variables (only needed locally, Vercel handles its own)
def load_env(filepath=".env"):
    if not os.path.exists(filepath): return
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.strip().startswith("#"): continue
            if "=" in line:
                key, _, value = line.partition("=")
                key, value = key.strip(), value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                    value = value[1:-1]
                os.environ.setdefault(key, value)

load_env()
GNEWS_API_KEY = os.environ.get("GNEWS_API_KEY", "")

QUERIES = {
    "india":  "India news today",
    "tech":   "technology AI India startup",
    "social": "social media Twitter Instagram Meta viral",
    "world":  "international world news today",
    "all":    "India technology world news today",
}

class handler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        cat = urllib.parse.parse_qs(p.query).get('category', ['all'])[0]
        
        articles = []
        if GNEWS_API_KEY and GNEWS_API_KEY != 'YOUR_GNEWS_API_KEY':
            try:
                q = urllib.parse.quote(QUERIES.get(cat, QUERIES['all']))
                ctx = ssl.create_default_context()
                conn = http.client.HTTPSConnection("gnews.io", 443, timeout=10, context=ctx)
                conn.request("GET", f"/api/v4/search?q={q}&lang=en&country=in&max=10&apikey={GNEWS_API_KEY}",
                             headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Connection": "close"})
                resp = conn.getresponse()
                body = resp.read().decode("utf-8", errors="replace")
                conn.close()
                if resp.status == 200:
                    articles = json.loads(body).get('articles', [])
            except Exception as e:
                pass

        body = json.dumps({'articles': articles}, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
