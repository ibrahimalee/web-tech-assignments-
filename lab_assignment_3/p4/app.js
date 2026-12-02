const express = require('express');
const app = express();
app.use(express.urlencoded({ extended: false }));

const posts = [
  { id: 1, title: 'Welcome to My Blog', content: 'This is the first post on my new blog.' },
  { id: 2, title: 'Learning Express', content: 'Express makes routing in Node.js simple.' },
  { id: 3, title: 'Why I Like JavaScript', content: 'One language for the front end and the back end.' }
];

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const layout = (title, body) => `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(title)}</title></head>
<body><nav><a href="/">Home</a> | <a href="/contact">Contact</a></nav><hr>${body}</body></html>`;

app.get('/', (req, res) => {
  const list = posts.map(p => `<li><a href="/post/${p.id}">${esc(p.title)}</a></li>`).join('');
  res.send(layout('My Blog', `<h1>My Blog</h1><ul>${list}</ul>`));
});

app.get('/post/:id', (req, res) => {
  const post = posts.find(p => p.id === Number(req.params.id));
  if (!post) return res.status(404).send(layout('Not found', '<h1>404 - Post not found</h1>'));
  res.send(layout(post.title, `<h1>${esc(post.title)}</h1><p>${esc(post.content)}</p><a href="/">Back</a>`));
});

app.get('/contact', (req, res) => {
  res.send(layout('Contact', `<h1>Feedback</h1>
<form method="POST" action="/contact">
  <p><label>Name: <input name="name"></label></p>
  <p><label>Email: <input type="email" name="email"></label></p>
  <p><label>Message:<br><textarea name="message"></textarea></label></p>
  <button type="submit">Send</button>
</form>`));
});

app.post('/contact', (req, res) => {
  res.send(layout('Thanks', `<h1>Thank you, ${esc(req.body.name)}!</h1><p>We received your feedback.</p>`));
});

app.listen(3004, () => console.log('Problem 4 running on http://localhost:3004'));
