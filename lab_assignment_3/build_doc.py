import datetime
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from PIL import Image, ImageChops

R = os.path.dirname(os.path.abspath(__file__))
doc = Document(os.path.join(R, 'cover_template.docx'))

body = doc.element.body
for el in list(body)[14:]:
    if el.tag != qn('w:sectPr'):
        body.remove(el)

cp = doc.paragraphs


def set_runs(p, texts):
    for r, t in zip(p.runs, texts):
        r.text = t
    for r in p.runs[len(texts):]:
        r.text = ''


set_runs(cp[1], ['Web Technologies'])
set_runs(cp[2], ['LAB ASSIGNMENT 03'])
set_runs(cp[9], ['Submission Date:', ' 2', 'nd', ' December', ', 2026'])
set_runs(cp[10], ['Instructor: Sir ', 'Saifullah', ' Ijaz'])
set_runs(cp[13], ['Web Application Development Using Node.js, Express, jQuery and AJAX'])

doc.add_section(WD_SECTION.NEW_PAGE)
sec = doc.sections[-1]
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
sec.footer.is_linked_to_previous = False
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
    run = fp.add_run()
    run.font.size = Pt(9)
    if kind:
        el = OxmlElement('w:fldChar')
        el.set(qn('w:fldCharType'), kind)
    else:
        el = OxmlElement('w:instrText')
        el.set(qn('xml:space'), 'preserve')
        el.text = txt
    run._r.append(el)
sec.left_margin = sec.right_margin = Inches(1)
sec.top_margin = sec.bottom_margin = Inches(1)

normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10)
normal.paragraph_format.space_after = Pt(3)
for name, size in (('Heading 1', 14), ('Title', 22)):
    st = doc.styles[name]
    st.font.size = Pt(size)
    st.paragraph_format.space_before = Pt(10)
    st.paragraph_format.space_after = Pt(3)


def read(path):
    with open(os.path.join(R, path), encoding='utf-8') as f:
        return f.read()


def label(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(10)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True


def text(t, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.italic = italic
    p.paragraph_format.space_after = Pt(2)


def code(t):
    for line in [l for l in t.rstrip('\n').split('\n') if l.strip()]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line)
        r.font.name = 'Courier New'
        r.font.size = Pt(6.5)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')


def crop(name):
    src = os.path.join(R, 'out/img', name + '.png')
    dst = os.path.join(R, 'out/crop', name + '.png')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox() or (0, 0, im.width, im.height)
    pad = 12
    box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width), min(box[3] + pad, im.height))
    im.crop(box).save(dst)
    return dst, box[2] - box[0]


def screenshots(items):
    prepared = [(crop(n), c) for n, c in items]
    i = 0
    while i < len(prepared):
        per = 2 if prepared[i][0][1] > 420 else 3
        row = prepared[i:i + per]
        i += len(row)
        table = doc.add_table(rows=1, cols=per)
        for cell, ((path, w), cap) in zip(table.rows[0].cells, row):
            width = Inches(3.1 if per == 2 else 2.05)
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.add_run().add_picture(path, width=min(width, Inches(w / 100)))
            c = cell.add_paragraph(cap)
            c.paragraph_format.space_after = Pt(2)
            c.runs[0].italic = True
            c.runs[0].font.size = Pt(8)
        doc.add_paragraph().paragraph_format.space_after = Pt(0)


def url(name):
    return read('out/img/' + name + '.txt').strip()


doc.add_heading('Lab Assignment 3', 0)
text('CLO-4: Implement functional web applications using appropriate front-end and back-end technologies.')
text('Every problem is a small Node.js / Express app in its own folder (p1 to p11). Install with "npm install" and start a '
     'problem with "node pN/app.js". Problem 3 reads the OpenWeatherMap key from the OPENWEATHER_API_KEY environment variable. '
     'The outputs and screenshots below were produced by running these exact files.')

