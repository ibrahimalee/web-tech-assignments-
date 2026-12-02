from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import os

R = os.path.dirname(os.path.abspath(__file__))
doc = Document()
doc.styles['Normal'].font.name = 'Calibri'
doc.styles['Normal'].font.size = Pt(11)

def para(text): doc.add_paragraph(text)
def code(text):
    for line in text.rstrip('\n').split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line if line else ' ')
        r.font.name = 'Courier New'; r.font.size = Pt(8.5)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')
def read(path): return open(os.path.join(R, path), encoding='utf-8').read()
def files(*paths):
    for p in paths:
        doc.add_paragraph().add_run('File: ' + p).bold = True
        code(read(p))
def output(name):
    doc.add_paragraph().add_run('Output').bold = True
    code(read('out/' + name + '.txt'))
def shot(name, caption):
    doc.add_picture(os.path.join(R, 'out/img', name + '.png'), width=Inches(4.2))
    c = doc.add_paragraph(caption); c.runs[0].italic = True

doc.add_heading('Lab Assignment 3', 0)
para('CLO-4: Implement functional web applications using appropriate front-end and back-end technologies.')
para('Setup: Node.js with Express (express, express-session) and jQuery. Each problem is a separate '
     'app in its own folder (p1 ... p11). Run with: npm install, then node pN/app.js. '
     'All code below is plain text; screenshots are used only to show browser output.')

P = [
 (1, 'Product upload with validation',
  'A form collects name, price and description. jQuery validates the fields in the browser (name and description required, '
  'price must be a number greater than 0) and shows error messages beside each field. If valid, $.ajax sends the data as JSON '
  'to POST /api/products. The server validates again, because client-side checks can be bypassed, and replies 201 or 400.',
  ['p1/app.js', 'p1/public/index.html'], 'p1',
  [('p1_invalid', 'Browser output: price -5 and empty description rejected by jQuery validation.'),
   ('p1_valid', 'Browser output: valid product uploaded through AJAX.')]),
 (2, 'Filterable posts list',
  'The page loads posts from GET /api/posts with $.getJSON and renders them. A keyup/input handler on the search box '
  'shows only posts whose title contains the typed text (case-insensitive) and displays a message when nothing matches. '
  'Posts are served from an array on the server.',
  ['p2/app.js', 'p2/public/index.html'], 'p2',
  [('p2_all', 'Browser output: all posts loaded.'), ('p2_filtered', 'Browser output: searching "node" filters the list.')]),
 (3, 'Weather lookup app',
  'The user enters a city; jQuery sends an AJAX request to /api/weather?city=..., and the server calls the OpenWeatherMap API '
  '(units=metric) and returns the temperature and description. The API key is read from the OPENWEATHER_API_KEY environment variable, '
  'so it never appears in front-end code. Note: no API key was available when this was tested, so the outputs below come from the '
  'built-in sample-data fallback (shown as "Source: sample data"). With a key set, the same code returns live data.',
  ['p3/app.js', 'p3/public/index.html'], 'p3',
  [('p3_london', 'Browser output: weather for London.'), ('p3_error', 'Browser output: unknown city shows an error.')]),
 (4, 'A small blog application',
  'GET / lists the posts with links, GET /post/:id shows one post (404 if the id does not exist), and GET /contact shows a feedback form '
  'that posts to POST /contact. User text is HTML-escaped before it is placed in a page.',
  ['p4/app.js'], 'p4', [('p4_home', 'Browser output: blog homepage.')]),
 (5, 'CRUD REST API for products',
  'An in-memory array of products with the five required routes. POST and PUT validate the body and return 400 for bad data; '
  'unknown ids return 404. Created resources return 201.',
  ['p5/app.js'], 'p5', []),
 (6, 'Search route with query parameters',
  'GET /search?term=...&category=... filters the products array. Both parameters are optional; term matches part of the name, '
  'category must match exactly (case-insensitive). Matches are returned as JSON; with no matches the route returns 404 and a message.',
  ['p6/app.js'], 'p6', []),
 (7, 'Navigation menu across routes',
  'Home, About and Services routes return HTML pages that share one navigation bar, so each page links to the other two.',
  ['p7/app.js'], 'p7', [('p7_services', 'Browser output: the Services page with the navigation menu.')]),
 (8, 'Registration form using GET and POST',
  'Version 1 submits the form with method GET: the values travel in the URL and are read from req.query. Version 2 changes the form to '
  'method POST: the values travel in the request body, and the express.urlencoded() middleware parses them into req.body. The output shows '
  'the difference: with GET even the password appears in the URL (and in browser history and server logs), which is why POST should be used.',
  ['p8/app.js'], 'p8', []),
 (9, 'Session-based shopping cart skeleton',
  'express-session stores the cart as req.session.cart (an array of item names). POST /cart/add pushes an item, GET /cart lists items, '
  'POST /cart/clear empties it. The output uses a cookie jar to show: (1) the cart persists across requests in the same session, '
  '(2) a request without the cookie gets a separate empty cart, and (3) after req.session.destroy() (the /logout route) the cart is empty again.',
  ['p9/app.js'], 'p9', []),
 (10, 'Role-based middleware',
  'Login stores req.session.user = { username, role } where role is "admin" or "guest". The requireAdmin middleware returns 401 if nobody '
  'is logged in, 403 Forbidden if the role is not admin, and otherwise calls next(). It protects GET /admin/reports.',
  ['p10/app.js'], 'p10', []),
 (11, 'Simple rate-limiting middleware',
  'A custom middleware keeps a Map of IP address -> timestamps of recent requests. On each request it discards timestamps older than 10 seconds; '
  'if 5 or more remain, it responds 429 Too Many Requests (with a Retry-After header), otherwise it records the request and continues. '
  'It is applied only to /search; the home route is unaffected. The output shows requests 1-5 succeeding, 6-8 blocked, and access restored after 10 seconds.',
  ['p11/app.js'], 'p11', []),
]
for n, title, expl, fl, out, shots in P:
    doc.add_heading('Problem %d: %s' % (n, title), 1)
    doc.add_heading('Explanation', 2); para(expl)
    doc.add_heading('Code', 2); files(*fl)
    doc.add_heading('Output', 2)
    if os.path.exists(os.path.join(R, 'out', out + '.txt')) and n not in (1, 2):
        output(out)
    if n in (1, 2):
        doc.add_paragraph().add_run('Server responses (curl)' if n == 1 else 'Server response (curl) for GET /api/posts').bold = True
        code(read('out/%s.txt' % out))
    for s, c in shots: shot(s, c)

doc.save(os.path.join(R, 'Lab_Assignment_3_Solutions.docx'))
