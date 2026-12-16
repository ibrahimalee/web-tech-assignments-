import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from PIL import Image, ImageChops, ImageDraw, ImageFont

R = os.path.dirname(os.path.abspath(__file__))
doc = Document(os.path.join(R, 'cover.docx'))
cp = doc.paragraphs

def set_runs(p, texts):
    for r, t in zip(p.runs, texts):
        r.text = t
    for r in p.runs[len(texts):]:
        r.text = ''

set_runs(cp[1], ['Web Technologies'])
set_runs(cp[2], ['LAB ASSIGNMENT ', '# 04'])
set_runs(cp[9], ['Submission Date: ', '16', 'th', ' December, 2026'])
set_runs(cp[10], ['Instructor: ', 'Sir Saifullah', ' Ijaz', ''])

doc.add_section(WD_SECTION.NEW_PAGE)
sec = doc.sections[-1]
sec.footer.is_linked_to_previous = False
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
    run = fp.add_run()
    run.font.size = Pt(9)
    if kind:
        el = OxmlElement('w:fldChar'); el.set(qn('w:fldCharType'), kind)
    else:
        el = OxmlElement('w:instrText'); el.set(qn('xml:space'), 'preserve'); el.text = txt
    run._r.append(el)
sec.left_margin = sec.right_margin = Inches(1)
sec.top_margin = sec.bottom_margin = Inches(0.9)

normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(4)

def heading(t, size):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(size)
    p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True

def read(path):
    with open(os.path.join(R, path), encoding='utf-8') as f:
        return f.read()

def label(t):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = True
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True

def text(t):
    doc.add_paragraph(t)

def code(t):
    for line in t.rstrip('\n').split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line if line else ' ')
        r.font.name = 'Courier New'; r.font.size = Pt(8.5)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')

def shot(name, width=5.6):
    src = os.path.join(R, 'out', name + '.png')
    im = Image.open(src).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox()
    pad = 14
    box = (max(box[0]-pad, 0), max(box[1]-pad, 0), min(box[2]+pad, im.width), min(box[3]+pad, im.height))
    dst = os.path.join(R, 'out', name + '_c.png')
    im = im.crop(box)
    bar = 56
    out = Image.new('RGB', (im.width, im.height + bar), 'white')
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, im.width, bar], fill=(222, 225, 230))
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (97, 197, 84)]):
        d.ellipse([20 + i * 36, 18, 40 + i * 36, 38], fill=c)
    d.rounded_rectangle([140, 10, im.width - 20, bar - 10], radius=16, fill='white')
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    except OSError:
        f = ImageFont.load_default()
    d.text((160, 16), 'localhost:3000', fill=(60, 60, 60), font=f)
    out.paste(im, (0, bar))
    d.rectangle([0, 0, out.width - 1, out.height - 1], outline=(40, 40, 40), width=5)
    out.save(dst)
    box = (0, 0, out.width, out.height)
    w = min(width, (box[2]-box[0]) / 150 * 1.0 + 0.5)
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(dst, width=Inches(min(6.3, (box[2]-box[0]) / 190)))
    p.paragraph_format.space_after = Pt(6)

def src(path, start=None):
    return read('app/' + path)

heading('Lab Assignment 4: Product Catalogue API', 20)
text('Stack: Node.js, Express, MongoDB with Mongoose, JWT. The example data is a table tennis shop (blades, rubbers, balls, '
     'tables, shoes). The responses in the screenshots were sent from the browser with fetch() and shown on a plain page, '
     'because a browser address bar can only send GET requests.')
label('Common files')
text('db.js (connection string, shared by index.js and seed.js):')
code(src('db.js'))
text('models.js (all three schemas):')
code(src('models.js'))

heading('Problem 1: Product catalogue model', 14)
text('The Product schema validates price and stock with min: 0. The routes below are the full CRUD set. This is the first version of '
     'GET / (plain find); Problem 4 replaces it. The DELETE route is shown with requireAdmin, which is added in Problem 5.')
code(src('routes/products.js').replace(src('routes/products.js')[src('routes/products.js').index("router.get('/', async"):src('routes/products.js').index("router.get('/:id'")],
"""router.get('/', async (req, res) => {
  const products = await Product.find();
  res.json({ success: true, data: products });
});

"""))
label('Output: POST a new rubber (201)')
shot('p1_post', 4.6)
label('Output: negative price and stock are rejected by the schema (400)')
shot('p1_bad', 5.6)
label('Output: GET one product')
shot('p1_get', 4.6)
label('Output: PUT updates the stock to 10')
shot('p1_put', 4.6)

heading('Problem 2: Referencing another collection', 14)
text('The Order schema (in models.js above) stores product as an ObjectId with ref: \'Product\'. The route in routes/orders.js:')
code(src('routes/orders.js'))
label('Output: an order is created with the product id')
shot('p2_post', 4.6)
label('Output: GET /orders/:id returns the order with the full product document')
shot('p2_get', 4.6)

heading('Problem 3: Seed script', 14)
text('Run with node seed.js.')
code(src('seed.js'))
label('Output (terminal)')
code(read('out/seed.txt'))
label('Output: the seeded products seen from the browser (one extra product was added in Problem 1 testing)')
shot('p3_list', 5.0)

heading('Problem 4: Search, filter and pagination', 14)
text('GET / now reads search (name, case-insensitive), category, page and limit (default 5), and returns a meta object next to data.')
code(src('routes/products.js')[src('routes/products.js').index("router.get('/', async"):src('routes/products.js').index("router.get('/:id'")])
label('Output: ?search=butterfly')
shot('p4_search', 5.0)
label('Output: ?category=ball')
shot('p4_cat', 5.0)
label('Output: ?page=2&limit=3')
shot('p4_page', 5.0)

heading('Problem 5: Role-protected delete', 14)
text('The User schema has role: admin or staff (default staff). The token carries the role. requireAdmin checks the login first, '
     'then the role, and it is added to the DELETE route only (router.delete(\'/:id\', requireAdmin, ...)).')
code(src('middleware.js'))
text('Registration and login (routes/auth.js):')
code(src('routes/auth.js'))
label('Output: DELETE with no token (401)')
shot('p5_none', 4.6)
label('Output: DELETE with a staff token (403 Forbidden)')
shot('p5_staff', 4.6)
label('Output: DELETE with an admin token (200)')
shot('p5_admin', 4.6)

heading('Problem 6: API versioning', 14)
text('All routers are mounted under /api/v1 in index.js, with the explanation in the comment block at the top.')
code(src('index.js'))
label('Output: the products route under /api/v1')
shot('p6_v1', 4.6)
label('Output: the auth route under /api/v1')
shot('p6_auth', 4.6)
label('Output: the old unversioned URL no longer exists (404)')
shot('p6_old', 4.6)

for sc in doc.sections:
    pb = OxmlElement('w:pgBorders'); pb.set(qn('w:offsetFrom'), 'page')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement('w:' + side)
        for k, v in (('val', 'threeDEmboss'), ('sz', '24'), ('space', '24'), ('color', '2F3C8F')):
            b.set(qn('w:' + k), v)
        pb.append(b)
    pg = sc._sectPr.find(qn('w:pgMar'))
    pg.addnext(pb)
doc.core_properties.author = 'Hafiz Muhammad Ibrahim Ali'
doc.core_properties.title = 'Web Technologies Lab Assignment 4'
doc.save(os.path.join(R, 'Lab_Assignment_4_Solutions.docx'))
