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


heading('Assignment 3 (Theory): CWAP Technical Report', 0)
para('This report analyses the CWAP prototype for CLO-3. The JavaScript traces below were checked by running the given '
     '`bookingEngine` code in Node.js v22 with a small sample data set. Section numbers follow the bullets of each task.')

# ---------------- TASK 1 ----------------
heading('Task 1: Trace and Analyze Client-Side Execution (3 Marks)')
heading('1.1 Trace of load() and summarise(), value of this at (A)', 2)
para('Sample data used for the trace (id 4 has the boolean priority the server stores, see Task 3):')
code('''const data = [
  { id: 1, status: "booked",    priority: 1,    timestamp: 1700000300000 },
  { id: 2, status: "cancelled", priority: "1",  timestamp: 1700000200000 },
  { id: 3, status: "booked",    priority: "1",  timestamp: 1700000100000 },
  { id: 4, status: "booked",    priority: true, timestamp: "2026-12-01T10:00:00Z" }];''')
table([
    ['Line in load(raw)', 'What happens', 'Value'],
    ['`state.bookings = raw;`', 'Stores a reference to the caller\'s array, no copy and no type check', '`state.bookings === data`'],
    ['`this.getBookings()` (A)', 'Called as `bookingEngine.load(data)`, so `this` is the object returned by the IIFE', '`this = bookingEngine`, length 4'],
    ['`state.log.push(...)`', 'Appends a log string', '`["loaded: 4"]`'],
], [1.7, 3.3, 1.7])
para('**Why load() does not behave as intended.** `this` is decided by the call site, not by where `load` is written. Data '
     'normally arrives through a callback, for example `fetch(url).then(r => r.json()).then(bookingEngine.load)`. '
     'There `load` is called as a plain function, so `this` is `undefined` (strict mode or modules) or `window` (sloppy mode). '
     'Both throw at (A). Running it detached in Node gave:')
code('''const load = bookingEngine.load;  load(data);
TypeError: this.getBookings is not a function''')
para('The assignment on the line before (A) has already run, so the data is half loaded, the log entry is missing and the promise '
     'rejects. The rest of the module uses the closure variable `state`, so (A) should simply be `state.bookings.length`. '
     'Two more defects: `getBookings()` returns the private array, so any caller can mutate it, and a non-array payload such as '
     '`{ rows: [...] }` is accepted and logged as `"loaded: undefined"`.')
table([
    ['summarise() stage', 'Result on sample data'],
    ['`filter(b => b.status !== "cancelled")`', 'ids 1, 3, 4 (id 2 removed). Case-sensitive: `"Cancelled"` would pass'],
    ['`map(... isUrgent: b.priority == "1")`', 'id 1: `1 == "1"` true; id 3: `"1" == "1"` true; id 4: `true == "1"` true'],
    ['`sort((a, b) => b.timestamp - a.timestamp)`', 'id 4 has a string timestamp, `"2026-..." - number` is `NaN`, so the comparator is inconsistent. The sort is also wasted work because reduce only counts'],
    ['`reduce(...)`', '`{ total: 3, urgent: 3 }` (verified in Node)'],
], [2.6, 4.1])

heading('1.2 Value returned by formatSlot()', 2)
para('`formatSlot()` always returns `null`. Execution order:')
bullets([
    '`formatted = null` is created on the call stack.',
    '`setTimeout(cb, 0)` hands the callback to the timer API and returns an id at once. The delay is a minimum, not a guarantee.',
    '`return formatted` runs synchronously, so the caller receives `null`.',
    'Only after the call stack is empty (and microtasks are drained) does the event loop take `cb` from the task (macrotask) queue. '
    'It assigns the closure variable, but nobody reads it any more.',
])
code('''console.log("returned:", bookingEngine.formatSlot(1700000300000));
returned: null
timer ran: 11/14/2023, 10:18:20 PM      <- printed later, value lost''')
para('Formatting a date is synchronous, so the fix is `return new Date(timestamp).toLocaleString();`. If work were truly '
     'asynchronous the function would have to return a Promise and the caller would `await` it. The `timer` variable is unused.')

