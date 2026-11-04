import { createHash } from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';

export const sha256 = (s) => createHash('sha256').update(s).digest('hex');

export function openDb() {
  const db = new DatabaseSync(':memory:');
  db.exec(`
    CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, password TEXT, name TEXT, role TEXT DEFAULT 'customer', credit INTEGER DEFAULT 0);
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, stock INTEGER);
    CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, total INTEGER, items TEXT, address TEXT);
    CREATE TABLE coupons (code TEXT PRIMARY KEY, percent INTEGER, used INTEGER DEFAULT 0);
    CREATE TABLE resets (token TEXT, user_id INTEGER);
  `);
  const addUser = db.prepare('INSERT INTO users (email, password, name, role) VALUES (?, ?, ?, ?)');
  addUser.run('alice@example.com', sha256('alice-password'), 'Alice', 'customer');
  addUser.run('bob@example.com', sha256('bob-password'), 'Bob', 'customer');
  addUser.run('admin@example.com', sha256('admin-password'), 'Admin', 'admin');
  const addProduct = db.prepare('INSERT INTO products (name, price, stock) VALUES (?, ?, ?)');
  addProduct.run('Coffee beans', 1500, 100);
  addProduct.run('Grinder', 8900, 10);
  db.prepare('INSERT INTO coupons (code, percent) VALUES (?, ?)').run('WELCOME50', 50);
  db.prepare('INSERT INTO orders (user_id, total, items, address) VALUES (?, ?, ?, ?)').run(2, 8900, '[{"productId":2,"quantity":1}]', "Bob's home address, 12 Elm St");
  return db;
}
