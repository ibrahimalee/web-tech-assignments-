const express = require('express');
const app = express();

const requests = {};

function rateLimiter(req, res, next) {
  const ip = req.ip;
  const now = Date.now();
  const recent = (requests[ip] || []).filter(time => now - time < 10000);

  if (recent.length >= 5) {
    requests[ip] = recent;
    return res.status(429).json({ error: '429 Too Many Requests' });
  }

  recent.push(now);
  requests[ip] = recent;
  next();
}

app.get('/search', rateLimiter, (req, res) => {
  res.json({ results: ['item A', 'item B'] });
});

app.get('/', (req, res) => {
  res.send('Home page - no limit here');
});

app.listen(3011, () => console.log('Problem 11 running on http://localhost:3011'));
