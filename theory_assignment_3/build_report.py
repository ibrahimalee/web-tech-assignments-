import datetime
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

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
set_runs(cp[2], ['ASSIGNMENT 03 (THEORY)'])
set_runs(cp[9], ['Submission Date: ', '3rd December, 2026'])
set_runs(cp[10], ['Instructor: ', 'Sir Saifullah Ijaz'])
t = cp[13].add_run('Analysis of the Campus Wellness Appointment Portal (CWAP)')
t.bold = True
t.font.size = Pt(18)
t.font.color.rgb = RGBColor(0x1C, 0x35, 0x57)

doc.add_section(WD_SECTION.NEW_PAGE)
sec = doc.sections[-1]
sec.left_margin = sec.right_margin = Inches(0.9)
sec.top_margin = sec.bottom_margin = Inches(0.9)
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

normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(3)
normal.paragraph_format.line_spacing = 1.08

BLACK = RGBColor(0, 0, 0)


def heading(text, level=1):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.color.rgb = BLACK
    r.font.size = Pt({0: 16, 1: 13.5, 2: 11.5}[level])
    pf = p.paragraph_format
    pf.space_before = Pt({0: 0, 1: 12, 2: 8}[level])
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    ppr = p._p.get_or_add_pPr()
    ol = OxmlElement('w:outlineLvl')
    ol.set(qn('w:val'), str(level))
    ppr.append(ol)
    if level == 1:
        bdr = OxmlElement('w:pBdr')
        b = OxmlElement('w:bottom')
        for k, v in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '1'), ('w:color', '000000')):
            b.set(qn(k), v)
        bdr.append(b)
        ppr.append(bdr)


def add_rich(p, text, size=None):
    parts = text.split('`')
    for i, part in enumerate(parts):
        if not part:
            continue
        bold_parts = part.split('**') if i % 2 == 0 else [part]
        for j, bp in enumerate(bold_parts):
            if not bp:
                continue
            r = p.add_run(bp)
            if i % 2 == 1:
                r.font.name = 'Courier New'
                r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')
                r.font.size = Pt((size or 10.5) - 1)
            else:
                r.bold = j % 2 == 1
                if size:
                    r.font.size = Pt(size)


def para(text):
    p = doc.add_paragraph()
    add_rich(p, text)


def bullets(items):
    for it in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.15)
        p.paragraph_format.space_after = Pt(2)
        add_rich(p, '• ' + it)


def shade(el, color):
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), color)
    el.append(sh)


def code(text):
    lines = text.strip('\n').split('\n')
    tbl = doc.add_table(rows=1, cols=1)
    borders(tbl, 'A0A0A0')
    tbl.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    cell = tbl.rows[0].cells[0]
    shade(cell._tc.get_or_add_tcPr(), 'F2F2F2')
    p = cell.paragraphs[0]
    for i, line in enumerate(lines):
        r = p.add_run(line)
        r.font.name = 'Courier New'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')
        r.font.size = Pt(8.5)
        if i < len(lines) - 1:
            r.add_break()
    p.paragraph_format.space_after = Pt(0)
    gap()


def gap():
    g = doc.add_paragraph()
    g.paragraph_format.space_after = Pt(2)
    g.paragraph_format.line_spacing = 0.6


def borders(tbl, color='000000'):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + side)
        for k, v in (('w:val', 'single'), ('w:sz', '4'), ('w:space', '0'), ('w:color', color)):
            e.set(qn(k), v)
        b.append(e)
    tblPr.append(b)


def table(rows, widths, caption=None):
    if caption:
        p = doc.add_paragraph()
        r = p.add_run(caption)
        r.bold = True
        r.font.size = Pt(9.5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
    tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(tbl)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.rows[ri].cells[ci]
            cell.width = Inches(widths[ci])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            add_rich(p, ('**' + val + '**') if ri == 0 else val, size=9)
            if ri == 0:
                shade(cell._tc.get_or_add_tcPr(), 'D9D9D9')
    tbl.autofit = False
    grid = tbl._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths):
        gc.set(qn('w:w'), str(int(w * 1440)))
    lay = OxmlElement('w:tblLayout')
    lay.set(qn('w:type'), 'fixed')
    tbl._tbl.tblPr.append(lay)
    for ri, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        if ri == 0:
            trPr.append(OxmlElement('w:tblHeader'))
    gap()


