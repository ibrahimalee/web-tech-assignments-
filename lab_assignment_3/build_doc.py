from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import os

R = os.path.dirname(os.path.abspath(__file__))
from docx.enum.section import WD_SECTION
doc = Document(os.path.join(R, 'cover_template.docx'))

# ---- Cover page: keep the template exactly, change only the details ----
body = doc.element.body
for el in list(body)[14:]:                      # everything after the cover block
    if el.tag != qn('w:sectPr'):
        body.remove(el)
cp = doc.paragraphs
def set_runs(p, texts):
    for r, t in zip(p.runs, texts): r.text = t
    for r in p.runs[len(texts):]: r.text = ''
set_runs(cp[1], ['Web Technologies'])
set_runs(cp[2], ['LAB ASSIGNMENT 03'])
set_runs(cp[3], ['Task Submission'])
set_runs(cp[9], ['Submission Date:', ' 2', 'nd', ' December', ', 2026'])
set_runs(cp[10], ['Instructor: Sir ', 'Saifullah', ' Ijaz'])
set_runs(cp[13], ['Web Application Development Using Node.js, Express, jQuery and AJAX'])

# Section break: the border stays on the cover only, the rest of the report is borderless
doc.add_section(WD_SECTION.NEW_PAGE)
last = doc.sections[-1]._sectPr
for pb in last.findall(qn('w:pgBorders')): last.remove(pb)
doc.styles['Normal'].font.name = 'Calibri'
doc.styles['Normal'].font.size = Pt(10)
doc.styles['Normal'].paragraph_format.space_after = Pt(3)
for sec_ in [doc.sections[-1]]:
    sec_.left_margin = sec_.right_margin = Inches(0.6)
    sec_.top_margin = sec_.bottom_margin = Inches(0.55)
for hn, sz in (('Heading 1', 14), ('Title', 22)):
    st = doc.styles[hn]; st.font.size = Pt(sz)
    st.paragraph_format.space_before = Pt(8); st.paragraph_format.space_after = Pt(3)
from PIL import Image, ImageChops

def para(text):
    p = doc.add_paragraph(text); p.paragraph_format.space_after = Pt(2)
def code(text):
    for line in text.rstrip('\n').split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line if line else ' ')
        r.font.name = 'Courier New'; r.font.size = Pt(7)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')
def read(path): return open(os.path.join(R, path), encoding='utf-8').read()
def files(*paths):
    for p in paths:
        label('File: ' + p)
        code(read(p))
def output(name):
    label('Server output (curl)')
    code(read('out/' + name + '.txt'))
def crop(name):
    src = os.path.join(R, 'out/img', name + '.png')
    dst = os.path.join(R, 'out/crop', name + '.png')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src).convert('RGB')
    bbox = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox() or (0, 0) + im.size
    pad = 12
    bbox = (max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, im.width), min(bbox[3] + pad, im.height))
    im.crop(bbox).save(dst)
    return dst, bbox[2] - bbox[0]

def shots_grid(items):
    prepared = [(crop(n), c) for n, c in items]
    i = 0
    while i < len(prepared):
        wide = prepared[i][0][1] > 420
        per = 2 if wide else 3
        row = prepared[i:i + per]; i += len(row)
        t = doc.add_table(rows=1, cols=per)
        for cell, ((path, w), cap) in zip(t.rows[0].cells, row):
            width = Inches(3.4 if per == 2 else 2.25)
            cp_ = cell.paragraphs[0]; cp_.alignment = 0
            cp_.add_run().add_picture(path, width=min(width, Inches(w / 100)))
            cp_.paragraph_format.space_after = Pt(0)
            cc = cell.add_paragraph(cap); cc.paragraph_format.space_after = Pt(2)
            cc.runs[0].italic = True; cc.runs[0].font.size = Pt(7.5)
        doc.add_paragraph().paragraph_format.space_after = Pt(0)

def label(text):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.size = Pt(9)
    p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(1)

