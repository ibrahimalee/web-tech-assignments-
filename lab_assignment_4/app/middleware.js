const jwt = require('jsonwebtoken');
const SECRET = 'tt-secret';

function requireAuth(req, res, next) {
  const token = (req.headers.authorization || '').replace('Bearer ', '');
  try {
    req.user = jwt.verify(token, SECRET);
    next();
  } catch (e) {
    res.status(401).json({ success: false, message: 'Login required' });
  }
}

function requireAdmin(req, res, next) {
  requireAuth(req, res, () => {
    if (req.user.role !== 'admin') {
      return res.status(403).json({ success: false, message: 'Admins only' });
    }
    next();
  });
}

module.exports = { requireAuth, requireAdmin, SECRET };
