const express = require('express');
const session = require('express-session');
const app = express();

app.use(express.urlencoded({ extended: false }));
app.use(session({ secret: 'cartsecret', resave: false, saveUninitialized: true }));

app.use((req, res, next) => {
  if (!req.session.cart) req.session.cart = [];
  next();
});

app.post('/cart/add', (req, res) => {
  req.session.cart.push(req.body.item);
  res.json({ message: 'Item added', cart: req.session.cart });
});

app.get('/cart', (req, res) => {
  res.json({ cart: req.session.cart });
});

app.post('/cart/clear', (req, res) => {
  req.session.cart = [];
  res.json({ message: 'Cart cleared', cart: req.session.cart });
});

app.post('/logout', (req, res) => {
  req.session.destroy(() => {
    res.json({ message: 'Session destroyed' });
  });
});

app.listen(3009, () => console.log('Problem 9 running on http://localhost:3009'));
