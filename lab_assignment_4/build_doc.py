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
        r.font.name = 'Courier New'; r.font.size = Pt(8)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')

def prep(name):
    im = Image.open(os.path.join(R, 'out', name + '.png')).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox()
    pad = 14
    box = (max(box[0]-pad, 0), max(box[1]-pad, 0), min(box[2]+pad, im.width), min(box[3]+pad, im.height))
    im = im.crop(box)
    out = Image.new('RGB', (im.width + 4, im.height + 4), (60, 60, 60))
    out.paste(im, (2, 2))
    dst = os.path.join(R, 'out', name + '_c.png')
    out.save(dst)
    return dst, out.width

def shots(names):
    for i in range(0, len(names), 2):
        row = [prep(n) for n in names[i:i+2]]
        t = doc.add_table(rows=1, cols=2)
        for cell, (path, w) in zip(t.rows[0].cells, row):
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(4)
            para.add_run().add_picture(path, width=Inches(min(3.1, w / 290)))
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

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
shots(['p1_post', 'p1_bad', 'p1_get', 'p1_put'])

heading('Problem 2: Referencing another collection', 14)
text('The Order schema (in models.js above) stores product as an ObjectId with ref: \'Product\'. The route in routes/orders.js:')
code(src('routes/orders.js'))
shots(['p2_post', 'p2_get'])

heading('Problem 3: Seed script', 14)
text('Run with node seed.js.')
code(src('seed.js'))
code(read('out/seed.txt'))
shots(['p3_list'])

heading('Problem 4: Search, filter and pagination', 14)
text('GET / now reads search (name, case-insensitive), category, page and limit (default 5), and returns a meta object next to data.')
code(src('routes/products.js')[src('routes/products.js').index("router.get('/', async"):src('routes/products.js').index("router.get('/:id'")])
shots(['p4_search', 'p4_cat', 'p4_page'])

heading('Problem 5: Role-protected delete', 14)
text('The User schema has role: admin or staff (default staff). The token carries the role. requireAdmin checks the login first, '
     'then the role, and it is added to the DELETE route only (router.delete(\'/:id\', requireAdmin, ...)).')
code(src('middleware.js'))
text('Registration and login (routes/auth.js):')
code(src('routes/auth.js'))
shots(['p5_none', 'p5_staff', 'p5_admin'])

heading('Problem 6: API versioning', 14)
text('All routers are mounted under /api/v1 in index.js, with the explanation in the comment block at the top.')
code(src('index.js'))
shots(['p6_v1', 'p6_auth', 'p6_old'])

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
