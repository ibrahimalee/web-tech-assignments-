// Run the 11 apps first (node pN/app.js), then: node take_screenshots.js
const { chromium } = require('playwright');
const fs = require('fs');
const D = __dirname + '/out/img/';
(async () => {
  const b = await chromium.launch();
  const ctx = async (w = 640, h = 360) => (await b.newContext({ viewport: { width: w, height: h } })).newPage();
  const snap = async (p, n) => {
    // Chrome's raw JSON view is small: zoom it so it stays readable in the report
    await p.evaluate(() => { if (document.contentType === 'application/json') document.body.style.zoom = '1.7'; });
    await p.screenshot({ path: D + n + '.png' });
  };
  const post = (p, url, body, json) => p.evaluate(([u, bd, j]) => fetch(u, { method: 'POST',
    headers: { 'Content-Type': j ? 'application/json' : 'application/x-www-form-urlencoded' }, body: bd }), [url, body, json]);
  let p;

  // P1
  p = await ctx(640, 480); await p.goto('http://localhost:3001/');
  await p.click('button'); await p.waitForTimeout(300); await snap(p, 'p1_empty');
  await p.fill('#name', 'Mouse'); await p.fill('#price', '-5'); await p.click('button'); await p.waitForTimeout(300); await snap(p, 'p1_invalid');
  await p.fill('#price', 'abc'); await p.fill('#description', 'Wireless optical mouse'); await p.click('button'); await p.waitForTimeout(300); await snap(p, 'p1_nan');
  await p.fill('#price', '25.50'); await p.click('button'); await p.waitForTimeout(500); await snap(p, 'p1_valid');

  // P2
  p = await ctx(640, 520); await p.goto('http://localhost:3002/'); await p.waitForTimeout(500); await snap(p, 'p2_all');
  await p.fill('#search', 'node'); await p.waitForTimeout(300); await snap(p, 'p2_filtered');
  await p.fill('#search', 'zzz'); await p.waitForTimeout(300); await snap(p, 'p2_none');

  // P3
  p = await ctx(640, 300); await p.goto('http://localhost:3003/');
  await p.click('#search'); await p.waitForTimeout(300); await snap(p, 'p3_empty');
  for (const [c, n] of [['London', 'p3_london'], ['Karachi', 'p3_karachi'], ['Notacity123', 'p3_error']]) {
    await p.fill('#city', c); await p.click('#search'); await p.waitForTimeout(600); await snap(p, n);
  }

  // P4
  p = await ctx(640, 360); await p.goto('http://localhost:3004/'); await snap(p, 'p4_home');
  await p.goto('http://localhost:3004/post/2'); await snap(p, 'p4_post');
  await p.goto('http://localhost:3004/post/99'); await snap(p, 'p4_404');
  await p.goto('http://localhost:3004/contact'); await p.fill('[name=name]', 'Sara'); await p.fill('[name=email]', 'sara@example.com');
  await p.fill('[name=message]', 'Nice blog!'); await snap(p, 'p4_contact');
  await p.click('button'); await p.waitForLoadState(); await snap(p, 'p4_thanks');

  // P5 (GET routes viewed in the browser)
  p = await ctx(760, 200);
  for (const [u, n] of [['/products', 'p5_all'], ['/products/2', 'p5_one'], ['/products/99', 'p5_404']]) { await p.goto('http://localhost:3005' + u); await snap(p, n); }

  // P6
  p = await ctx(900, 200);
  for (const [u, n] of [['term=desk', 'p6_term'], ['term=desk&category=furniture', 'p6_both'], ['category=electronics', 'p6_category'], ['term=piano', 'p6_none']]) {
    await p.goto('http://localhost:3006/search?' + u); await snap(p, n);
  }

  // P7
  p = await ctx(640, 260);
  for (const n of ['', 'about', 'services']) { await p.goto('http://localhost:3007/' + n); await snap(p, 'p7_' + (n || 'home')); }

  // P8
  p = await ctx(560, 260); await p.goto('http://localhost:3008/register-get');
  await p.fill('[name=name]', 'Ali Khan'); await p.fill('[name=email]', 'ali@mail.com'); await p.fill('[name=password]', 'secret'); await snap(p, 'p8_get_form');
  await p.click('button'); await p.waitForLoadState(); await snap(p, 'p8_get_result');
  fs.writeFileSync(D + 'p8_get_url.txt', p.url());
  await p.goto('http://localhost:3008/register');
  await p.fill('[name=name]', 'Ali Khan'); await p.fill('[name=email]', 'ali@mail.com'); await p.fill('[name=password]', 'secret'); await snap(p, 'p8_post_form');
  await p.click('button'); await p.waitForLoadState(); await snap(p, 'p8_post_result');
  fs.writeFileSync(D + 'p8_post_url.txt', p.url());

  // P9 (one browser context = one session cookie)
  p = await ctx(560, 160); await p.goto('http://localhost:3009/cart');
  await post(p, '/cart/add', 'item=Apple'); await post(p, '/cart/add', 'item=Bread'); await p.goto('http://localhost:3009/cart'); await snap(p, 'p9_two_items');
  await p.reload(); await snap(p, 'p9_persists');
  const other = await ctx(560, 160); await other.goto('http://localhost:3009/cart'); await snap(other, 'p9_other_session');
  await post(p, '/cart/clear', ''); await p.goto('http://localhost:3009/cart'); await snap(p, 'p9_cleared');
  await post(p, '/cart/add', 'item=Milk'); await p.goto('http://localhost:3009/cart'); await snap(p, 'p9_milk');
  await post(p, '/logout', ''); await p.goto('http://localhost:3009/cart'); await snap(p, 'p9_destroyed');

  // P10
  p = await ctx(640, 160); await p.goto('http://localhost:3010/admin/reports'); await snap(p, 'p10_anonymous');
  const g = await ctx(640, 160); await g.goto('http://localhost:3010/admin/reports');
  await post(g, '/login', JSON.stringify({ username: 'guest1', role: 'guest' }), true); await g.goto('http://localhost:3010/admin/reports'); await snap(g, 'p10_guest');
  const a = await ctx(640, 160); await a.goto('http://localhost:3010/admin/reports');
  await post(a, '/login', JSON.stringify({ username: 'boss', role: 'admin' }), true); await a.goto('http://localhost:3010/admin/reports'); await snap(a, 'p10_admin');

  // P11
  p = await ctx(640, 160);
  for (let i = 1; i <= 6; i++) { await p.goto('http://localhost:3011/search?term=x'); if (i === 5) await snap(p, 'p11_request5'); }
  await snap(p, 'p11_request6');
  await p.goto('http://localhost:3011/'); await snap(p, 'p11_home_ok');
  await b.close();
})();