heading('Assignment 3 (Theory)', 0)
para('Campus Wellness Appointment Portal (CWAP): analysis of the client-side and server-side prototype.')

# ---------------- TASK 1 ----------------
heading('Task 1: Trace and Analyze Client-Side Execution (3 Marks)')
heading('1.1 Trace of load() and summarise()', 2)
para('I used this sample data to trace the code:')
code('''const data = [
  { id: 1, status: "booked",    priority: 1,    timestamp: 1700000300000 },
  { id: 2, status: "cancelled", priority: "1",  timestamp: 1700000200000 },
  { id: 3, status: "booked",    priority: "1",  timestamp: 1700000100000 },
  { id: 4, status: "booked",    priority: true, timestamp: "2026-12-01T10:00:00Z" }];''')
table([
    ['Line in load(raw)', 'What happens', 'Value'],
    ['`state.bookings = raw;`', 'Saves a reference to the same array, not a copy', '`state.bookings === data`'],
    ['`this.getBookings()` (A)', 'Called as `bookingEngine.load(data)`, so `this` is the returned object', '`this = bookingEngine`, length 4'],
    ['`state.log.push(...)`', 'Adds a log message', '`["loaded: 4"]`'],
], [1.7, 3.3, 1.7])
para('So at (A), `this` is `bookingEngine` only when load is called with the dot. The value of `this` depends on how the '
     'function is called. In a real app the data comes from fetch, for example `.then(bookingEngine.load)`. Here load is '
     'called as a normal function, so `this` is `undefined` in strict mode or `window` otherwise, and line (A) crashes:')
code('''const load = bookingEngine.load;
load(data);
TypeError: this.getBookings is not a function''')
para('The first line already ran, so the data is saved but the log is not written. Since the module keeps its data in the '
     'closure variable `state`, line (A) should just use `state.bookings.length`. Also, load does not check that `raw` is an '
     'array, and `getBookings()` gives out the private array so other code can change it.')
table([
    ['summarise() step', 'Result'],
    ['`filter(b => b.status !== "cancelled")`', 'ids 1, 3, 4 remain (id 2 removed)'],
    ['`map(... isUrgent: b.priority == "1")`', 'id 1: `1 == "1"` true, id 3: `"1" == "1"` true, id 4: `true == "1"` true'],
    ['`sort((a, b) => b.timestamp - a.timestamp)`', 'id 4 has a string timestamp, so the subtraction gives `NaN` and the order is not reliable. The sort is not needed because reduce only counts'],
    ['`reduce(...)`', '`{ total: 3, urgent: 3 }`'],
], [2.6, 4.1])

heading('1.2 Value returned by formatSlot()', 2)
para('`formatSlot()` always returns `null`. The steps are:')
bullets([
    '`formatted` is set to `null`.',
    '`setTimeout` gives the callback to the browser timer and returns straight away. A delay of 0 only means "as soon as possible".',
    '`return formatted` runs at once, so `null` is returned.',
    'The event loop runs the callback from the task queue only after the call stack is empty. By then the function has already returned, so the new value is never used.',
])
code('''console.log("returned:", bookingEngine.formatSlot(1700000300000));
returned: null
timer ran: 11/14/2023, 10:18:20 PM''')
para('Formatting a date does not need to be asynchronous, so the function should just be '
     '`return new Date(timestamp).toLocaleString();`.')

heading('1.3 priority as a number and as a string', 2)
table([
    ['b.priority', '`== "1"`', '`=== "1"`', 'Reason'],
    ['`1` (number)', 'true', 'false', '`"1"` is converted to the number 1'],
    ['`"1"` (string)', 'true', 'true', 'same type and value'],
    ['`true`', 'true', 'false', 'both sides become 1'],
    ['`"01"` (string)', 'false', 'false', 'compared as text'],
    ['`2`', 'false', 'false', 'different value'],
], [1.5, 1.3, 1.3, 2.6])
para('With `==`, the number 1 and the string "1" give the same result, so the code looks correct. But it also treats `true` '
     'as urgent, and it hides the fact that the server and client use different types. If we only change it to `===`, '
     'bookings with the number 1 will no longer be counted as urgent. The better solution is to store priority as a number '
     'on the server and use `Number(b.priority) === 1` on the client.')

