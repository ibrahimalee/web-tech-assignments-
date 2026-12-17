import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

def box(ax, x, y, w, h, text, fc='#e8ecf8', ec='#2f3c8f', size=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02', fc=fc, ec=ec, lw=1.4))
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=size)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='->', lw=1.4, color='#333'))

def risk(ax, x, y, t):
    ax.text(x, y, t, ha='center', va='center', fontsize=9, color='white', fontweight='bold',
            bbox=dict(boxstyle='circle,pad=0.3', fc='#c0392b', ec='none'))

# Figure 1: pipeline
fig, ax = plt.subplots(figsize=(9, 4.6)); ax.set_xlim(0, 18); ax.set_ylim(0, 9.2); ax.axis('off')
box(ax, 0.3, 6.6, 3.2, 1.8, 'Student clicks\n"Register" for the\nTable Tennis Open\n(React or EJS page)')
box(ax, 4.6, 6.6, 3.0, 1.8, '1. Logging\nmiddleware')
box(ax, 8.7, 6.6, 3.2, 1.8, '2. Auth check\nJWT (API) or\nsession (admin pages)')
box(ax, 13.0, 6.6, 4.5, 1.8, '3. Router and\nvalidation\n(POST /events/:id/register)')
box(ax, 0.3, 3.4, 4.6, 1.8, '4. Mongoose read:\nEvent.findById()\nif seatsLeft > 0 ...')
box(ax, 6.0, 3.4, 5.0, 1.8, '5. Mongoose writes:\nRegistration.create()\nthen event.seatsLeft - 1')
box(ax, 12.1, 4.6, 5.4, 1.5, '6a. API route: res.json()\nto the React dashboard')
box(ax, 12.1, 2.6, 5.4, 1.5, '6b. Admin route: res.render()\nEJS template, full page')
box(ax, 0.3, 0.3, 17.2, 1.3, 'Centralized error handler (JSON for API routes, HTML page for template routes)', fc='#fdf0e6', ec='#b5651d')
for a in [(3.5, 7.5, 4.6, 7.5), (7.6, 7.5, 8.7, 7.5), (11.9, 7.5, 13.0, 7.5)]: arrow(ax, *a)
arrow(ax, 15.2, 6.6, 4.0, 5.2); arrow(ax, 4.9, 4.3, 6.0, 4.3); arrow(ax, 11.0, 4.3, 12.1, 5.2); arrow(ax, 11.0, 4.0, 12.1, 3.5)
arrow(ax, 8.5, 3.4, 8.5, 1.6)
risk(ax, 5.5, 5.6, 'R1'); risk(ax, 10.3, 8.7, 'R2'); risk(ax, 1.0, 1.9, 'R2'); risk(ax, 17.4, 5.7, 'R3'); risk(ax, 17.4, 3.7, 'R4')
plt.tight_layout(); plt.savefig('out/pipeline.png', dpi=200); plt.close()

# Figure 2: data model
fig, ax = plt.subplots(figsize=(9, 2.9)); ax.set_xlim(0, 18); ax.set_ylim(0, 5.8); ax.axis('off')
box(ax, 0.3, 0.6, 4.6, 4.4, 'User\n\nid (PK)\nname\nemail (unique)\nrole', size=9)
box(ax, 6.7, 0.6, 5.2, 4.4, 'Registration\n\nid (PK)\nuserId (FK)\neventId (FK)\nunique(userId, eventId)', size=9)
box(ax, 13.1, 0.6, 4.6, 4.4, 'Event\n\nid (PK)\ntitle\ncapacity\nseatsLeft  CHECK >= 0', size=9)
arrow(ax, 4.9, 2.8, 6.7, 2.8); arrow(ax, 13.1, 2.8, 11.9, 2.8)
ax.text(5.8, 3.2, '1 to many', ha='center', fontsize=8); ax.text(12.5, 3.2, '1 to many', ha='center', fontsize=8)
plt.tight_layout(); plt.savefig('out/model.png', dpi=200); plt.close()
