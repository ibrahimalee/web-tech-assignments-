import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

R = os.path.dirname(os.path.abspath(__file__))
doc = Document(os.path.join(R, 'cover.docx'))
cp = doc.paragraphs

def set_runs(p, texts):
    for r, t in zip(p.runs, texts):
        r.text = t
    for r in p.runs[len(texts):]:
        r.text = ''

set_runs(cp[1], ['Web Technologies'])
set_runs(cp[2], ['ASSIGNMENT', ''])
set_runs(cp[9], ['Submission Date: ', '17', 'th', ' December, 2026'])
set_runs(cp[10], ['Instructor: ', 'Sir Saifullah', ' Ijaz', ''])

doc.add_section(WD_SECTION.NEW_PAGE)
sec = doc.sections[-1]
sec.footer.is_linked_to_previous = False
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
    run = fp.add_run(); run.font.size = Pt(9)
    if kind:
        el = OxmlElement('w:fldChar'); el.set(qn('w:fldCharType'), kind)
    else:
        el = OxmlElement('w:instrText'); el.set(qn('xml:space'), 'preserve'); el.text = txt
    run._r.append(el)
sec.left_margin = sec.right_margin = Inches(1)
sec.top_margin = sec.bottom_margin = Inches(0.9)

n = doc.styles['Normal']; n.font.name = 'Calibri'; n.font.size = Pt(10.5)
n.paragraph_format.space_after = Pt(4)

def heading(t, size=14):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(size)
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True

def sub(t):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = True
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.keep_with_next = True

def text(t):
    doc.add_paragraph(t)

def code(t):
    for line in t.strip('\n').split('\n'):
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line); r.font.name = 'Courier New'; r.font.size = Pt(8.5)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')

