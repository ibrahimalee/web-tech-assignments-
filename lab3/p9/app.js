const express = require('express');
const session = require('express-session');
const app = express();

app.use(express.json());
app.use(express.urlencoded({ extended: false }));
app.use(session({ secret: 'lab3-demo-secret', resave: false, saveUninitialized: true }));

// Make sure the cart array exists for every session
app.use((req, res, next) => { req.session.cart = req.session.cart || []; next(); });

app.post('/cart/add', (req, res) => {
  const item = req.body.item;
  if (!item) return res.status(400).json({ error: 'item is required' });
  req.session.cart.push(item);
  res.json({ message: 'Item added', cart: req.session.cart });
});

app.get('/cart', (req, res) => res.json({ cart: req.session.cart }));

app.post('/cart/clear', (req, res) => {
  req.session.cart = [];
  res.json({ message: 'Cart cleared', cart: req.session.cart });
});

// Destroys the whole session; the next request starts with a brand-new empty cart
app.post('/logout', (req, res) => {
  req.session.destroy(err => {
    if (err) return res.status(500).json({ error: 'Could not destroy session' });
    res.clearCookie('connect.sid');
    res.json({ message: 'Session destroyed' });
  });
});

app.listen(3009, () => console.log('Problem 9 running on http://localhost:3009'));
