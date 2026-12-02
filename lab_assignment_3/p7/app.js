const express = require('express');
const app = express();

const menu = '<a href="/">Home</a> | <a href="/about">About</a> | <a href="/services">Services</a><hr>';

app.get('/', (req, res) => {
  res.send(menu + '<h1>Home</h1><p>Welcome to our website.</p>');
});

app.get('/about', (req, res) => {
  res.send(menu + '<h1>About</h1><p>We are a small web development company.</p>');
});

app.get('/services', (req, res) => {
  res.send(menu + '<h1>Services</h1><ul><li>Web design</li><li>Web development</li><li>Hosting</li></ul>');
});

app.listen(3007, () => console.log('Problem 7 running on http://localhost:3007'));
