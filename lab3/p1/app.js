const express = require('express');
const path = require('path');
const app = express();
const products = [];

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));
app.get('/jquery.js', (req, res) =>
  res.sendFile(path.join(__dirname, '..', 'node_modules/jquery/dist/jquery.min.js')));

// Server-side validation (never trust the client alone)
app.post('/api/products', (req, res) => {
  const { name, price, description } = req.body;
  const errors = [];
  if (!name || !String(name).trim()) errors.push('Name is required');
  if (!description || !String(description).trim()) errors.push('Description is required');
  if (price === undefined || price === '' || isNaN(price) || Number(price) <= 0)
    errors.push('Price must be a positive number');
  if (errors.length) return res.status(400).json({ errors });
  const product = { id: products.length + 1, name: name.trim(), price: Number(price), description: description.trim() };
  products.push(product);
  res.status(201).json({ message: 'Product uploaded', product });
});

app.listen(3001, () => console.log('Problem 1 running on http://localhost:3001'));
