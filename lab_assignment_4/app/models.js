const mongoose = require('mongoose');

const Product = mongoose.model('Product', new mongoose.Schema({
  name: { type: String, required: true, trim: true },
  price: { type: Number, required: true, min: [0, 'Price cannot be negative'] },
  category: { type: String, required: true },
  stock: { type: Number, default: 0, min: [0, 'Stock cannot be negative'] }
}));

const Order = mongoose.model('Order', new mongoose.Schema({
  product: { type: mongoose.Schema.Types.ObjectId, ref: 'Product', required: true },
  quantity: { type: Number, default: 1, min: 1 }
}));

const User = mongoose.model('User', new mongoose.Schema({
  username: { type: String, required: true, unique: true },
  password: { type: String, required: true },
  role: { type: String, enum: ['admin', 'staff'], default: 'staff' }
}));

module.exports = { Product, Order, User };