heading('1.4 cancelBooking, hoisting, scope and TDZ', 2)
para('JavaScript looks for `cancelBooking` when the button is clicked, not when the listener is added. It searches the '
     'function scope, then the script scope, then the global scope.')
table([
    ['Where cancelBooking is', 'What happens on click'],
    ['Not declared anywhere (this snippet)', '`ReferenceError: cancelBooking is not defined`. `preventDefault()` already ran, so nothing happens and no request is sent'],
    ['`function` declaration in another normal script', 'It is hoisted to global scope, so it works'],
    ['`let`/`const` in another normal script', 'Works after that script has loaded'],
    ['`const cancelBooking` lower down in this file', 'It is in the temporal dead zone until that line runs. Clicks happen later, so it works'],
    ['Inside an ES module without import', 'Module scope is private, so `ReferenceError`'],
], [2.4, 4.3])
para('The event delegation idea is correct, because one listener on `#booking-list` handles clicks from all rows, even rows '
     'added later. But in this code it does not work, because `cancelBooking` is not declared. There are also two smaller '
     'problems: if the user clicks an icon inside the button, `event.target` is the icon and the class check fails '
     '(`event.target.closest(".btn-cancel")` fixes this), and if the script runs before the list is loaded, `el` is `null`.')

heading('1.5 Email regular expression', 2)
para('The pattern is `/^(\\w+)@(\\w+)\\.(com|edu)$/`.')
table([
    ['Input', 'Result', 'Reason'],
    ['`student@uni.edu`', 'Pass', 'matches word @ word .edu'],
    ['`student.name@uni.com`', 'Fail', '`\\w` does not include the dot in "student.name"'],
    ['`student@sub.uni.edu`', 'Fail', 'only one word is allowed between @ and .edu'],
], [1.9, 0.7, 4.1])
para('This regex is not suitable for campus emails. It rejects real addresses with dots, hyphens, sub-domains or capital '
     'letters, and it accepts any domain, for example `abc@gmail.com`. A better pattern would be '
     '`/^[a-z0-9._%+-]+@(?:[a-z0-9-]+\\.)*uni\\.edu$/i`. Even then, this is only a check for the user\'s convenience. '
     'The server must validate the email again, because client code can be bypassed.')

# ---------------- TASK 2 ----------------
heading('Task 2: Analyze Client-Server Interaction and HTTP Semantics (3 Marks)')
heading('2.1 Analysis of each step', 2)
table([
    ['Step', 'Request', 'Response', 'Cause in code'],
    ['1', '`GET /api/bookings?studentId=42`, no session cookie, no body', '302 with JSON error, no Location', '`req.cookies.sessionId` is undefined, so `res.status(302).json(...)` runs'],
    ['2', '`POST /api/bookings`, JSON body `{studentId:42, slotId:"S-19", priority:1}`', '200, text "Booking created"', 'No login check on POST, `priority` changed to `true`, `db.insert` not awaited, `res.send()` uses 200 by default'],
    ['3', 'Two `POST /api/bookings/cancel` requests, same slot', 'Both 200 in 2 ms', 'This route is not in the given code, so it must be handled somewhere else, and it does not check if the booking is already cancelled'],
    ['4', '`GET /api/bookings?studentId=42` with session cookie', '200 with rows', 'Cookie exists, query is built from the URL, `res.json(rows)`'],
], [0.4, 2.3, 1.4, 2.6])
para('The code also needs `cookie-parser` for `req.cookies` and `express.json()` for `req.body`. These are not shown in the code.')

heading('2.2 302 status with a JSON body', 2)
para('According to RFC 9110, 302 Found means the resource is temporarily at another URL, and the server should send that URL '
     'in the `Location` header. Here there is no `Location` header, so the browser has nowhere to go. At the same time, the '
     'body says the user is not logged in, which is not what 302 means. For a redirect to work, the response must include '
     '`Location: /login`, and then the browser follows it automatically.')