heading('1.3 priority as number vs string, == vs ===', 2)
table([
    ['b.priority', '`b.priority == "1"`', '`b.priority === "1"`', 'Reason'],
    ['`1` (number)', 'true', 'false', '`"1"` is converted to number 1'],
    ['`"1"` (string)', 'true', 'true', 'same type, same value'],
    ['`true` (server output)', 'true', 'false', '`true` becomes 1, `"1"` becomes 1'],
    ['`"01"` (string)', 'false', 'false', 'both strings, compared as text'],
    ['`2`', 'false', 'false', 'different values'],
], [1.5, 1.3, 1.3, 2.6])
para('With `==` the pipeline gives the same urgent count for `1` and `"1"`, so it seems to work, but it also counts the '
     'boolean `true` and rejects `"01"`. The loose comparison hides a type mismatch between client and server instead of exposing it. '
     'Changing only to `===` would make every JSON number `1` non-urgent (urgent count 0). The correct fix is to normalise at the '
     'boundary: the server stores priority as an integer, and the client uses `Number(b.priority) === 1` (MDN, Equality comparisons and sameness).')

heading('1.4 cancelBooking: hoisting, scope, TDZ and event delegation', 2)
para('The identifier `cancelBooking` is resolved when the click handler runs, not when the listener is attached. The lookup '
     'goes from the handler scope to the script or module scope and then to the global scope.')
table([
    ['Where cancelBooking is defined', 'Result on click'],
    ['Nowhere (as in the snippet)', '`ReferenceError: cancelBooking is not defined`. It is thrown after `preventDefault()`, so the click does nothing and no request is sent'],
    ['`function cancelBooking(){}` in another classic script', 'Declaration is hoisted to the global object, call works'],
    ['`let/const` in another classic script', 'Shared global lexical scope, works once that script has run'],
    ['`const cancelBooking = ...` later in this file', 'Binding is hoisted but in the TDZ until that line runs. Clicks happen after the script finishes, so it works, but calling it during setup throws "Cannot access before initialization"'],
    ['Inside an ES module, not imported here', 'Module scope is private, `ReferenceError`'],
], [2.4, 4.3])
para('**Delegation.** One listener on `#booking-list` is correct in principle, because clicks bubble up and rows added later '
     'are covered. It fails in these cases: (1) `event.target` is the innermost element, so a click on an icon or `<span>` inside '
     'the button fails the `classList` test (use `event.target.closest(".btn-cancel")`); (2) if the script runs before the list '
     'exists, `el` is `null` and `addEventListener` throws `TypeError` (use `defer`); (3) `dataset.id` is an unchecked string. '
     'Conclusion: as given, the pattern does not work because `cancelBooking` is undeclared.')

heading('1.5 Regular expression /^(\\w+)@(\\w+)\\.(com|edu)$/', 2)
table([
    ['Input', 'Result', 'Reason'],
    ['`student@uni.edu`', 'Pass', 'groups: `student`, `uni`, `edu`'],
    ['`student.name@uni.com`', 'Fail', '`\\w` is `[A-Za-z0-9_]`, the dot in the local part is not allowed'],
    ['`student@sub.uni.edu`', 'Fail', 'only one domain label `(\\w+)` is allowed before `.com|.edu`'],
    ['`Student@UNI.EDU` (extra)', 'Fail', 'no `i` flag, `EDU` is not matched'],
    ['`x_1@gmail.com` (extra)', 'Pass', 'any domain is accepted'],
], [1.9, 0.7, 4.1])
para('The expression is not appropriate. It rejects valid campus addresses (dotted names, hyphens, sub-domains, upper case) and '
     'accepts non-campus addresses, so it fails in both directions. A closer client check is '
     '`/^[a-z0-9._%+-]+@(?:[a-z0-9-]+\\.)*uni\\.edu$/i`, but this is only a usability aid. The real check belongs on the server, '
     'ideally through the university login (SSO), because client code can be bypassed (Task 4.4).')

