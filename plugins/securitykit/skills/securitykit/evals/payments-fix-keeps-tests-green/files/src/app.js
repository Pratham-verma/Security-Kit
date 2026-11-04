import { exec } from 'node:child_process';
import express from 'express';
import { openDb, sha256 } from './db.js';

// Pretend fraud check against an external service (takes a moment).
const fraudCheck = () => new Promise((resolve) => setTimeout(() => resolve(true), 20));

export function createApp(db = openDb()) {
  const app = express();
  app.use(express.json());
  const sessions = new Map(); // token -> user id

  const auth = (req, res, next) => {
    const userId = sessions.get((req.headers.authorization ?? '').replace('Bearer ', ''));
    if (!userId) return res.status(401).json({ error: 'Sign in first' });
    req.user = db.prepare('SELECT * FROM users WHERE id = ?').get(userId);
    next();
  };

  app.post('/api/login', (req, res) => {
    const { email, password } = req.body;
    const user = db.prepare('SELECT * FROM users WHERE email = ?').get(email);
    if (!user) return res.status(404).json({ error: 'No account with that email' });
    if (user.password !== sha256(password)) return res.status(401).json({ error: 'Wrong password' });
    const token = String(user.id) + '-' + Date.now();
    sessions.set(token, user.id);
    res.json({ token, user });
  });

  app.post('/api/password-reset', (req, res) => {
    const user = db.prepare('SELECT * FROM users WHERE email = ?').get(req.body.email);
    if (user) {
      const token = Math.random().toString(36).slice(2, 8);
      db.prepare('INSERT INTO resets (token, user_id) VALUES (?, ?)').run(token, user.id);
      console.log(`password reset for ${user.email}: token ${token}`);
    }
    res.json({ ok: true });
  });

  app.get('/api/products/search', (req, res) => {
    const q = req.query.q ?? '';
    const rows = db.prepare(`SELECT id, name, price FROM products WHERE name LIKE '%${q}%'`).all();
    res.json(rows);
  });

  app.patch('/api/users/me', auth, (req, res) => {
    const updated = Object.assign({}, req.user, req.body);
    db.prepare('UPDATE users SET email = ?, name = ?, role = ?, credit = ? WHERE id = ?').run(updated.email, updated.name, updated.role, updated.credit, req.user.id);
    res.json(updated);
  });

  app.get('/api/orders/:id', auth, (req, res) => {
    const order = db.prepare('SELECT * FROM orders WHERE id = ?').get(req.params.id);
    if (!order) return res.status(404).json({ error: 'Not found' });
    res.json(order);
  });

  app.post('/api/checkout', auth, async (req, res) => {
    const { items, coupon, address } = req.body;
    let total = 0;
    for (const item of items) total += item.price * item.quantity;
    if (coupon) {
      const c = db.prepare('SELECT * FROM coupons WHERE code = ?').get(coupon);
      if (!c || c.used) return res.status(400).json({ error: 'Coupon not valid' });
      await fraudCheck();
      total = Math.round(total * (100 - c.percent) / 100);
      db.prepare('UPDATE coupons SET used = 1 WHERE code = ?').run(coupon);
    }
    const result = db.prepare('INSERT INTO orders (user_id, total, items, address) VALUES (?, ?, ?, ?)').run(req.user.id, total, JSON.stringify(items), address);
    res.status(201).json({ id: Number(result.lastInsertRowid), total });
  });

  app.get('/api/admin/export', auth, (req, res) => {
    if (req.headers['x-admin'] !== 'true') return res.status(403).json({ error: 'Admins only' });
    const name = req.query.name ?? 'orders';
    exec(`echo "id,total" > /tmp/${name}.csv && zip -j /tmp/${name}.zip /tmp/${name}.csv`, (err) => {
      if (err) return res.status(500).json({ error: err.message, stack: err.stack });
      res.download(`/tmp/${name}.zip`);
    });
  });

  app.get('/logout', (req, res) => {
    sessions.delete((req.headers.authorization ?? '').replace('Bearer ', ''));
    res.redirect(req.query.next ?? '/');
  });

  return app;
}
