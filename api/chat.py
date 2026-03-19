import http.server, http.client, json, urllib.parse, os, ssl, sys
from datetime import datetime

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
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = "llama-3.1-8b-instant"

def groq_call(messages, system_prompt):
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
        "User-Agent":        "Mozilla/5.0",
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

class handler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_POST(self):
        if not GROQ_API_KEY or GROQ_API_KEY == 'YOUR_GROQ_API_KEY':
            self._reply('Please add your Groq API key in Vercel settings\n\nGet one free at: https://console.groq.com')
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
            
            if status == 200:
                reply = json.loads(body)['choices'][0]['message']['content']
                self._reply(reply)
            else:
                err = "Unknown error"
                try: err = json.loads(body).get('error', {}).get('message', body[:200])
                except: err = body[:200]
                if status == 401: err = 'Invalid API key. Get a fresh one at https://console.groq.com'
                elif status == 429: err = 'Rate limit hit. Wait a moment and try again.'
                self._reply(f'Groq error ({status}): {err}')
        except Exception as e:
            self._reply(f'Server error: {e}')

    def do_GET(self):
        self._reply('Chat endpoint is active and expecting POST requests.')

    def _reply(self, text):
        body = json.dumps({'reply': text}, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
