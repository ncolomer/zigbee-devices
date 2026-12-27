"""Fusion script: one-piece folding case for the garage-water carrier PCB.

Prints flat and open. Two living hinges (floor/back, back/lid) fold it shut, a clip locks the lid.
Folded frame, mm: x along the board (terminals at x max), y=0 antenna edge, USB at y max, z=0 case bottom.
"""
import math
import adsk.core
import adsk.fusion

# Board and module
PCB_X, PCB_Y, PCB_T = 36.05, 23.8, 1.6
UNDER = 2.6        # room for solder joints and pins under the board
MODULE_Z = 11.04   # board top to XIAO PCB bottom: 8.5 socket + 2.54 header spacer
USB_X = 10.2
# Case
GAP, WALL = 0.3, 1.6
HINGE_T = 0.2      # one first layer
HINGE_W = 1.6
H = 23.6           # outside height

R = HINGE_W / (math.pi / 2)      # radius of the folded hinge
X0, X1 = -GAP - WALL, PCB_X + GAP + WALL
YF = PCB_Y + GAP                 # front wall, inner face
Y1 = YF + WALL                   # front wall, outer face
YB = -GAP - WALL                 # back panel, outer face when folded
YH = YB + R                      # floor and lid edges at the hinges
ZP, ZT = WALL + UNDER, WALL + UNDER + PCB_T
ZL = H - WALL                    # lid, inner face
M = WALL - HINGE_T               # 45 degree mitre
BACK0 = YH - HINGE_W             # flat y of the back panel's lower edge
BACK1 = BACK0 - (H - 2 * R)
LID0 = BACK1 - HINGE_W


def flat_back(y, z):
    return BACK0 + R - z, y - YB


def flat_lid(y, z):
    return LID0 + YH - y, H - z


def folded(y, z):
    return y, z


class Part:
    def __init__(self, comp):
        self.c, self.body = comp, None

    def prism(self, axis, pts, a, b, cut=False, new=False):
        """Extrude a polygon along an axis from a to b. pts: (y,z) for x, (x,z) for y, (x,y) for z."""
        c, V = self.c, adsk.core.ValueInput
        base = {'x': c.yZConstructionPlane, 'y': c.xZConstructionPlane, 'z': c.xYConstructionPlane}[axis]
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(base, V.createByReal(a / 10))
        pl = c.constructionPlanes.add(pi)
        pl.isLightBulbOn = False
        sk = c.sketches.add(pl)
        to3 = {'x': lambda p: (a, p[0], p[1]), 'y': lambda p: (p[0], a, p[1]), 'z': lambda p: (p[0], p[1], a)}[axis]
        q = [sk.modelToSketchSpace(adsk.core.Point3D.create(*[v / 10 for v in to3(p)])) for p in pts]
        ln = sk.sketchCurves.sketchLines
        first = prev = ln.addByTwoPoints(q[0], q[1])
        for p in q[2:]:
            prev = ln.addByTwoPoints(prev.endSketchPoint, p)
        ln.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
        F = adsk.fusion.FeatureOperations
        op = F.CutFeatureOperation if cut else F.NewBodyFeatureOperation if new or not self.body else F.JoinFeatureOperation
        ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
        ei.setDistanceExtent(False, V.createByReal((b - a) / 10))
        if op != F.NewBodyFeatureOperation:
            ei.participantBodies = [self.body]
        f = c.features.extrudeFeatures.add(ei)
        if op == F.NewBodyFeatureOperation:
            self.body = f.bodies.item(0)
        sk.isVisible = False

    def box(self, x, y, z, cut=False):
        self.prism('x', [(y[0], z[0]), (y[1], z[0]), (y[1], z[1]), (y[0], z[1])], x[0], x[1], cut)


def make_box(p):
    top = ZL - 0.1
    p.prism('x', [(YH, 0), (Y1, 0), (Y1, WALL), (YH + M, WALL), (YH, HINGE_T)], X0, X1)
    p.box((X0, X0 + WALL), (-0.1, Y1), (0, top))
    p.box((X1 - WALL, X1), (-0.1, Y1), (0, top))
    p.box((X0, X1), (YF, Y1), (0, top))
    # Ledges under the board edges; the wide one takes the push on the terminal
    p.box((-GAP, 1.3), (0.6, YF), (0, ZP))
    p.box((-GAP, 27), (0.6, 2.2), (0, ZP))
    p.box((-GAP, PCB_X + GAP), (21.6, YF), (0, ZP))
    p.box((33.2, PCB_X + GAP), (0.6, YF), (0, ZP))
    # Tabs over the front edge of the board
    for x in ((2, 8), (13, 18)):
        p.prism('x', [(YF + .1, ZT - .3), (YF, ZT - .2), (YF - .9, ZT + .7), (YF - .9, ZT + 1.3), (YF + .1, ZT + 1.3)], *x)
    usb_z = ZT + MODULE_Z + 2.87
    p.box((USB_X - 6.5, USB_X + 6.5), (YF - .5, Y1 + .5), (usb_z - 4, H), True)
    p.box((X1 - WALL - .2, X1 + .5), (9.9, 20.6), (ZT + 4.9, ZT + 9.1), True)   # meter wires
    p.box((X1 - WALL - .2, X1 + .5), (0.7, 9.1), (ZT - .2, ZT + 5.3), True)     # relay plug
    p.box((22, 31), (YF - .5, Y1 + .5), (9.4, 12.35), True)                     # clip
    p.box((X0 - .5, X0 + WALL + .2), (4, 6), (top - 2, H), True)                # optional antenna lead
    # Cable-tie tab
    p.box((X1 - .5, X1 + 7.5), (7.2, 24.8), (0, WALL))
    for y in (8.2, 15.2, 22.2):
        p.box((X1 + 2.5, X1 + 5.5), (y, y + 1.6), (-1, WALL + 1), True)