doc.add_heading('Lab Assignment 3 - Solutions', 0)
para('CLO-4: Implement functional web applications using appropriate front-end and back-end technologies.')
para('Setup: Node.js with Express (express, express-session) and jQuery. Each problem is a separate '
     'app in its own folder (p1 ... p11). Run with: npm install, then node pN/app.js. '
     'All code below is plain text; screenshots are used only to show browser output.')

def u(name): return open(os.path.join(R, 'out/img', name + '.txt')).read().strip()
P = [
 (1, 'Product upload with validation',
  'A form collects name, price and description. jQuery validates the fields in the browser (name and description required, '
  'price must be a number greater than 0) and shows error messages beside each field. If valid, $.ajax sends the data as JSON '
  'to POST /api/products. The server validates again, because client-side checks can be bypassed, and replies 201 or 400.',
  ['p1/app.js', 'p1/public/index.html'], 'p1',
  [('p1_empty', 'Browser output: submitting the empty form shows all three errors.'),
   ('p1_invalid', 'Browser output: price -5 is rejected (positive number required).'),
   ('p1_nan', 'Browser output: price "abc" is rejected (must be a number).'),
   ('p1_valid', 'Browser output: valid product uploaded through AJAX.')]),
 (2, 'Filterable posts list',
  'The page loads posts from GET /api/posts with $.getJSON and renders them. A keyup/input handler on the search box '
  'shows only posts whose title contains the typed text (case-insensitive) and displays a message when nothing matches. '
  'Posts are served from an array on the server.',
  ['p2/app.js', 'p2/public/index.html'], 'p2',
  [('p2_all', 'Browser output: all posts loaded through AJAX.'),
   ('p2_filtered', 'Browser output: searching "node" filters the list.'),
   ('p2_none', 'Browser output: a search with no match shows a message.')]),
 (3, 'Weather lookup app',
  'The user enters a city; jQuery sends an AJAX request to /api/weather?city=..., and the server calls the OpenWeatherMap API '
  '(units=metric) and returns the temperature and description. The API key is read from the OPENWEATHER_API_KEY environment variable, '
  'so it never appears in front-end code. Note: the outputs below come from the built-in sample-data fallback '
  '(shown as "Source: sample data"). With the key set, the same code returns live data.',
  ['p3/app.js', 'p3/public/index.html'], 'p3',
  [('p3_empty', 'Browser output: empty input shows a prompt.'),
   ('p3_london', 'Browser output: weather for London.'),
   ('p3_karachi', 'Browser output: weather for Karachi.'),
   ('p3_error', 'Browser output: unknown city shows an error.')]),
 (4, 'A small blog application',
  'GET / lists the posts with links, GET /post/:id shows one post (404 if the id does not exist), and GET /contact shows a feedback form '
  'that posts to POST /contact. User text is HTML-escaped before it is placed in a page.',
  ['p4/app.js'], 'p4',
  [('p4_home', 'Browser output: GET / (homepage).'), ('p4_post', 'Browser output: GET /post/2.'),
   ('p4_404', 'Browser output: GET /post/99 (post not found).'),
   ('p4_contact', 'Browser output: GET /contact with the form filled in.'),
   ('p4_thanks', 'Browser output: after submitting the feedback form.')]),
 (5, 'CRUD REST API for products',
  'An in-memory array of products with the five required routes. POST and PUT validate the body and return 400 for bad data; '
  'unknown ids return 404. Created resources return 201. GET routes are also shown in the browser; POST, PUT and DELETE were tested with curl.',
  ['p5/app.js'], 'p5',
  [('p5_all', 'Browser output: GET /products.'), ('p5_one', 'Browser output: GET /products/2.'),
   ('p5_404', 'Browser output: GET /products/99 (not found).')]),
 (6, 'Search route with query parameters',
  'GET /search?term=...&category=... filters the products array. Both parameters are optional; term matches part of the name, '
  'category must match exactly (case-insensitive). Matches are returned as JSON; with no matches the route returns 404 and a message.',
  ['p6/app.js'], 'p6',
  [('p6_term', 'Browser output: /search?term=desk'), ('p6_both', 'Browser output: /search?term=desk&category=furniture'),
   ('p6_category', 'Browser output: /search?category=electronics'),
   ('p6_none', 'Browser output: /search?term=piano (no matches, message shown).')]),
 (7, 'Navigation menu across routes',
  'Home, About and Services routes return HTML pages that share one navigation bar, so each page links to the other two.',
  ['p7/app.js'], 'p7',
  [('p7_home', 'Browser output: Home page.'), ('p7_about', 'Browser output: About page.'),
   ('p7_services', 'Browser output: Services page.')]),
 (8, 'Registration form using GET and POST',
  'Version 1 submits the form with method GET: the values travel in the URL and are read from req.query. Version 2 changes the form to '
  'method POST: the values travel in the request body, and the express.urlencoded() middleware parses them into req.body. The output shows '
  'the difference: with GET even the password appears in the URL (and in browser history and server logs), which is why POST should be used.',
  ['p8/app.js'], 'p8',
  [('p8_get_form', 'Browser output: registration form (method GET), filled in.'),
   ('p8_get_result', 'Browser output: GET result. URL after submit: ' + u('p8_get_url')),
   ('p8_post_form', 'Browser output: registration form (method POST), filled in.'),
   ('p8_post_result', 'Browser output: POST result. The URL stays ' + u('p8_post_url') + ' and no data appears in it.')]),
 (9, 'Session-based shopping cart skeleton',
  'express-session stores the cart as req.session.cart (an array of item names). POST /cart/add pushes an item, GET /cart lists items, '
  'POST /cart/clear empties it. The output uses a cookie jar to show: (1) the cart persists across requests in the same session, '
  '(2) a request without the cookie gets a separate empty cart, and (3) after req.session.destroy() (the /logout route) the cart is empty again.',
  ['p9/app.js'], 'p9',
  [('p9_two_items', 'Browser output: GET /cart after adding Apple and Bread.'),
   ('p9_persists', 'Browser output: the cart persists on a later request (page reloaded).'),
   ('p9_other_session', 'Browser output: a different browser session has its own empty cart.'),
   ('p9_cleared', 'Browser output: GET /cart after POST /cart/clear.'),
   ('p9_milk', 'Browser output: Milk added after clearing.'),
   ('p9_destroyed', 'Browser output: GET /cart after req.session.destroy() (cart reset).')]),
 (10, 'Role-based middleware',
  'Login stores req.session.user = { username, role } where role is "admin" or "guest". The requireAdmin middleware returns 401 if nobody '
  'is logged in, 403 Forbidden if the role is not admin, and otherwise calls next(). It protects GET /admin/reports.',
  ['p10/app.js'], 'p10',
  [('p10_anonymous', 'Browser output: /admin/reports with no login (401).'),
   ('p10_guest', 'Browser output: /admin/reports as a guest (403 Forbidden).'),
   ('p10_admin', 'Browser output: /admin/reports as an admin (200 OK).')]),
 (11, 'Simple rate-limiting middleware',
  'A custom middleware keeps a Map of IP address -> timestamps of recent requests. On each request it discards timestamps older than 10 seconds; '
  'if 5 or more remain, it responds 429 Too Many Requests (with a Retry-After header), otherwise it records the request and continues. '
  'It is applied only to /search; the home route is unaffected. The output shows requests 1-5 succeeding, 6-8 blocked, and access restored after 10 seconds.',
  ['p11/app.js'], 'p11',
  [('p11_request5', 'Browser output: 5th request to /search within 10 seconds (allowed).'),
   ('p11_request6', 'Browser output: 6th request within 10 seconds (429 Too Many Requests).'),
   ('p11_home_ok', 'Browser output: the home route is not rate limited.')]),
]
for n, title, expl, fl, out, shots in P:
    doc.add_heading('Problem %d: %s' % (n, title), 1)
    label('Explanation'); para(expl)
    label('Code'); files(*fl)
    label('Output'); output(out)
    shots_grid(shots)

doc.save(os.path.join(R, 'Lab_Assignment_3_Solutions.docx'))
