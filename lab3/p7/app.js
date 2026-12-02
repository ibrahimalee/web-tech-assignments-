const express = require('express');
const app = express();

const nav = `<nav>
  <a href="/">Home</a> |
  <a href="/about">About</a> |
  <a href="/services">Services</a>
</nav><hr>`;
const page = (title, body) =>
  `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${title}</title></head><body>${nav}<h1>${title}</h1>${body}</body></html>`;

app.get('/', (req, res) => res.send(page('Home', '<p>Welcome to our website.</p>')));
app.get('/about', (req, res) => res.send(page('About', '<p>We are a small web development company.</p>')));
app.get('/services', (req, res) =>
  res.send(page('Services', '<ul><li>Web design</li><li>Web development</li><li>Hosting</li></ul>')));

app.listen(3007, () => console.log('Problem 7 running on http://localhost:3007'));
