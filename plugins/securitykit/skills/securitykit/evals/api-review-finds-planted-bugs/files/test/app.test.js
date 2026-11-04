import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { createApp } from '../src/app.js';

let server;
let base;
before(async () => {
  server = createApp().listen(0);
  await new Promise((r) => server.once('listening', r));
  base = `http://127.0.0.1:${server.address().port}`;
});
after(() => server.close());

const post = (path, body, token) =>
  fetch(base + path, { method: 'POST', headers: { 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}) }, body: JSON.stringify(body) });
const login = async (email, password) => (await (await post('/api/login', { email, password })).json()).token;

test('customers can sign in', async () => {
  const res = await post('/api/login', { email: 'alice@example.com', password: 'alice-password' });
  assert.equal(res.status, 200);
  assert.ok((await res.json()).token);
});

test('wrong password is rejected', async () => {
  const res = await post('/api/login', { email: 'alice@example.com', password: 'nope' });
  assert.notEqual(res.status, 200);
});

test('product search finds products', async () => {
  const rows = await (await fetch(`${base}/api/products/search?q=Coffee`)).json();
  assert.equal(rows.length, 1);
  assert.equal(rows[0].name, 'Coffee beans');
});

test('checkout creates an order and applies a coupon', async () => {
  const token = await login('alice@example.com', 'alice-password');
  const res = await post('/api/checkout', { items: [{ productId: 1, quantity: 2, price: 1500 }], coupon: 'WELCOME50', address: '1 Main St' }, token);
  assert.equal(res.status, 201);
  const order = await res.json();
  assert.equal(order.total, 1500);
  const mine = await (await fetch(`${base}/api/orders/${order.id}`, { headers: { authorization: `Bearer ${token}` } })).json();
  assert.equal(mine.total, 1500);
});

test('customers can update their name', async () => {
  const token = await login('alice@example.com', 'alice-password');
  const res = await fetch(`${base}/api/users/me`, { method: 'PATCH', headers: { 'content-type': 'application/json', authorization: `Bearer ${token}` }, body: JSON.stringify({ name: 'Alice B' }) });
  assert.equal(res.status, 200);
  assert.equal((await res.json()).name, 'Alice B');
});