table([
    ['Option', 'Status', 'Header', 'Body'],
    ['Prototype', '302', 'none', '`{"error":"Login required"}`'],
    ['Page redirect', '302', '`Location: /login`', 'not needed'],
    ['API (best here)', '401 Unauthorized', '`WWW-Authenticate`', '`{"error":"Login required"}`'],
], [1.5, 1.4, 1.8, 2.0])
para('Since this is an API used by fetch, 401 is the correct choice. The client can then send the user to the login page.')

heading('2.3 studentId in the SQL query', 2)
para('The value of `studentId` is taken from the URL and joined directly into the SQL string. This allows SQL injection. '
     'For example, `?studentId=\' OR \'1\'=\'1` makes the query `WHERE studentId = \'\' OR \'1\'=\'1\'`, which returns '
     'every booking. Even without injection, a student can change the URL to `studentId=43` and see another student\'s '
     'bookings. This explains why one student\'s history was visible to another. The fix is to use a parameterised query '
     'and take the student id from the session, not the URL:')
code('''db.query("SELECT id, slotId, status, priority FROM bookings WHERE studentId = ?",
         [req.session.user.id])''')

heading('2.4 Two successful cancels', 2)
para('When the student clicks Cancel twice quickly, the click handler runs twice and two requests are sent. The client does '
     'not disable the button, but that is not the main issue. The server should see that the booking is already cancelled '
     'and reject the second request. Since both requests succeed in 2 ms, the server is not checking the booking status '
     'and is probably replying before the database finishes, just like the POST route.')
para('So this is a server-side problem. Disabling the button on the client helps the user, but it cannot stop two tabs or '
     'requests sent with other tools. The server should only cancel a booking that is still active:')
code('''UPDATE bookings SET status = 'cancelled'
WHERE id = ? AND studentId = ? AND status = 'booked'
-- if no row is updated, return 409 Conflict''')

heading('2.5 Response of step 2', 2)
table([
    ['', 'Prototype', 'RESTful API'],
    ['Status code', '200 OK', '201 Created'],
    ['Header', 'none', '`Location: /api/bookings/981`'],
    ['Body', 'text "Booking created"', 'JSON of the new booking (id, slotId, status, priority)'],
    ['When sent', 'before the insert finishes', 'after the insert succeeds, otherwise 400, 409 or 500'],
], [1.3, 2.2, 3.2])
para('RFC 9110 says 201 Created should be used when a new resource is created, and the `Location` header tells the client '
     'where it is. The prototype always says "Booking created", even if the insert fails or the slot is already taken. '
     'This is one reason students got wrong booking confirmations.')

# ---------------- TASK 3 ----------------
heading('Task 3: Analyze Server-Side Validation, Sessions, and State Management (2 Marks)')
heading('3.1 priority coercion and Content-Type', 2)
table([
    ['req.body.priority', '`== 1`', 'Saved as'],
    ['`1`, `"1"`, `"01"`, `" 1 "`, `true`, `[1]`', 'true', '`true`'],
    ['`2`, `"high"`, missing', 'false', 'unchanged'],
], [3.0, 0.8, 2.9])
para('Because of `==`, many different values become `true`, while others are saved as they are. The database ends up with '
     'a mix of booleans, numbers and strings. The server also does not check the Content-Type, so it accepts form data where '
     'every value is a string. Finally, it saves the whole body without checking it. Example request:')
code('''POST /api/bookings HTTP/1.1
Content-Type: application/x-www-form-urlencoded
Cookie: sessionId=anything

studentId=43&slotId=S-19&priority=01&status=confirmed''')
para('Here `"01" == 1` is true, so priority is saved as `true`. The booking is made for student 43 by someone else, the '
     'client sets its own status, and the server still replies "Booking created". To fix this, the server should only accept '
     'JSON (otherwise 415), check that priority is a whole number such as 1, 2 or 3, save only allowed fields, take the '
     'student id from the session and return 201 only after the insert succeeds.')