def make_back(p, m):
    def pr(pts, a, b):
        p.prism('x', [m(*q) for q in pts], a, b)
    pr([(YB, R), (YB, H - R), (YB + HINGE_T, H - R), (YB + WALL, H - R - M), (YB + WALL, R + M), (YB + HINGE_T, R)], X0, X1)
    i = YB + WALL
    pr([(i - .1, ZT + .2), (0.9, ZT + .2), (0.9, ZT + 1.4), (i - .1, ZT + 1.4)], 4, 24)  # holds the board down
    for a in (-0.1, PCB_X - 0.9):
        pr([(i - .1, 12), (0.9, 12), (0.9, 19), (i - .1, 19)], a, a + 1)


def make_lid(p, m):
    def pr(pts, a, b, cut=False):
        p.prism('x', [m(*q) for q in pts], a, b, cut)
    front = Y1 - .1
    pr([(YH, H), (YH, H - HINGE_T), (YH + M, ZL), (front, ZL), (front, H)], X0, X1)
    pr([(YF - .2, ZL - 1), (Y1 + 1, ZL - 1), (Y1 + 1, H + 1), (YF - .2, H + 1)], USB_X - 6.5, USB_X + 6.5, True)
    for a in (-0.15, PCB_X - 0.85):
        pr([(8, ZL + .1), (8, ZL - 1.2), (22, ZL - 1.2), (22, ZL + .1)], a, a + 1)
    t = Y1 + .1
    pr([(front - .1, H), (t + 1.2, H), (t + 1.2, 10.2), (t + 2.2, 9.2), (t + 2.2, 8.4), (t + .5, 8.4), (t + .1, 9.6),
        (t - .8, 11.4), (t - .8, 11.8), (t, 12.2), (t, ZL), (front - .1, ZL)], 22.5, 30.5)


def label(comp, body, text, x, y, h):
    """Engrave on the lid's outer face, which is the print bed face."""
    sk = comp.sketches.add(comp.xYConstructionPlane)
    fy, _ = flat_lid(y, H)
    P = lambda a, b: adsk.core.Point3D.create(a / 10, b / 10, 0)
    ti = sk.sketchTexts.createInput2(text, h / 10)
    A = adsk.core
    ti.setAsMultiLine(P(x - 20, fy - h), P(x, fy + h), A.HorizontalAlignments.RightHorizontalAlignment,
                      A.VerticalAlignments.MiddleVerticalAlignment, 0)
    ti.isVerticalFlip = True
    ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
    tx = sk.sketchTexts.add(ti)
    ei = comp.features.extrudeFeatures.createInput(tx, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.04))
    ei.participantBodies = [body]
    comp.features.extrudeFeatures.add(ei)
    sk.isVisible = False


def new_comp(root, name):
    o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    o.component.name = name
    return o


def build(root):
    o = new_comp(root, 'Case print (flat)')
    p = Part(o.component)
    make_box(p)
    p.box((X0, X1), (BACK0 - .01, YH + .01), (0, HINGE_T))
    make_back(p, flat_back)
    p.box((X0, X1), (LID0 - .01, BACK1 + .01), (0, HINGE_T))
    make_lid(p, flat_lid)
    p.body.name = 'case'
    label(o.component, p.body, 'M1', 36.5, 17.8, 3.5)
    label(o.component, p.body, 'M2', 36.5, 12.7, 3.5)
    label(o.component, p.body, 'RELAY', 36.5, 4.9, 3.5)

    f = new_comp(root, 'Case folded (check)')
    parts = {}
    for n, fn in (('box', make_box), ('back', lambda q: make_back(q, folded)), ('lid', lambda q: make_lid(q, folded))):
        q = Part(f.component)
        fn(q)
        q.body.name = n
        parts[n] = q.body
    return o, f, parts


def run(_context: str):
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    build(adsk.fusion.Design.cast(app.activeProduct).rootComponent)
