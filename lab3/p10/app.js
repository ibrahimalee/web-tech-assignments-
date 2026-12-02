const express = require('express');
const session = require('express-session');
const app = express();

app.use(express.json());
app.use(session({ secret: 'lab3-demo-secret', resave: false, saveUninitialized: false }));

// Simple demo login: role is 'admin' or 'guest'
app.post('/login', (req, res) => {
  const { username, role } = req.body;
  if (!username || !['admin', 'guest'].includes(role))
    return res.status(400).json({ error: "username and role ('admin' or 'guest') are required" });
  req.session.user = { username, role };
  res.json({ message: 'Logged in', user: req.session.user });
});

app.post('/logout', (req, res) => req.session.destroy(() => res.json({ message: 'Logged out' })));

function requireAdmin(req, res, next) {
  if (!req.session.user) return res.status(401).json({ error: '401 Unauthorized - please log in' });
  if (req.session.user.role !== 'admin') return res.status(403).json({ error: '403 Forbidden - admins only' });
  next();
}

app.get('/admin/reports', requireAdmin, (req, res) =>
  res.json({ reports: ['Sales Q1', 'Sales Q2', 'User growth'], viewedBy: req.session.user.username }));

app.listen(3010, () => console.log('Problem 10 running on http://localhost:3010'));