heading('3.2 Cookies, sessions and cross-student visibility', 2)
para('Normally the cookie only holds a random session id, and the server keeps a session store that links this id to the '
     'user and their role. The prototype has no session store. It only checks that a `sessionId` cookie exists, so any value '
     'works, and then it trusts the `studentId` in the URL.')
table([
    ['Attribute', 'Purpose', 'Problem if missing'],
    ['HttpOnly', 'JavaScript cannot read the cookie', 'an XSS script can steal the session'],
    ['Secure', 'cookie is sent only over HTTPS', 'the app runs on plain HTTP, so the cookie can be seen on the network'],
    ['SameSite', 'cookie is not sent from other websites', 'another site can make the browser cancel or book (CSRF)'],
], [1.2, 2.5, 3.0])
para('The main reason one student could see another\'s history is that the server uses the `studentId` from the URL '
     'instead of the logged-in user. Other causes are the weak cookie check, SQL injection, and shared lab computers where '
     'responses are cached and sessions do not expire.')
para('The trust boundary is between the browser and the server. Everything from the browser, such as the URL, body, '
     'headers and cookies, can be changed by the user. The weakest point is the GET route, because the client decides '
     'whose bookings are returned.')

heading('3.3 Sessions vs tokens', 2)
table([
    ['Point', 'Session + cookie', 'Token (JWT)'],
    ['Revocation', 'easy, delete the session on the server', 'hard, token stays valid until it expires'],
    ['Scalability', 'needs a shared store like Redis for many servers', 'any server can check the token'],
    ['CSRF', 'cookie is sent automatically, so CSRF protection is needed', 'token is added manually, so no CSRF'],
    ['XSS', 'HttpOnly cookie cannot be read by scripts', 'token in localStorage can be stolen'],
], [1.2, 2.75, 2.75])
para('For CWAP I would choose sessions with an HttpOnly, Secure and SameSite cookie. It is a single university website with '
     'a moderate number of users, and it holds private wellness data. Being able to log a user out immediately is more '
     'important here than stateless scaling.')

heading('3.4 Authentication and authorization', 2)
para('Authentication checks who the user is. Authorization checks what that user is allowed to do. The line '
     '`if (!session)` only checks that a cookie exists, so it is not even proper authentication. There is no authorization '
     'at all: no role check and no check that the booking belongs to the user. The POST route has no check of any kind.')
table([
    ['Role', 'Effect of the missing check'],
    ['Student', 'can view, create or cancel bookings of other students'],
    ['Counsellor', 'availability routes are not protected, so anyone could change them, and counsellors could see all students'],
    ['Administrator', 'admins should only see summaries, but without role checks students could reach admin data and admins could see private records'],
], [1.2, 5.5])
code('''app.get("/api/bookings", requireLogin, requireRole("student"), listOwnBookings);
app.get("/api/admin/summary", requireLogin, requireRole("admin"), getSummary);''')

# ---------------- TASK 4 ----------------
heading('Task 4: Analyze Routing, Error Handling, and Data Flow Across Tiers (2 Marks)')
heading('4.1 Methods and status codes', 2)
table([
    ['Case', 'Prototype', 'Correct design'],
    ['Get bookings', '`GET /api/bookings?studentId=42`', '`GET /api/bookings`, user from session'],
    ['Create booking', '`POST`, returns 200', '`POST /api/bookings`, returns 201'],
    ['Cancel booking', '`POST /api/bookings/cancel`', '`PATCH /api/bookings/:id` or `DELETE /api/bookings/:id`'],
    ['Double booking', 'accepted', '409 Conflict'],
    ['Not logged in', '302 without Location', '401 Unauthorized'],
    ['No permission', 'not checked', '403 Forbidden'],
    ['Invalid data', 'accepted', '400 Bad Request'],
    ['Unknown route', 'default HTML page', '404 JSON response'],
    ['Database error', 'no response', '500 Internal Server Error'],
], [1.4, 2.4, 2.9])

heading('4.2 The .catch branch', 2)
para('`.catch(err => console.log(err))` only prints the error on the server. It does not send any response and does not call '
     '`next(err)`. So when `db.query` fails, the client gets nothing. The fetch request stays pending, the page keeps loading, '
     'and the user sees no error message until the browser or a proxy times out. In the POST route, `db.insert` is not '
     'awaited at all, so a database error there can crash the whole Node server.')
