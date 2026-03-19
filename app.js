/* ════════════════════════════════════════════════════
   PULSE — AI News Command Center
   Production JavaScript
   ════════════════════════════════════════════════════ */

// ── STATE ──────────────────────────────────────────
let activeCat = 'india';
let newsStore = [];
let chatHistory = [];
let isBusy = false;
let chatOpen = false;

// ── CATEGORY META ──────────────────────────────────
const CAT_META = {
  india:    { lbl:'India',    cls:'c-india',  tag:'tag-india',  icon:'🇮🇳' },
  tech:     { lbl:'Tech',     cls:'c-tech',   tag:'tag-tech',   icon:'⚡' },
  social:   { lbl:'Social',   cls:'c-social', tag:'tag-social', icon:'📱' },
  world:    { lbl:'World',    cls:'c-world',  tag:'tag-world',  icon:'🌐' },
  politics: { lbl:'Politics', cls:'c-india',  tag:'tag-india',  icon:'🏛️' },
};

const PAGE_HEADERS = {
  india:  { title:'🇮🇳 India — Breaking Now',    desc:'Live coverage of India\'s economy, politics, sports, technology, and culture — powered by AI intelligence.' },
  tech:   { title:'⚡ Tech & Innovation',         desc:'Latest from AI, startups, gadgets, space tech, and the digital world — curated for the forward thinker.' },
  social: { title:'📱 Social Media Pulse',    desc:'What\'s trending across Instagram, X, YouTube, WhatsApp, and Threads — the stories shaping digital culture.' },
  world:  { title:'🌐 Global Affairs',         desc:'Breaking developments from across the world — geopolitics, economy, climate, defence, and diplomacy.' },
  all:    { title:'📰 All Stories — Full Feed', desc:'Every story in one place. India, tech, social, and world news streaming live into your command center.' },
};

// ── UTILITIES ──────────────────────────────────────
function esc(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function reltime(s) {
  if (!s) return 'Now';
  const m = (Date.now() - new Date(s)) / 60000;
  if (m < 1)    return 'Just now';
  if (m < 60)   return `${Math.floor(m)}m ago`;
  if (m < 1440) return `${Math.floor(m / 60)}h ago`;
  return `${Math.floor(m / 1440)}d ago`;
}

function fmt(t) {
  return t
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>');
}

function guesscat(title = '', desc = '') {
  const t = (title + ' ' + desc).toLowerCase();
  if (/twitter|instagram|tiktok|youtube|reddit|social media|viral|reels|snap|whatsapp|threads|linkedin/.test(t)) return 'social';
  if (/\bai\b|openai|chatgpt|llm|tech|apple|google|microsoft|\bmeta\b|startup|gadget|software|robot|chip|nvidia|amd|quantum|spacex|isro satellite/.test(t)) return 'tech';
  if (/trump|ukraine|russia|china|nato|war|election|iran|pakistan|europe|us federal|white house|japan|brazil|saudi|australia|france|uk /.test(t)) return 'world';
  return 'india';
}

// ── HEADER UPDATE ──────────────────────────────────
function updateHeader(cat) {
  const h = PAGE_HEADERS[cat] || PAGE_HEADERS.all;
  document.getElementById('hero-title').innerHTML = h.title.replace(/([\u2700-\u27BF]|[\uE000-\uF8FF]|\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|[\u2011-\u26FF]|\uD83E[\uDD10-\uDDFF])/g, '<span class="emoji">$1</span>');
  document.getElementById('hero-desc').textContent = h.desc;
}

// ── NEWS LOADING ───────────────────────────────────
async function loadNews(cat) {
  activeCat = cat;
  updateHeader(cat);
  showSkeleton();

  const btn = document.getElementById('refresh-btn');
  btn.classList.add('spinning');
  btn.disabled = true;

  try {
    const r = await fetch(`/api/news?category=${cat}`);
    const d = await r.json();
    newsStore = (d.articles || []).map(a => ({ ...a, _cat: guesscat(a.title, a.description || '') }));
    renderCards(newsStore);
    updateTicker(newsStore);
    document.getElementById('stat-count').textContent = newsStore.length;
    document.getElementById('stat-time').textContent = new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
    // Update chat context counter
    const ctxEl = document.getElementById('chat-ctx-count');
    if (ctxEl) ctxEl.textContent = newsStore.length;
  } catch (e) {
    document.getElementById('news-feed').innerHTML =
      `<div class="empty-state"><span class="empty-icon">📡</span>
       Server not reachable.<br>Run: <code>python server.py</code><br>
       Then open http://localhost:8080</div>`;
  }

  btn.classList.remove('spinning');
  btn.disabled = false;
}

function renderCards(arts) {
  const feed = document.getElementById('news-feed');
  if (!arts.length) {
    feed.innerHTML = '<div class="empty-state"><span class="empty-icon">🗞️</span>No articles loaded.</div>';
    return;
  }
  feed.innerHTML = `<div class="news-grid">${arts.map(cardHTML).join('')}</div>`;
}

function cardHTML(a, i) {
  const m = CAT_META[a._cat] || CAT_META.india;
  const t = reltime(a.publishedAt);
  const src = (a.source?.name || a.source || '').slice(0, 30);
  return `
  <article class="card ${m.cls}" style="animation-delay:${i * 0.04}s">
    <div class="card-head">
      <span class="card-tag ${m.tag}">${m.icon} ${m.lbl}</span>
      <span class="card-time">${t}</span>
      <span class="card-src">${esc(src)}</span>
    </div>
    <h3 class="card-title">${esc(a.title)}</h3>
    ${a.description ? `<p class="card-desc">${esc(a.description)}</p>` : ''}
    ${a.url && a.url !== '#' ? `<a class="card-link" href="${a.url}" target="_blank" rel="noopener">Read full story →</a>` : ''}
  </article>`;
}

function showSkeleton() {
  document.getElementById('news-feed').innerHTML = `
    <div class="skel-grid">
      ${Array.from({ length: 6 }, (_, i) => `
      <div class="skel-card" style="animation-delay:${i * .05}s">
        <div style="display:flex;gap:8px;margin-bottom:14px">
          <div class="skel-bar" style="width:75px;height:20px;border-radius:6px"></div>
          <div class="skel-bar" style="width:50px;height:20px;border-radius:6px;margin-left:auto"></div>
        </div>
        <div class="skel-bar" style="width:${72 + Math.random() * 22}%;height:20px;margin-bottom:10px;border-radius:5px"></div>
        <div class="skel-bar" style="width:100%;height:14px;margin-bottom:6px;border-radius:4px"></div>
        <div class="skel-bar" style="width:${55 + Math.random() * 35}%;height:14px;border-radius:4px"></div>
      </div>`).join('')}
    </div>`;
}

function updateTicker(arts) {
  const items = arts.slice(0, 12).map(a => {
    const m = CAT_META[a._cat] || CAT_META.india;
    return `<span class="tick-item"><span class="tick-dot">●</span> <strong>${m.icon} ${esc(a.title)}</strong></span>`;
  }).join('');
  document.getElementById('ticker').innerHTML = items + items;
}

// ── CATEGORY SWITCH ────────────────────────────────
function switchCat(cat, el) {
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  el.classList.add('active');
  loadNews(cat);
}

// ── CHAT TOGGLE ────────────────────────────────────
function toggleChat() {
  chatOpen = !chatOpen;
  const drawer = document.getElementById('chat-drawer');
  const backdrop = document.getElementById('chat-backdrop');
  const fab = document.getElementById('chat-fab');

  if (chatOpen) {
    drawer.classList.add('open');
    backdrop.classList.add('open');
    fab.classList.add('hidden');
    fab.classList.add('no-dot');
    setTimeout(() => document.getElementById('chat-input').focus(), 350);
  } else {
    drawer.classList.remove('open');
    backdrop.classList.remove('open');
    fab.classList.remove('hidden');
  }
}

document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && chatOpen) toggleChat();
});

