# 🌐 PULSE — Live News Intelligence

PULSE is a beautifully designed, real-time news intelligence dashboard built for speed, aesthetics, and artificial intelligence. Fetching entirely live, 100% genuine headlines using the GNews API, it pairs a modern web interface with **Pulse AI**—a built-in conversational assistant powered by **Groq** and **Llama 3** that knows exactly what news is loaded on your screen.

## ✨ Features

- **Live News Feeds**: Fetches real-time, global breaking news categorized by India, Technology, Social Media, and Global Affairs. Max 10 articles per fetch to ensure highly curated, non-bloated feeds.
- **Pulse AI Assistant**: A custom-designed, floating chat drawer with an animated glow and responsive UI. The assistant automatically reads the current active news on your screen and summarizes it, answers questions, or provides global context instantly utilizing Groq's high-speed Llama 3 API.
- **Lightning Fast**: Built on Vanilla HTML/CSS/JS intentionally with no heavy frontend frameworks to bog down performance. The backend is an ultra-light Python `http.server` running locally.
- **Premium Aesthetics**: Features a meticulous design with dynamic glowing cards, gradient text, ambient glassmorphism effects, and an infinitely scrolling live news ticker.

## 🚀 Getting Started

### Prerequisites
You only need Python 3 installed on your machine.

### 1. Set Up Environment Variables
Create a file named `.env` in the root folder. You'll need free API keys from Groq and GNews.
```ini
GROQ_API_KEY=your_groq_api_key_here
GNEWS_API_KEY=your_gnews_api_key_here
PORT=8080
```
> Get your free Groq key at: [console.groq.com](https://console.groq.com)
> Get your free GNews key at: [gnews.io](https://gnews.io)

### 2. Run the Server
Simply run the included Python server script. There are no `pip install` dependencies required as it exclusively uses the Python Standard Library (`http.client`, `json`, `ssl`, etc).
```bash
python server.py
```

### 3. Open the Dashboard
Navigate to your local server in any modern web browser:
```text
http://localhost:8080
```

## 🛠️ Tech Stack
- **Frontend**: Vanilla HTML5, CSS3 (Custom Properties, Flexbox, Gradients, Blur Filters), Vanilla ES6 JavaScript.
- **Backend**: Python 3 standard library (`http.server` for routing, `urllib` & `ssl` for secure API handling).
- **AI Engine**: Llama-3 (8B) via Groq API.
- **News Engine**: GNews REST API (`/v4/search`).

---
*Built for production-ready news aggregation.*
