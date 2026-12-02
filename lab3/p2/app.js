const express = require('express');
const path = require('path');
const app = express();

const posts = [
  { id: 1, title: 'Getting Started with Node.js', body: 'Node.js lets you run JavaScript on the server.' },
  { id: 2, title: 'Understanding Express Middleware', body: 'Middleware functions run between request and response.' },
  { id: 3, title: 'AJAX with jQuery', body: 'Fetch data without reloading the page.' },
  { id: 4, title: 'Sessions and Cookies Explained', body: 'How servers remember users between requests.' },
  { id: 5, title: 'REST API Design Basics', body: 'Use HTTP verbs and resource URLs consistently.' },
  { id: 6, title: 'Node.js Event Loop', body: 'Non-blocking I/O powered by the event loop.' }
];

app.use(express.static(path.join(__dirname, 'public')));
app.get('/jquery.js', (req, res) =>
  res.sendFile(path.join(__dirname, '..', 'node_modules/jquery/dist/jquery.min.js')));
app.get('/api/posts', (req, res) => res.json(posts));

app.listen(3002, () => console.log('Problem 2 running on http://localhost:3002'));