// ── CHAT FUNCTIONS ─────────────────────────────────
function quickAsk(txt) {
  if (!chatOpen) toggleChat();
  setTimeout(() => {
    document.getElementById('chat-input').value = txt;
    sendChat();
  }, chatOpen ? 0 : 400);
}

function chatKeyDown(e) {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChat(); }
}

function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 110) + 'px';
}

async function sendChat() {
  const inp = document.getElementById('chat-input');
  const txt = inp.value.trim();
  if (!txt || isBusy) return;
  isBusy = true;
  inp.value = '';
  inp.style.height = 'auto';
  document.getElementById('chat-send-btn').disabled = true;

  appendMessage('user', txt);
  chatHistory.push({ role: 'user', content: txt });

  const typingEl = appendTyping();
  scrollMessages();

  try {
    const ctx = newsStore
      .map(n => `[${(n._cat || 'india').toUpperCase()}] ${n.title}: ${n.description || ''}`)
      .join('\n\n');

    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: chatHistory.slice(-14), newsContext: ctx })
    });
    const data = await res.json();
    const reply = data.reply || '⚠️ No response received.';
    chatHistory.push({ role: 'assistant', content: reply });
    typingEl.remove();
    appendMessage('bot', reply);
  } catch (e) {
    typingEl.remove();
    appendMessage('bot', '⚠️ Server not reachable. Make sure <code>python server.py</code> is running.');
  }

  isBusy = false;
  document.getElementById('chat-send-btn').disabled = false;
  scrollMessages();
}

function appendMessage(role, text) {
  const el = document.getElementById('chat-messages');
  const ts = new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.innerHTML = `<div class="msg-bubble">${fmt(text)}</div><div class="msg-time">${ts}</div>`;
  el.appendChild(div);
  scrollMessages();
  return div;
}

function appendTyping() {
  const el = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = 'msg bot';
  div.innerHTML = `<div class="msg-bubble"><div class="typing"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div></div>`;
  el.appendChild(div);
  scrollMessages();
  return div;
}

function scrollMessages() {
  const el = document.getElementById('chat-messages');
  el.scrollTop = el.scrollHeight;
}

// ── BOOT ───────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  loadNews('india');
  setInterval(() => loadNews(activeCat), 600_000);
});