para('A better approach is one central error handler that all routes use:')
code('''const wrap = fn => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

app.get("/api/bookings", requireLogin, wrap(async (req, res) => {
  res.json(await getBookings(req.session.user.id));
}));

app.use((req, res) => res.status(404).json({ error: "Not found" }));

app.use((err, req, res, next) => {
  console.error(req.method, req.path, err);
  res.status(err.status || 500).json({ error: "Something went wrong" });
});''')
para('This is easier to maintain because every error is handled in one place and the client always gets the same JSON '
     'format. It is easier to debug because the log shows the route and the full error, while the user does not see '
     'internal details.')

heading('4.3 Data flow from DOM to summarise()', 2)
doc.add_picture(os.path.join(R, 'flow.png'), width=Inches(6.4))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
add_rich(cap, 'Figure 1: Client-server flow of CWAP. Problems are marked in red.', size=9)
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
table([
    ['Stage', 'Missing or incorrect'],
    ['DOM event', '`cancelBooking` not declared, `event.target` may be a child element, `dataset.id` not checked'],
    ['Fetch API', 'must set method, Content-Type and JSON body; fetch does not fail on 4xx/5xx, so `res.ok` must be checked'],
    ['Express route', 'only checks that a cookie exists, no role or owner check, no Content-Type check'],
    ['Validation', '`studentId` not checked, POST body saved without checking'],
    ['SQL query', 'string concatenation (SQL injection), `SELECT *` returns all columns'],
    ['Response', 'POST sends plain text, so `res.json()` fails; priority has mixed types; dates come as strings'],
    ['load()', 'no array check, `this` is lost in callbacks'],
    ['summarise()', '`==` coercion, `NaN` in sort with string dates'],
], [1.4, 5.3])

heading('4.4 preventDefault(), stopPropagation() and server validation', 2)
para('`preventDefault()` stops the browser\'s default action, such as following a link or submitting a form. '
     '`stopPropagation()` stops the event from bubbling up to parent elements. If it were used inside a child element, the '
     'click would never reach `#booking-list` and delegation would stop working. Both of these only affect the browser. '
     'They do not protect the server, because anyone can send a request directly:')
code('''curl -X POST http://localhost:3000/api/bookings \\
     -H "Cookie: sessionId=x" -H "Content-Type: application/json" \\
     -d '{"studentId":43,"slotId":"S-19","priority":"01"}\'''')
para('Since client input can never be trusted, the server must always check:')
bullets([
    'that the user is logged in with a valid session',
    'that the user has the right role and owns the booking',
    'the Content-Type, required fields and data types (priority must be 1, 2 or 3)',
    'that the slot exists and is free, to prevent double booking',
    'that only an active booking can be cancelled',
    'the email format, CSRF protection and request limits',
])
para('To sum up, the wrong confirmations come from both sides: the server always replies with success and does not validate '
     'data, and the client hides type problems with `==`. The cross-student visibility is a server-side problem, mainly '
     'because the server trusts the `studentId` in the URL.')

heading('References', 1)
bullets([
    'RFC 9110, HTTP Semantics, https://www.rfc-editor.org/rfc/rfc9110',
    'MDN Web Docs, JavaScript (this, event loop, setTimeout, equality, let and TDZ, events, regular expressions, Fetch API, Set-Cookie), https://developer.mozilla.org',
    'OWASP Cheat Sheet Series (SQL Injection Prevention, Session Management, CSRF Prevention, Input Validation, Error Handling), https://cheatsheetseries.owasp.org',
    'Express.js Error Handling, https://expressjs.com/en/guide/error-handling.html',
])

props = doc.core_properties
props.author = 'Hafiz Muhammad Ibrahim Ali'
props.last_modified_by = 'Hafiz Muhammad Ibrahim Ali'
props.title = 'Assignment 3 (Theory) - Web Technologies'
props.subject = 'Web Technologies'
props.comments = ''
props.keywords = ''
props.revision = 1
props.created = props.modified = datetime.datetime.now()

doc.save(os.path.join(R, 'FA24-BCS-031_Assignment3_Theory_WebTech.docx'))
