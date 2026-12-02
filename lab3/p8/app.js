const express = require('express');
const app = express();

// Middleware that parses URL-encoded form bodies (needed for POST)
app.use(express.urlencoded({ extended: false }));

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const show = (how, data) => `<h2>Received via ${how}</h2><ul>
<li>Name: ${esc(data.name)}</li><li>Email: ${esc(data.email)}</li></ul>`;

// ---- Version 1: GET submission (data appears in the URL / req.query) ----
app.get('/register-get', (req, res) => res.send(`<form method="GET" action="/register-get/submit">
Name: <input name="name"><br>Email: <input name="email"><br>Password: <input type="password" name="password"><br>
<button>Register</button></form>`));
app.get('/register-get/submit', (req, res) => res.send(show('GET', req.query)));

// ---- Version 2: POST submission (data is in the body / req.body) ----
app.get('/register', (req, res) => res.send(`<form method="POST" action="/register">
Name: <input name="name"><br>Email: <input name="email"><br>Password: <input type="password" name="password"><br>
<button>Register</button></form>`));
app.post('/register', (req, res) => res.send(show('POST', req.body)));

app.listen(3008, () => console.log('Problem 8 running on http://localhost:3008'));