def table(rows, widths):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tblPr = t._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + s)
        for k, v in (('val', 'single'), ('sz', '4'), ('color', '777777')):
            e.set(qn('w:' + k), v)
        b.append(e)
    tblPr.append(b)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Inches(widths[j])
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val); r.font.size = Pt(9)
            if i == 0 or j == 0:
                r.bold = True
            if i == 0:
                sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'DDE3F5')
                c._tc.get_or_add_tcPr().append(sh)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def fig(name, w, cap):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(R, 'out', name + '.png'), width=Inches(w))
    c = doc.add_paragraph(cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True; c.runs[0].font.size = Pt(9)

heading('CampusConnect Architecture Analysis', 20)
text('Examples use one running case: students registering for the Inter-Department Table Tennis Open, which has 16 player slots. '
     'Two students pressing Register for the last slot at the same moment is the failure the organizers describe.')

# ---------------- Q1
heading('Question 1: Request/response pipeline')
text('Figure 1 traces one registration (POST /events/:id/register). The red markers are the risk points discussed below.')
fig('pipeline', 6.4, 'Figure 1: Pipeline for one event registration')
sub('Flow in words')
text('The request first passes the logging middleware, then the authentication check (JWT for API calls, session for admin pages), '
     'then the router and input validation. The controller reads the event through Mongoose, checks that seats are left, creates a '
     'Registration document and lowers the seat count. The response is either JSON for the React dashboard or an EJS page for the '
     'admin side. Any thrown error ends in the central error handler.')
sub('Risk points')
text('R1: Read, check, write on the seat count. Steps 4 and 5 are separate operations. If two students request the last table '
     'tennis slot together, both reads see seatsLeft = 1, both pass the check, and both writes succeed, so the event is oversold '
     'or the count drifts. This directly matches the inconsistent seat counts organizers report. The controller depends on '
     'nothing changing between the read and the write, which is not guaranteed.')
text('R2: Two authentication mechanisms and two error styles. The same pipeline has to support JWT and sessions, so the order of '
     'middleware matters and a route mounted with the wrong one is either open or unusable. The error handler also has to guess '
     'whether to answer with JSON or HTML. A Mongoose ValidationError, a duplicate key error and a lost database connection are '
     'mapped differently on template and API routes, so the same failure shows a clean message in one place and a stack trace or '
     'blank page in the other.')
text('R3: Stale data in the student dashboard. The React dashboard keeps its own copy of the event list. After a successful '
     'registration nothing tells it that seatsLeft has changed, and a cached GET response can be served again, so the student sees '
     'an old seat count and may try to register for a full event.')
text('R4: Slow administrative pages. The EJS route loads and renders every event record in one request, and the registration '
     'check can also trigger extra queries per event. As records grow, query time and template rendering time grow with them, '
     'and the whole page is blocked until the last row is rendered.')

# ---------------- Q2
heading('Question 2: Session-based vs JWT authentication')
table([
    ['Aspect', 'Session (admin EJS pages)', 'JWT (API routes)'],
    ['Protected routes', 'Server looks up the session id cookie in a store on every request. Simple for page navigation.',
     'Server verifies the token signature and expiry, no lookup needed. Works for any client that can send a header or cookie.'],
    ['Role-based access', 'Role is kept server side, so a role change or ban takes effect immediately.',
     'Role travels as a claim inside the token, so a demoted organizer keeps the old role until the token expires.'],
    ['Statelessness', 'Stateful. Needs a shared store (for example Redis) once more than one server runs, or sticky sessions.',
     'Stateless. Any server instance can verify a token with the shared secret, which is easier to scale.'],
    ['Concurrent requests', 'Every request touches the session store, which becomes a shared point under load. Rolling sessions '
     'can overwrite each other.', 'Each request is verified on its own with no shared write, so concurrent registrations do not '
     'contend on auth.'],
    ['Main weakness', 'Cookies need CSRF protection and a session store to maintain.',
     'Tokens are hard to revoke, and storing them in localStorage exposes them to XSS.'],
], [1.25, 2.6, 2.6])
sub('Recommendation: standardize on JWT')
text('JWT should be used across the whole portal. The React dashboard and any API client already need tokens, so keeping sessions '
     'as well forces two middleware chains and two failure paths (R2). With JWT the admin EJS pages can use the same '
     'middleware by reading the token from an httpOnly, Secure, SameSite cookie, which keeps it away from client-side scripts '
     'and lets the browser send it on page navigation. To cover the weaknesses: use short-lived access tokens (about 15 minutes) '
     'with a refresh token, add a CSRF token for cookie-based form posts, and for administrators check a token version or role '
     'in the database so a removed admin loses access quickly. A single secret from the environment signs the tokens, and the '
     'server should refuse to start if it is missing. This also keeps authentication out of the seat count problem, since the '
     'auth step no longer reads or writes shared state.')

# ---------------- Q3
heading('Question 3: MongoDB/Mongoose vs PostgreSQL/Prisma')
fig('model', 6.0, 'Figure 2: Proposed relational model for events and registrations')
table([
    ['Aspect', 'MongoDB + Mongoose (current)', 'PostgreSQL + Prisma (proposed)'],
    ['Schema validation', 'Enforced by Mongoose in the application only. A min: 0 rule does not apply to $inc updates, and '
     'update queries skip validators unless runValidators is set. Other writers bypass it.',
     'Enforced by the database: NOT NULL, types, CHECK (seatsLeft >= 0), UNIQUE (userId, eventId). Every writer must obey it.'],
    ['Associations', 'ObjectId references, resolved with populate() as extra queries. No foreign key, so a registration can '
     'point to a deleted event.', 'Foreign keys and relations. Prisma include or a SQL JOIN loads an event with its registrations, '
     'and orphan rows are impossible.'],
    ['Seat count consistency', 'A single document update is atomic, but the current read then write is not. Multi-document '
     'transactions need a replica set and are easy to forget.',
     'Row locks and transactions are standard. The check and decrement can be one statement, and the constraint is a final safety net.'],
], [1.25, 2.6, 2.6])
text('Current logic (unsafe):')
code('''const event = await Event.findById(id);
if (event.seatsLeft > 0) {
  await Registration.create({ user, event: id });
  event.seatsLeft -= 1;
  await event.save();
}''')
text('Proposed logic with Prisma (one transaction, the check and decrement are a single conditional update):')
code('''await prisma.$transaction(async (tx) => {
  const r = await tx.event.updateMany({
    where: { id, seatsLeft: { gt: 0 } },
    data: { seatsLeft: { decrement: 1 } },
  });
  if (r.count === 0) throw new Error('Event is full');
  await tx.registration.create({ data: { userId, eventId: id } });
});''')
text('Conclusion: PostgreSQL with Prisma addresses the organizers\' problem better. The conditional update locks the row, so the '
     'second student for the last table tennis slot gets "Event is full" instead of an oversold event. The CHECK constraint '
     'means that even a bug elsewhere cannot push seatsLeft below zero, and the unique key stops one student registering twice. '
     'To be fair, MongoDB can also fix the race with an atomic findOneAndUpdate({ _id, seatsLeft: { $gt: 0 } }, '
     '{ $inc: { seatsLeft: -1 } }), so the cause is the non-atomic code, not MongoDB itself. The relational model is preferred '
     'because registrations and events are strongly related data, and the database enforces the rule instead of relying on '
     'developer discipline. The migration cost is real, so the atomic MongoDB update is a reasonable short-term patch.')

# ---------------- Q4
heading('Question 4: SSR (EJS) vs CSR (React)')
table([
    ['Aspect', 'Server-side rendering (EJS)', 'Client-side rendering (React)'],
    ['Authentication', 'Cookie is sent automatically with the page request, and middleware can block the page before any HTML '
     'is produced.', 'Token must be attached to each API call by the client. The server only protects the data endpoints, so the '
     'UI itself is public.'],
    ['Middleware', 'Logging, auth and error handling all run on the page request, so one chain covers the whole page.',
     'Middleware runs per API call. Each fetch needs its own error handling in the front end.'],
    ['Data fetching', 'Data is read on the server and sent inside the HTML. Always as fresh as the last load, but every '
     'change needs a reload.', 'Fetches after load and can update one part of the screen. Data can go stale unless refetched.'],
    ['Strength', 'Fast first view, simple, no heavy JavaScript.', 'Interactive, updates seats without a page reload.'],
], [1.25, 2.6, 2.6])
sub('Decision')
text('Administrative pages stay on EJS server rendering. They are internal, text and table heavy, and need the cookie and '
     'middleware protection on the page itself. The slowness there should be fixed in the data layer, not the renderer: '
     'paginate the event list, add an index on the fields used for filtering (such as date and organizer), select only the '
     'needed columns or use lean() queries, and avoid per-row queries. Rendering 25 events per page costs far less than rendering '
     'all of them.')
text('The student dashboard stays as React client rendering, because students need live interaction such as registering '
     'and seeing the count change. The staleness is fixed by making the data flow explicit: the register endpoint returns the '
     'updated event, the React state is updated from it, the event list query is invalidated or refetched after a successful '
     'registration (for example with a data library such as React Query), and the seat count endpoint is sent with '
     'Cache-Control: no-store or a very short max-age.')
text('Hybrid approach: the public event listing (for example "Upcoming: Table Tennis Open") can be rendered on the server for '
     'a fast first view, with React taking over only for the register button and seat count. This gives each section the '
     'approach that matches its job: SSR where pages are mostly read and protected by cookies, CSR where the user interacts, '
     'and neither choice is a fix for slowness or staleness by itself.')

heading('References', 12)
for r in [
    'RFC 7519, JSON Web Token (JWT). https://www.rfc-editor.org/rfc/rfc7519',
    'OWASP, Session Management Cheat Sheet. https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html',
    'Express.js, Error handling guide. https://expressjs.com/en/guide/error-handling.html',
    'MongoDB Manual, Atomicity and Transactions. https://www.mongodb.com/docs/manual/core/write-operations-atomicity/',
    'Mongoose Docs, Validation. https://mongoosejs.com/docs/validation.html',
    'PostgreSQL Documentation, Explicit Locking. https://www.postgresql.org/docs/current/explicit-locking.html',
    'Prisma Docs, Transactions and batch queries. https://www.prisma.io/docs/orm/prisma-client/queries/transactions',
    'MDN Web Docs, HTTP caching. https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching',
]:
    p = doc.add_paragraph(r, style=None); p.paragraph_format.space_after = Pt(1)
    for run in p.runs: run.font.size = Pt(9)

for sc in doc.sections:
    pb = OxmlElement('w:pgBorders'); pb.set(qn('w:offsetFrom'), 'page')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement('w:' + side)
        for k, v in (('val', 'threeDEmboss'), ('sz', '24'), ('space', '24'), ('color', '2F3C8F')):
            b.set(qn('w:' + k), v)
        pb.append(b)
    sc._sectPr.find(qn('w:pgMar')).addnext(pb)
doc.core_properties.author = 'Hafiz Muhammad Ibrahim Ali'
doc.core_properties.title = 'CampusConnect Architecture Analysis'
doc.save(os.path.join(R, 'CampusConnect_Assignment.docx'))
