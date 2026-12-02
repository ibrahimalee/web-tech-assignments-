const express = require('express');
const path = require('path');
const app = express();
const products = [];

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));
app.use('/lib', express.static(path.join(__dirname, '../node_modules/jquery/dist')));

app.post('/api/products', (req, res) => {
  const { name, price, description } = req.body;
  if (!name || !description || isNaN(price) || Number(price) <= 0) {
    return res.status(400).json({ error: 'Invalid product data' });
  }
  const product = { id: products.length + 1, name, price: Number(price), description };
  products.push(product);
  res.status(201).json({ message: 'Product uploaded', product });
});

app.listen(3001, () => console.log('Problem 1 running on http://localhost:3001'));
