const mongoose = require('mongoose');
const { Product } = require('./models');

const products = [
  { name: 'Butterfly Timo Boll ALC Blade', price: 28000, category: 'blade', stock: 6 },
  { name: 'Stiga Pro Carbon Blade', price: 15000, category: 'blade', stock: 9 },
  { name: 'Yasaka Mark V Rubber', price: 6500, category: 'rubber', stock: 25 },
  { name: 'DHS Hurricane 3 Rubber', price: 7200, category: 'rubber', stock: 18 },
  { name: 'Nittaku 3 Star Balls (6 pack)', price: 2400, category: 'ball', stock: 40 },
  { name: 'Joola Training Balls (100 pack)', price: 5500, category: 'ball', stock: 12 },
  { name: 'Butterfly Match Table', price: 85000, category: 'table', stock: 2 },
  { name: 'Mizuno Wave Medal Shoes', price: 12500, category: 'shoes', stock: 7 }
];

(async () => {
  await mongoose.connect(require('./db'));
  await Product.deleteMany({});
  await Product.insertMany(products);
  console.log('Seeding done. Products in database: ' + await Product.countDocuments());
  await mongoose.disconnect();
})();