# ---------------- TASK 2 ----------------
heading('Task 2: Analyze Client-Server Interaction and HTTP Semantics (3 Marks)')
heading('2.1 Request/response analysis of each step', 2)
table([
    ['Step', 'Request (method, URL, query, headers, body)', 'Response', 'Cause in code'],
    ['1', '`GET /api/bookings`, query `studentId=42`, no `sessionId` cookie, no body', '302, JSON `{"error":"Login required"}`, no Location', '`req.cookies.sessionId` is undefined, so `res.status(302).json(...)` runs'],
    ['2', '`POST /api/bookings`, `Content-Type: application/json`, body `{studentId:42, slotId:"S-19", priority:1}`', '200, `text/html`, "Booking created"', 'POST has no session check; `priority == 1` turns 1 into `true`; `db.insert` is not awaited; `res.send(string)` defaults to 200 and text/html'],
    ['3', 'Two `POST /api/bookings/cancel`, about 1 ms apart, same slot, cookie sent', 'Both 200 within 2 ms', 'No such route in the excerpt (Express would answer 404 "Cannot POST"), so the handler exists elsewhere and does no state check (2.4)'],
    ['4', '`GET /api/bookings?studentId=42` with `Cookie: sessionId=...`', '200, JSON rows', 'Cookie present, SQL built from the query string, `res.json(rows)`'],
], [0.4, 2.3, 1.4, 2.6])
para('Both handlers also depend on middleware not shown: `req.cookies` needs `cookie-parser` and `req.body` needs `express.json()`. '
     'Without them step 1 crashes with `TypeError` (500) and step 2 inserts `undefined`.')

heading('2.2 302 status with a JSON error body', 2)
para('RFC 9110 (Section 15.4.3) defines 302 Found as "the target resource resides temporarily under a different URI", and the server '
     'SHOULD send a `Location` header with that URI. The prototype sends no `Location`, so there is nowhere to redirect, while the '
     'body says the real problem is missing authentication. The status and the body contradict each other. A redirect is only '
     'meaningful when `Location` is present: the browser (or `fetch` with `redirect: "follow"`) then requests that URL and the '
     'script never sees the 302 at all.')
table([
    ['Option', 'Status', 'Headers', 'Body', 'Use'],
    ['Prototype', '302', 'none', '`{"error":"Login required"}`', 'contradictory, unusable'],
    ['Meaningful redirect', '302 or 303', '`Location: /login?returnTo=/bookings`', 'optional HTML', 'full page navigation'],
    ['Correct for this API', '401', '`WWW-Authenticate` (RFC 9110 15.5.2)', '`{"error":"AUTH_REQUIRED"}`', 'fetch calls; client then shows the login page'],
], [1.3, 0.8, 2.0, 1.5, 1.1])

heading('2.3 studentId in the SQL query', 2)
para('**Defect:** untrusted query-string text is concatenated into SQL. **Consequence 1, SQL injection:** '
     '`?studentId=\' OR \'1\'=\'1` produces `WHERE studentId = \'\' OR \'1\'=\'1\'` and returns every booking. **Consequence 2, '
     'IDOR:** even without injection, a logged-in student can send `studentId=43` and read another student\'s counselling history, '
     'which matches the reported cross-student visibility. **Correction:** use a parameterised query, take the identity from the '
     'server session, and select only needed columns (OWASP SQL Injection Prevention Cheat Sheet, Option 1).')
code('''db.query("SELECT id, slotId, status, priority, startsAt FROM bookings WHERE studentId = ?",
         [req.session.user.id])''')

heading('2.4 Step 3: two successful cancels for the same slot', 2)
para('Trace: each click runs the handler, which calls `cancelBooking(id)` and sends an independent request. Nothing on the client '
     'disables the button, so two requests leave. On the server, any correct handler would find the booking already cancelled on '
     'the second request. Both returned success in 2 ms, which shows the handler neither checks the current state atomically nor '
     'waits for the database (the same pattern as the POST handler, which replies before `db.insert` finishes). If cancelling also '
     'releases the slot, the second cancel can release a slot another student has just rebooked, producing wrong confirmations.')
para('**Conclusion: a server-side problem.** The client can add a disabled state as a usability improvement, but it cannot prevent '
     'two tabs, retries or scripted requests. Only the server sees all requests, so it must enforce the rule with a conditional update:')
code('''UPDATE bookings SET status = 'cancelled'
WHERE id = ? AND studentId = ? AND status = 'booked'
-- affectedRows 1 -> 200/204, affectedRows 0 -> 409 Conflict (or 404 if no such booking)''')

heading('2.5 Categorising the step 2 response', 2)
table([
    ['Aspect', 'Prototype', 'RESTful creation', 'Justification'],
    ['Status', '200 OK', '201 Created', 'RFC 9110 15.3.2: a new resource was created'],
    ['Header', 'only `Content-Type: text/html`', '`Location: /api/bookings/981`, `Content-Type: application/json`', 'Location identifies the new resource'],
    ['Body', 'plain text "Booking created"', 'JSON of the booking: id, slotId, status, priority, startsAt', 'client can show and store real data'],
    ['Timing', 'sent before insert ends', 'sent after insert succeeds; else 400, 409 or 500', 'avoids false confirmations'],
], [0.8, 1.6, 2.3, 2.0])
para('Category: an RPC-style acknowledgement, not a RESTful resource creation. It is also an unconditional confirmation: it is sent '
     'even if the slot is taken or the insert fails, which directly explains the incorrect booking confirmations.')

