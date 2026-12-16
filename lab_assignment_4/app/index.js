/*
 * Why version the URI (/api/v1/...)?
 * Clients such as the club's scoring app depend on the exact shape of the
 * responses. If we later change that shape (for example a product's price
 * becomes an object with currency), changing the same URL would break every
 * existing client. With /api/v1 kept as it is and the new shape served from
 * /api/v2, old clients keep working and new clients can move when ready.
 */
const express = require('express');
const mongoose = require('mongoose');

const app = express();
app.use(express.json());

app.use('/api/v1/products', require('./routes/products'));
app.use('/api/v1/auth', require('./routes/auth'));
app.use('/api/v1/orders', require('./routes/orders'));

mongoose.connect(require('./db')).then(() => {
  app.listen(3000, () => console.log('Server running on http://localhost:3000'));
});
