const router = require('express').Router();
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { User } = require('../models');
const { SECRET } = require('../middleware');

router.post('/register', async (req, res) => {
  try {
    const { username, password, role } = req.body;
    const user = await User.create({ username, password: await bcrypt.hash(password, 8), role });
    res.status(201).json({ success: true, data: { id: user._id, username, role: user.role } });
  } catch (e) {
    res.status(400).json({ success: false, message: e.message });
  }
});

router.post('/login', async (req, res) => {
  const user = await User.findOne({ username: req.body.username });
  if (!user || !(await bcrypt.compare(req.body.password, user.password))) {
    return res.status(401).json({ success: false, message: 'Wrong username or password' });
  }
  const token = jwt.sign({ id: user._id, role: user.role }, SECRET, { expiresIn: '1h' });
  res.json({ success: true, data: { token, role: user.role } });
});

module.exports = router;
