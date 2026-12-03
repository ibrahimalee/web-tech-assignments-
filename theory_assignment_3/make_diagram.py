import os
from PIL import Image, ImageDraw, ImageFont

R = os.path.dirname(os.path.abspath(__file__))
W, H = 2000, 1560
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f_title = ImageFont.truetype(FB, 34)
f_head = ImageFont.truetype(FB, 30)
f_txt = ImageFont.truetype(F, 26)
f_bad = ImageFont.truetype(F, 23)
BLACK, GREY, RED = (0, 0, 0), (110, 110, 110), (150, 20, 20)

lanes = {'client': 330, 'server': 1050, 'db': 1700}
names = {'client': 'Browser (DOM, Fetch, JS)', 'server': 'Express server (CWAP-server.js)', 'db': 'Database'}
d.text((W // 2, 30), 'CWAP client-server data flow (GET bookings and cancel)', font=f_title, fill=BLACK, anchor='ma')
for k, x in lanes.items():
    bw = 560 if k != 'db' else 320
    d.rectangle([x - bw // 2, 90, x + bw // 2, 160], outline=BLACK, width=3, fill=(235, 235, 235))
    d.text((x, 125), names[k], font=f_head, fill=BLACK, anchor='mm')
    d.line([x, 160, x, H - 40], fill=GREY, width=2)
bx = (lanes['client'] + lanes['server']) // 2 - 40
for y in range(170, H - 40, 24):
    d.line([bx, y, bx, y + 12], fill=RED, width=3)
d.text((bx, H - 30), 'trust boundary', font=f_bad, fill=RED, anchor='mm')


def label_bg(xy, t, font, fill, anchor):
    b = d.textbbox(xy, t, font=font, anchor=anchor)
    d.rectangle([b[0] - 6, b[1] - 3, b[2] + 6, b[3] + 3], fill='white')
    d.text(xy, t, font=font, fill=fill, anchor=anchor)


def arrow(a, b, y, label, bad=None, dashed=False):
    x1, x2 = lanes[a], lanes[b]
    if dashed:
        step = 20 if x2 > x1 else -20
        for x in range(x1, x2, step * 2):
            d.line([x, y, x + step, y], fill=BLACK, width=3)
    else:
        d.line([x1, y, x2, y], fill=BLACK, width=3)
    s = 1 if x2 > x1 else -1
    d.polygon([(x2, y), (x2 - s * 22, y - 11), (x2 - s * 22, y + 11)], fill=BLACK)
    mid = (x1 + x2) // 2
    label_bg((mid, y - 10), label, f_txt, BLACK, 'md')
    if bad:
        label_bg((mid, y + 10), bad, f_bad, RED, 'ma')


def self_step(lane, y, label, bad=None):
    x = lanes[lane]
    d.rectangle([x - 300, y - 26, x + 300, y + 26], outline=BLACK, width=2, fill='white')
    d.text((x, y), label, font=f_txt, fill=BLACK, anchor='mm')
    if bad:
        for i, line in enumerate(bad.split('\n')):
            label_bg((x, y + 36 + i * 28), line, f_bad, RED, 'ma')


self_step('client', 230, '1. click .btn-cancel (delegated)', 'target may be a child; cancelBooking\nnot declared: ReferenceError')
arrow('client', 'server', 400, '2. fetch GET /api/bookings?studentId=42', 'Cookie: sessionId=... ; identity in query')
self_step('server', 520, '3. if (!req.cookies.sessionId)', 'presence only: no session lookup,\nno role or ownership check')
arrow('server', 'client', 680, '3a. 302 + JSON, no Location', 'should be 401', dashed=True)
arrow('server', 'db', 800, '4. "...studentId = \'" + id + "\'"', 'SQL injection, SELECT *')
arrow('db', 'server', 920, '5. rows', None, dashed=True)
arrow('server', 'client', 1040, '6. 200 res.json(rows)', 'other student\'s rows, no Cache-Control', dashed=True)
self_step('client', 1170, '7. res.json() -> load() -> summarise()', 'no res.ok / shape check; this lost;\n== coercion; NaN sort')
self_step('server', 1360, 'E. db.query fails -> .catch(console.log)', 'no response sent: request hangs\nuntil client or proxy timeout')
img.save(os.path.join(R, 'flow.png'))
