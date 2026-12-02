const express = require('express');
const app = express();
app.use(express.json());

let products = [
  { id: 1, name: 'Laptop', price: 999.99 },
  { id: 2, name: 'Phone', price: 599.5 },
  { id: 3, name: 'Headphones', price: 79.0 }
];
let nextId = 4;

function validate(body) {
  if (!body || typeof body.name !== 'string' || !body.name.trim()) return 'name is required';
  if (typeof body.price !== 'number' || !(body.price > 0)) return 'price must be a positive number';
  return null;
}

app.get('/products', (req, res) => res.json(products));

app.get('/products/:id', (req, res) => {
  const p = products.find(x => x.id === Number(req.params.id));
  if (!p) return res.status(404).json({ error: 'Product not found' });
  res.json(p);
});

app.post('/products', (req, res) => {
  const err = validate(req.body);
  if (err) return res.status(400).json({ error: err });
  const p = { id: nextId++, name: req.body.name.trim(), price: req.body.price };
  products.push(p);
  res.status(201).json(p);
});

app.put('/products/:id', (req, res) => {
  const p = products.find(x => x.id === Number(req.params.id));
  if (!p) return res.status(404).json({ error: 'Product not found' });
  const err = validate(req.body);
  if (err) return res.status(400).json({ error: err });
  p.name = req.body.name.trim();
  p.price = req.body.price;
  res.json(p);
});

app.delete('/products/:id', (req, res) => {
  const i = products.findIndex(x => x.id === Number(req.params.id));
  if (i === -1) return res.status(404).json({ error: 'Product not found' });
  const [removed] = products.splice(i, 1);
  res.json({ message: 'Deleted', product: removed });
});

app.listen(3005, () => console.log('Problem 5 running on http://localhost:3005'));
