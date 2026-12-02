const express = require('express');
const app = express();

const products = [
  { id: 1, name: 'Laptop', category: 'electronics' },
  { id: 2, name: 'Phone', category: 'electronics' },
  { id: 3, name: 'Desk Lamp', category: 'home' },
  { id: 4, name: 'Office Chair', category: 'furniture' },
  { id: 5, name: 'Desk', category: 'furniture' }
];

// GET /search?term=desk&category=furniture  (both parameters optional)
app.get('/search', (req, res) => {
  const term = (req.query.term || '').toLowerCase();
  const category = (req.query.category || '').toLowerCase();

  const results = products.filter(p =>
    p.name.toLowerCase().includes(term) &&
    (!category || p.category === category));

  if (results.length === 0) {
    return res.status(404).json({ message: 'No products found', results: [] });
  }
  res.json({ count: results.length, results });
});

app.listen(3006, () => console.log('Problem 6 running on http://localhost:3006'));
