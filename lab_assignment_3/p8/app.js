const express = require('express');
const app = express();
app.use(express.urlencoded({ extended: false }));

const form = (method, action) => `<form method="${method}" action="${action}">
  Name: <input name="name"><br>
  Email: <input name="email"><br>
  Password: <input type="password" name="password"><br>
  <button>Register</button>
</form>`;

app.get('/register-get', (req, res) => {
  res.send('<h2>Register (GET)</h2>' + form('GET', '/register-get/result'));
});

app.get('/register-get/result', (req, res) => {
  res.send('<h2>Received using GET</h2>Name: ' + req.query.name + '<br>Email: ' + req.query.email);
});

app.get('/register', (req, res) => {
  res.send('<h2>Register (POST)</h2>' + form('POST', '/register'));
});

app.post('/register', (req, res) => {
  res.send('<h2>Received using POST</h2>Name: ' + req.body.name + '<br>Email: ' + req.body.email);
});

app.listen(3008, () => console.log('Problem 8 running on http://localhost:3008'));