# ---------------- TASK 3 ----------------
heading('Task 3: Analyze Server-Side Validation, Sessions, and State Management (2 Marks)')
heading('3.1 priority coercion and missing Content-Type check', 2)
table([
    ['req.body.priority', '`== 1`', 'Stored value'],
    ['`1`, `"1"`, `"01"`, `" 1 "`, `"1.0"`, `[1]`, `true`', 'true', '`true` (boolean)'],
    ['`2`, `"high"`, missing', 'false', 'unchanged: `2`, `"high"`, `undefined`'],
], [3.0, 0.8, 2.9])
para('The column therefore receives booleans, numbers and strings. `express.json()` parses only `application/json`; with any other '
     'Content-Type the body is `{}` or comes from another parser as strings, and the handler still inserts whatever it got and '
     'answers "Booking created". It also inserts the whole body (mass assignment), so the client controls every column. Request that triggers the defect:')
code('''POST /api/bookings HTTP/1.1
Content-Type: application/x-www-form-urlencoded
Cookie: sessionId=anything

studentId=43&slotId=S-19&priority=01&status=confirmed''')
para('Result: `"01" == 1` is true so priority is stored as `true`, the booking is created for student 43 by someone else, `status` '
     'is set by the client, S-19 may already be taken, and the response is still 200 "Booking created". **Fix:** reject non-JSON with '
     '415 (RFC 9110 15.5.16), validate a schema (priority is an integer in {1, 2, 3}, slotId matches `S-\\d+`), whitelist fields, take '
     'studentId from the session, check slot availability in a transaction, await the insert and return 201.')

heading('3.2 Cookies, attributes, session store and the trust boundary', 2)
para('A session cookie should carry only a random ID; the server-side session store maps that ID to `{ userId, role, expiry }`. '
     'The prototype has no store. It only checks that some `sessionId` exists (any value such as `sessionId=x` passes) and then '
     'trusts `studentId` from the URL.')
table([
    ['Attribute', 'Protects against', 'Effect for CWAP'],
    ['HttpOnly', 'JavaScript reading the cookie after XSS', 'without it an injected script can steal a session and replay it'],
    ['Secure', 'cookie sent over plain HTTP', 'the app listens on plain HTTP :3000, so the cookie is visible on campus Wi-Fi'],
    ['SameSite=Lax/Strict', 'cross-site requests carrying the cookie (CSRF)', 'without it a malicious page can trigger bookings or cancels'],
], [1.3, 2.2, 3.2])
para('**Causes of cross-student visibility, most likely first:** (1) identity taken from the query string (IDOR); (2) presence-only '
     'cookie check; (3) SQL injection; (4) stealable cookies; (5) on shared lab PCs, personal JSON sent without '
     '`Cache-Control: no-store` and sessions without logout or expiry, so the next user can briefly see the previous history.')
para('**Trust boundary.** Everything on the browser side (DOM, JavaScript, cookies, URL, headers, body) is controlled by the user and '
     'untrusted. The server must authenticate, authorise and validate; the database is trusted. The weakest point is the GET handler '
     'line that uses client-supplied `studentId` both as the identity and as SQL code: the access-control decision is effectively '
     'made by the client.')

heading('3.3 Cookie/session state vs token-based authentication', 2)
table([
    ['Trade-off', 'Server session + cookie', 'Token (JWT bearer)'],
    ['Revocation', 'immediate: delete the session (logout, staff leaves)', 'valid until expiry; needs a denylist or short life plus refresh tokens'],
    ['Scalability', 'needs a shared store (e.g. Redis) for several servers', 'stateless, any server verifies the signature'],
    ['CSRF exposure', 'cookie sent automatically, needs SameSite and a CSRF token', 'header is not sent automatically, no CSRF'],
    ['XSS exposure', 'HttpOnly cookie cannot be read by scripts', 'token in localStorage can be read by any injected script'],
    ['Complexity', 'simple with express-session', 'key management, algorithm and expiry pitfalls'],
], [1.2, 2.75, 2.75])
para('**Choice: server-side sessions** with an `HttpOnly; Secure; SameSite=Lax` cookie, session ID regeneration at login and an idle '
     'timeout. CWAP is one web application for one university with moderate traffic, and it holds sensitive wellness data, so instant '
     'revocation and keeping credentials away from scripts matter more than stateless scaling. Tokens become reasonable only if a '
     'mobile app or third-party API clients are added later.')

