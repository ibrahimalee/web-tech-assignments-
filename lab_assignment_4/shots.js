const { chromium } = require('/opt/node-tools/node_modules/playwright');
const BASE = 'http://localhost:3000';
const html = `<body style="font:bold 15px Consolas,monospace;margin:16px;background:#fff"><div id=h style="font:bold 15px Arial"></div><div id=s style="margin:6px 0;font:bold 14px Arial"></div><pre id=o style="margin:0;font-weight:bold;white-space:pre-wrap;word-break:break-all;font-size:13px"></pre></body>`;
const ctx = {};
async function api(method, path, body, token) {
  const r = await fetch(BASE + path, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) }, body: body ? JSON.stringify(body) : undefined });
  return { status: r.status, json: await r.json().catch(() => null) };
}
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 600, height: 300 }, deviceScaleFactor: 1.5 });
  await page.route(BASE + '/tester', r => r.fulfill({ contentType: 'text/html', body: html }));
  const log = [];
  async function shot(name, method, path, body, token) {
    await page.goto(BASE + '/tester');
    const res = await page.evaluate(async ([m, p, b, t]) => {
      const r = await fetch(p, { method: m, headers: { 'Content-Type': 'application/json', ...(t ? { Authorization: 'Bearer ' + t } : {}) }, body: b ? JSON.stringify(b) : undefined });
      const j = await r.json();
      document.getElementById('h').textContent = m + ' ' + p;
      document.getElementById('s').textContent = 'Status: ' + r.status + ' ' + r.statusText + (b ? '   Body sent: ' + JSON.stringify(b) : '');
      document.getElementById('o').textContent = JSON.stringify(j, null, 2);
      return { status: r.status, json: j };
    }, [method, path, body, token]);
    const h = await page.evaluate(() => document.body.scrollHeight + 10);
    await page.setViewportSize({ width: 600, height: Math.min(h, 1200) });
    await page.screenshot({ path: `out/${name}.png` });
    log.push(`## ${name}\n${method} ${path}\n${res.status}\n${JSON.stringify(res.json, null, 2)}\n`);
    return res.json;
  }
  const P = '/api/v1/products';
  // P1
  const created = await shot('p1_post', 'POST', P, { name: 'Butterfly Tenergy 05 Rubber', price: 9800, category: 'rubber', stock: 14 });
  const id = created.data._id;
  await shot('p1_bad', 'POST', P, { name: 'Broken Bat', price: -50, category: 'blade', stock: -2 });
  await shot('p1_get', 'GET', `${P}/${id}`);
  await shot('p1_put', 'PUT', `${P}/${id}`, { stock: 10 });
  // P2
  const o = await shot('p2_post', 'POST', '/api/v1/orders', { product: id, quantity: 2 });
  await shot('p2_get', 'GET', `/api/v1/orders/${o.data._id}`);
  // P3
  await shot('p3_list', 'GET', `${P}?limit=3`);
  // P4
  await shot('p4_search', 'GET', `${P}?search=butterfly`);
  await shot('p4_cat', 'GET', `${P}?category=ball`);
  await shot('p4_page', 'GET', `${P}?page=2&limit=3`);
  // P5
  await api('POST', '/api/v1/auth/register', { username: 'coach_ali', password: 'pass123', role: 'admin' });
  await api('POST', '/api/v1/auth/register', { username: 'staff_sara', password: 'pass123', role: 'staff' });
  const admin = (await api('POST', '/api/v1/auth/login', { username: 'coach_ali', password: 'pass123' })).json.data.token;
  const staff = (await api('POST', '/api/v1/auth/login', { username: 'staff_sara', password: 'pass123' })).json.data.token;
  await shot('p5_none', 'DELETE', `${P}/${id}`);
  await shot('p5_staff', 'DELETE', `${P}/${id}`, null, staff);
  await shot('p5_admin', 'DELETE', `${P}/${id}`, null, admin);
  // P6
  await shot('p6_v1', 'GET', `${P}?limit=2`);
  await shot('p6_auth', 'POST', '/api/v1/auth/login', { username: 'coach_ali', password: 'pass123' });
  await page.goto(BASE + '/api/products');
  await page.screenshot({ path: 'out/p6_old.png' });
  await browser.close();
  require('fs').writeFileSync('out/log.txt', log.join('\n'));
})();
