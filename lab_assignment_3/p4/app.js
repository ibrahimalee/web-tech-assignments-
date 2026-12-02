const express = require('express');
const app = express();
app.use(express.urlencoded({ extended: false }));

const posts = [
  { id: 1, title: 'Welcome to My Blog', content: 'This is the first post on my new blog.' },
  { id: 2, title: 'Learning Express', content: 'Express makes routing in Node.js simple.' },
  { id: 3, title: 'Why I Like JavaScript', content: 'One language for the front end and the back end.' }
];

const nav = '<a href="/">Home</a> | <a href="/contact">Contact</a><hr>';

app.get('/', (req, res) => {
  let html = nav + '<h1>My Blog</h1><ul>';
  posts.forEach(p => {
    html += '<li><a href="/post/' + p.id + '">' + p.title + '</a></li>';
  });
  res.send(html + '</ul>');
});

app.get('/post/:id', (req, res) => {
  const post = posts.find(p => p.id == req.params.id);
  if (!post) {
    return res.status(404).send(nav + '<h1>Post not found</h1>');
  }
  res.send(nav + '<h1>' + post.title + '</h1><p>' + post.content + '</p>');
});

app.get('/contact', (req, res) => {
  res.send(nav + `<h1>Feedback</h1>
    <form method="POST" action="/contact">
      <p>Name: <input name="name"></p>
      <p>Email: <input name="email"></p>
      <p>Message:<br><textarea name="message"></textarea></p>
      <button>Send</button>
    </form>`);
});

app.post('/contact', (req, res) => {
  const name = req.body.name.replace(/</g, '&lt;');
  res.send(nav + '<h1>Thank you, ' + name + '!</h1><p>We received your feedback.</p>');
});

app.listen(3004, () => console.log('Problem 4 running on http://localhost:3004'));