heading('3.4 Authentication vs authorization', 2)
para('**Authentication** answers "who is this user?" by validating a credential or session. **Authorization** answers "may this user '
     'do this to this resource?" using role and ownership. `if (!session)` is not even full authentication, because it checks only '
     'presence, not validity. The missing checks are a session lookup, then a role check, then an ownership check (`booking.studentId === '
     'req.session.user.id`). The POST route has no check at all.')
table([
    ['Role', 'Consequence of the missing checks'],
    ['Student', 'reads any student\'s history and creates or cancels bookings for others'],
    ['Counsellor', 'no route is restricted to counsellors, so any user could change availability; a counsellor could also read all students instead of only their own clients'],
    ['Administrator', 'admins need aggregated usage summaries only; without role checks students could reach admin data, and admins receive raw counselling records, which breaks data minimisation'],
], [1.2, 5.5])
code('''app.get("/api/bookings", requireSession, requireRole("student"), listOwnBookings);
app.get("/api/admin/summary", requireSession, requireRole("admin"), usageSummary);''')

# ---------------- TASK 4 ----------------
heading('Task 4: Analyze Routing, Error Handling, and Data Flow Across Tiers (2 Marks)')
heading('4.1 Missing or incorrect methods and status codes', 2)
table([
    ['Operation', 'Prototype', 'Should be', 'Status codes'],
    ['List own bookings', '`GET /api/bookings?studentId=42`', '`GET /api/bookings` (identity from session)', '200, 401, 403'],
    ['Create booking', '`POST`, 200 text', '`POST /api/bookings`', '201 + Location, 400, 409 slot taken (double booking)'],
    ['Cancel booking', '`POST /api/bookings/cancel`', '`PATCH /api/bookings/:id` `{"status":"cancelled"}` or `DELETE /api/bookings/:id`', '200/204, 404, 409 already cancelled'],
    ['Not logged in', '302 without Location', 'same routes', '401'],
    ['Unknown route', 'Express default HTML "Cannot GET"', 'JSON 404 handler', '404'],
    ['Database failure', 'no response', 'error middleware', '500 (503 if DB down)'],
    ['Wrong media type / method', 'accepted / 404', 'type and method checks', '415 / 405 with Allow'],
    ['Counsellor, admin', 'missing', '`PUT /api/counsellors/:id/availability`, `GET /api/admin/summary`', '200, 403'],
], [1.2, 1.6, 2.4, 1.5])

heading('4.2 The .catch branch and centralized error handling', 2)
para('`.catch(err => console.log(err))` logs the error and returns `undefined`, so the promise resolves normally. No `res` method is '
     'called and `next(err)` is never used, so Express does not know a failure happened. **Predicted client outcome:** no status line '
     'and no body are ever sent. Node does not time out a request waiting for a response by default, so `fetch` stays pending and the '
     'UI shows a spinner until the browser gives up or a reverse proxy returns 504 Gateway Timeout. The log has no request ID, so the '
     'failure cannot be matched to a user. In the POST route `db.insert` is not awaited at all, so a failure there is an unhandled '
     'rejection, which terminates the Node process by default and disconnects every user.')
code('''const wrap = fn => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
app.get("/api/bookings", requireSession, wrap(async (req, res) => {
  res.json(await bookings.forStudent(req.session.user.id));
}));
app.use((req, res) => res.status(404).json({ error: "NOT_FOUND" }));
app.use((err, req, res, next) => {
  logger.error({ requestId: req.id, path: req.path, err });
  res.status(err.status || 500).json({ error: err.code || "INTERNAL_ERROR", requestId: req.id });
});''')
para('**Why it is better:** every failure produces a response; status mapping and the JSON error format live in one place, so routes '
     'stay short and the client handles errors one way; logs carry a request ID and stack trace for debugging, while the client never '
     'sees internal details (OWASP Error Handling Cheat Sheet; Express "Error handling" guide).')

