const express = require('express');
const app = express();

const LIMIT = 5;          // max requests
const WINDOW_MS = 10000;  // per 10 seconds
const hits = new Map();   // ip -> array of request timestamps

function rateLimiter(req, res, next) {
  const ip = req.ip;
  const now = Date.now();
  // keep only timestamps still inside the window
  const recent = (hits.get(ip) || []).filter(t => now - t < WINDOW_MS);

  if (recent.length >= LIMIT) {
    const retry = Math.ceil((WINDOW_MS - (now - recent[0])) / 1000);
    hits.set(ip, recent);
    res.set('Retry-After', String(retry));
    return res.status(429).json({ error: '429 Too Many Requests', retryAfterSeconds: retry });
  }
  recent.push(now);
  hits.set(ip, recent);
  next();
}

// Free memory for IPs that have gone quiet
setInterval(() => {
  const now = Date.now();
  for (const [ip, times] of hits) if (!times.some(t => now - t < WINDOW_MS)) hits.delete(ip);
}, WINDOW_MS).unref();

app.get('/search', rateLimiter, (req, res) => res.json({ results: ['item A', 'item B'], term: req.query.term || null }));
app.get('/', (req, res) => res.send('Home - not rate limited'));

app.listen(3011, () => console.log('Problem 11 running on http://localhost:3011'));