problems = [
    (1, 'Product upload with validation',
     'Create a form to upload a product (name, price, description), send it to a server with AJAX, validate it with jQuery and make sure the price is a positive number.',
     'The form is checked with jQuery before anything is sent: name and description must not be empty and the price must be a number greater than 0. '
     'Errors are shown under the field. When everything is valid, $.ajax posts the data as JSON to /api/products. '
     'The server checks the same rules again, because a browser check alone can be skipped, and answers 201 or 400.',
     ['p1/app.js', 'p1/public/index.html'], 'p1',
     [('p1_empty', 'Empty form: all three errors'), ('p1_invalid', 'Price -5 rejected'),
      ('p1_nan', 'Price "abc" rejected'), ('p1_valid', 'Valid product uploaded')]),
    (2, 'Filterable posts list',
     'Fetch posts from a server with AJAX and filter them by title with a jQuery search bar.',
     'The page calls GET /api/posts with $.get and builds the list. Each time the user types in the search box, '
     'jQuery compares the text with every title (ignoring case) and shows or hides the post. A message appears when nothing matches.',
     ['p2/app.js', 'p2/public/index.html'], 'p2',
     [('p2_all', 'All posts loaded by AJAX'), ('p2_filtered', 'Search "node"'), ('p2_none', 'Search with no result')]),
    (3, 'Weather lookup app',
     'The user types a city, an AJAX request gets the current weather from OpenWeatherMap, and the temperature and description are shown.',
     'The browser sends the city to /api/weather. The Express route calls the OpenWeatherMap API with units=metric and sends back only the city, '
     'temperature and description. The API key stays on the server in an environment variable. '
     'An empty city or an unknown city shows an error message on the page. These are live results from OpenWeatherMap.',
     ['p3/app.js', 'p3/public/index.html'], 'p3',
     [('p3_empty', 'No city entered'), ('p3_london', 'London'), ('p3_karachi', 'Karachi'), ('p3_error', 'Unknown city')]),
    (4, 'A small blog application',
     'Create GET /, GET /post/:id and GET /contact with a feedback form.',
     'The posts are kept in an array. The homepage lists them as links, /post/:id finds one post by its id (and gives a 404 if it does not exist), '
     'and /contact shows a feedback form. The form is submitted to POST /contact, which thanks the user by name.',
     ['p4/app.js'], 'p4',
     [('p4_home', 'GET /'), ('p4_post', 'GET /post/2'), ('p4_404', 'GET /post/99'),
      ('p4_contact', 'GET /contact'), ('p4_thanks', 'After sending the form')]),
    (5, 'CRUD REST API for products',
     'Using an array of objects, implement GET /products, GET /products/:id, POST /products, PUT /products/:id and DELETE /products/:id.',
     'The products live in an array. GET returns all products or one by id. POST adds a product with a new id, PUT changes an existing one and DELETE removes it. '
     'POST and PUT need a name and a positive price (400 otherwise) and a missing id gives 404. The GET routes are shown in the browser, '
     'the other three were tested with curl.',
     ['p5/app.js'], 'p5',
     [('p5_all', 'GET /products'), ('p5_one', 'GET /products/2'), ('p5_404', 'GET /products/99')]),
    (6, 'Search route with query parameters',
     'Create GET /search with term and category query parameters, filter an array of products, return the matches as JSON and show a message when none are found.',
     'term is matched against the product name (part of the name is enough, any case) and category must be equal to the product category. '
     'Both are optional. The matches are sent as JSON. If the result is empty the route answers 404 with the message "No products found".',
     ['p6/app.js'], 'p6',
     [('p6_term', '?term=desk'), ('p6_both', '?term=desk&category=furniture'),
      ('p6_category', '?category=electronics'), ('p6_none', '?term=piano (no match)')]),
    (7, 'Navigation menu across routes',
     'Create Home, About and Services routes that return HTML, with navigation links between them.',
     'The same menu string is put at the top of every page, so each page links to the other two.',
     ['p7/app.js'], 'p7',
     [('p7_home', 'Home'), ('p7_about', 'About'), ('p7_services', 'Services')]),
    (8, 'Registration form using GET and POST',
     'Build a registration form and submit it with GET, show the received data, then change it to POST and use Express middleware to process the data.',
     'First version: the form uses method GET, so the values are added to the URL and read from req.query. '
     'Second version: the form uses method POST, so the values travel in the request body and express.urlencoded() turns them into req.body. '
     'The screenshots show the difference. With GET the password is visible in the address, with POST it is not, so POST is the right choice for a registration form.',
     ['p8/app.js'], 'p8',
     [('p8_get_form', 'GET form'), ('p8_get_result', 'GET result, URL: ' + url('p8_get_url')),
      ('p8_post_form', 'POST form'), ('p8_post_result', 'POST result, URL: ' + url('p8_post_url'))]),
    (9, 'Session-based shopping cart skeleton',
     'Store an array of item names in req.session.cart with POST /cart/add, GET /cart and POST /cart/clear. Check that the cart persists across requests and resets after req.session.destroy().',
     'express-session gives every browser its own session. A small middleware creates an empty cart when the session has none. '
     'In the test the cart keeps Apple and Bread on later requests, a different browser sees an empty cart, /cart/clear empties it, '
     'and after /logout (which calls req.session.destroy()) the next request starts with a new empty cart.',
     ['p9/app.js'], 'p9',
     [('p9_two_items', 'Apple and Bread added'), ('p9_persists', 'Cart still there on a new request'),
      ('p9_other_session', 'Another browser: empty cart'), ('p9_cleared', 'After /cart/clear'),
      ('p9_destroyed', 'After session.destroy()')]),
    (10, 'Role-based middleware',
     'Store a role (admin or guest) in req.session.user, write a requireAdmin middleware and protect GET /admin/reports so that a guest gets 403 Forbidden.',
     'The login route (from Activity 2) now saves { username, role } in req.session.user. requireAdmin answers 401 when nobody is logged in, '
     '403 when the role is not admin, and otherwise calls next(). It is attached only to /admin/reports.',
     ['p10/app.js'], 'p10',
     [('p10_anonymous', 'Not logged in: 401'), ('p10_guest', 'Guest: 403 Forbidden'), ('p10_admin', 'Admin: reports shown')]),
    (11, 'Simple rate-limiting middleware',
     'Write a custom middleware (no package) that counts requests per IP in memory and returns 429 after 5 requests in 10 seconds. Apply it only to a specific route such as /search.',
     'An object stores the time of every recent request for each IP. On each request the times older than 10 seconds are removed. '
     'If 5 are left the middleware answers 429, otherwise it saves the new time and calls next(). It is used only on /search, so the home page is never limited. '
     'The curl output shows requests 1 to 5 passing, 6 to 8 blocked and the route working again after 10 seconds.',
     ['p11/app.js'], 'p11',
     [('p11_request5', '5th request: allowed'), ('p11_request6', '6th request: 429'), ('p11_home_ok', 'Home page is not limited')]),
]

for n, title, task, approach, files, out, shots in problems:
    doc.add_heading('Problem %d: %s' % (n, title), 1)
    text('Task: ' + task, italic=True)
    label('Explanation')
    text(approach)
    label('Code')
    for f in files:
        text(f)
        code(read(f))
    label('Output')
    code(read('out/%s.txt' % out))
    screenshots(shots)

props = doc.core_properties
props.author = 'Hafiz Muhammad Ibrahim Ali'
props.last_modified_by = 'Hafiz Muhammad Ibrahim Ali'
props.title = 'Lab Assignment 3 - Web Technologies'
props.subject = 'Web Technologies'
props.comments = ''
props.keywords = ''
props.revision = 1
props.created = props.modified = datetime.datetime.now()

doc.save(os.path.join(R, 'Lab_Assignment_3_Solutions.docx'))