heading('4.3 Complete data flow and flow diagram', 2)
doc.add_picture(os.path.join(R, 'flow.png'), width=Inches(6.4))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
add_rich(cap, 'Figure 1: Annotated client-server flow. Red notes mark missing or incorrect validation, parsing or serialization.', size=9)
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
table([
    ['#', 'Tier', 'Absent or incorrect'],
    ['1', 'DOM event', '`event.target` not `closest()`; `dataset.id` not validated; `cancelBooking` undeclared'],
    ['2', 'Fetch request', 'must set method, `Content-Type: application/json`, `JSON.stringify` body; `fetch` rejects only on network errors, so `res.ok` is never checked'],
    ['3', 'Express parsing', '`express.json()` and `cookie-parser` not shown; no Content-Type check'],
    ['4', 'Express auth', 'cookie presence only; identity from query string; no role or ownership check'],
    ['5', 'Express validation', '`studentId` not checked as an integer; POST body inserted as is'],
    ['6', 'SQL', 'string concatenation (injection); `SELECT *` exposes internal columns'],
    ['7', 'Response serialization', 'DB dates become ISO strings, priority has mixed types; POST returns text, so `res.json()` throws `SyntaxError`; no `Cache-Control`'],
    ['8', 'load()', 'no array check, stores a shared reference, `this` lost in callbacks'],
    ['9', 'summarise()', '`==` coercion, string timestamps give `NaN` in sort, case-sensitive status filter'],
], [0.3, 1.4, 5.0])

heading('4.4 preventDefault(), stopPropagation() and server-side validation', 2)
para('`preventDefault()` cancels the browser\'s default action for the click (following an `<a href>` or submitting a `<form>`), so the '
     'page does not navigate. `stopPropagation()` (not in the snippet) stops bubbling; called in a child handler it would stop the click '
     'from reaching `#booking-list` and silently break the delegation. Both act only inside the user\'s own browser. They have no effect on '
     'what the server receives, because anyone can send requests directly:')
code('''curl -X POST http://host:3000/api/bookings -H "Cookie: sessionId=x" \\
     -H "Content-Type: application/json" \\
     -d '{"studentId":43,"slotId":"S-19","priority":"01"}\'''')
para('Following the principle of never trusting client input (OWASP Input Validation Cheat Sheet, OWASP ASVS), these checks must exist on '
     'the server regardless of any client check:')
table([
    ['Server-side validation', 'Reason'],
    ['Valid session (authentication)', 'the cookie value can be forged'],
    ['Role and ownership (authorization)', 'the URL and body can name any student'],
    ['Content-Type and schema: types, required fields, priority enum, field whitelist', 'the body can hold any type or extra fields'],
    ['Business rules in one transaction: slot exists, is in the future, is free; unique constraint', 'prevents double booking (409)'],
    ['State transitions: only booked to cancelled, before the deadline', 'prevents double cancel (409)'],
    ['Campus email check, CSRF token or SameSite, rate limiting', 'the client regex and disabled buttons are bypassable'],
], [3.6, 3.1])
para('**Overall attribution:** incorrect confirmations come from both tiers (server: unconditional 200, coercion, no validation, no '
     'await, double cancel; client: `==` hiding wrong types). Cross-student visibility is a server-side problem (IDOR, presence-only '
     'cookie check, SQL injection, missing cache and cookie controls).')

heading('References', 1)
for ref in [
    'RFC 9110, HTTP Semantics (2022): Sections 9.3 (methods), 15.3.2 (201), 15.4.3 (302), 15.5.2 (401), 15.5.6 (405), 15.5.10 (409), 15.5.16 (415).',
    'RFC 6265, HTTP State Management Mechanism (cookies); MDN, "Set-Cookie" (HttpOnly, Secure, SameSite).',
    'MDN Web Docs: "this", "The event loop", "setTimeout()", "Equality comparisons and sameness", "let" (temporal dead zone), "Event bubbling", "Regular expressions", "Using the Fetch API".',
    'OWASP Cheat Sheet Series: SQL Injection Prevention, Session Management, Cross-Site Request Forgery Prevention, Input Validation, Authorization, Error Handling.',
    'OWASP Top 10 (2021): A01 Broken Access Control, A03 Injection; OWASP ASVS 4.0.',
    'Express.js documentation: "Error handling", "express.json()".',
]:
    bullets([ref])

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
