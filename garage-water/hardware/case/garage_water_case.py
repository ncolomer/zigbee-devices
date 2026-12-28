"""Fusion script: one-piece folding case for the garage-water carrier PCB.

Two parts joined by one living hinge (one 0.2 mm layer), printed flat side by side:
a tray (floor, USB wall, two side walls) and a rigid L (back panel and lid). The L folds up 90 degrees and snaps shut.
Tray and cover are also modelled closed, with a revolute joint: drag the cover to open the case.
Folded frame, mm: x along the board (terminals at x max), y=0 antenna edge, USB at y max, z=0 case bottom.
"""
import math
import adsk.core
import adsk.fusion

# Board and module
PCB_X, PCB_Y, PCB_T = 36.05, 23.8, 1.6
UNDER = 2.6                      # room for solder joints and pins under the board
MODULE_Z = 11.04                 # board top to XIAO PCB bottom: 8.5 socket + 2.54 header spacer
USB_X = 10.19
# Case
GAP, WALL = 0.3, 1.6
H = 24.6                         # outside height
SEAM = 0.15                      # between tray and L
C = 1.0                          # chamfer on all outside edges
HINGE_T, HINGE_W = 0.2, 1.2      # one first layer

R = HINGE_W / (math.pi / 2)      # radius of the folded hinge
XI0, XI1 = -GAP, PCB_X + GAP     # side walls, inner faces
X0, X1 = XI0 - WALL, XI1 + WALL
YF = PCB_Y + GAP                 # USB wall, inner face
Y1 = YF + WALL
YI, YB = -GAP, -GAP - WALL       # back panel, inner and outer faces
YH = YB + R                      # floor edge at the hinge
ZP, ZT = WALL + UNDER, WALL + UNDER + PCB_T
ZL = H - WALL                    # lid, inner face
TOP = ZL - SEAM                  # top of the tray walls
USB_Z = ZT + MODULE_Z + 2.87
SNAP_Y, SNAP_Z = (9, 16), ZL - 1.8
LIP = 0.2                        # lip to side wall
# Finger buttons: springy tabs in the lid, each with two pieces of 1.75 mm filament.
# One, glued into a blind hole on the inside, reaches down to a XIAO button (RESET left, BOOT right).
# The other goes through as a light pipe above the LED next to it.
FIL_R = 0.875
BTN, LED = (5.69, 22.2), (5.69, 19.57)      # from the USB centre line (middle of the tab), and y
BTN_Z = ZT + MODULE_Z + 1.98                 # top of the XIAO buttons
TAB_X, TAB_Y = (3.09, 8.29), (12.6, 23.6)    # tab, from the USB centre line; it bends near the low y end
TAB_T, TAB_UP, SLIT = 0.9, 0.8, 0.5          # thickness where it bends, height above the lid, gap around
BTN_TOP = H + TAB_UP - 1                     # end of the blind hole, 1 mm below the top of the tab


def mm(*v):
    return adsk.core.Point3D.create(*[i / 10 for i in v])


class Part:
    def __init__(self, comp):
        self.c, self.body = comp, None

    def prism(self, axis, pts, a, b, cut=False, r=0):
        """Extrude a polygon along an axis from a to b. pts: (y,z) for x, (x,z) for y, (x,y) for z. r rounds the corners."""
        c, V = self.c, adsk.core.ValueInput
        base = {'x': c.yZConstructionPlane, 'y': c.xZConstructionPlane, 'z': c.xYConstructionPlane}[axis]
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(base, V.createByReal(a / 10))
        pl = c.constructionPlanes.add(pi)
        pl.isLightBulbOn = False
        sk = c.sketches.add(pl)
        to3 = {'x': lambda p: (a, *p), 'y': lambda p: (p[0], a, p[1]), 'z': lambda p: (*p, a)}[axis]
        q = [sk.modelToSketchSpace(mm(*to3(p))) for p in pts]
        ln = sk.sketchCurves.sketchLines
        lines = [ln.addByTwoPoints(q[0], q[1])]
        for p in q[2:]:
            lines.append(ln.addByTwoPoints(lines[-1].endSketchPoint, p))
        lines.append(ln.addByTwoPoints(lines[-1].endSketchPoint, lines[0].startSketchPoint))
        if r:
            mid = [adsk.core.Point3D.create((l.startSketchPoint.geometry.x + l.endSketchPoint.geometry.x) / 2,
                                            (l.startSketchPoint.geometry.y + l.endSketchPoint.geometry.y) / 2, 0) for l in lines]
            for i in range(len(lines)):
                sk.sketchCurves.sketchArcs.addFillet(lines[i - 1], mid[i - 1], lines[i], mid[i], r / 10)
        F = adsk.fusion.FeatureOperations
        op = F.CutFeatureOperation if cut else F.JoinFeatureOperation if self.body else F.NewBodyFeatureOperation
        ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
        ei.setDistanceExtent(False, V.createByReal((b - a) / 10))
        if self.body:
            ei.participantBodies = [self.body]
        f = c.features.extrudeFeatures.add(ei)
        if not self.body:
            self.body = f.bodies.item(0)
        sk.isVisible = False

    def box(self, x, y, z, cut=False):
        self.prism('x', [(y[0], z[0]), (y[1], z[0]), (y[1], z[1]), (y[0], z[1])], x[0], x[1], cut)

    def window(self, axis, u, v, a, b, r):
        self.prism(axis, [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])], a, b, True, r)

    def chamfer(self, d, *tests):
        """Chamfer the edges whose whole box passes one of the tests; a test gets (x0, y0, z0, x1, y1, z1)."""
        col = adsk.core.ObjectCollection.create()
        for e in self.body.edges:
            b = e.boundingBox
            v = [i * 10 for i in (*b.minPoint.asArray(), *b.maxPoint.asArray())]
            if any(t(*v) for t in tests):
                col.add(e)
        ci = self.c.features.chamferFeatures.createInput2()
        ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, adsk.core.ValueInput.createByReal(d / 10), False)
        self.c.features.chamferFeatures.add(ci)


def at(v, *targets):
    return any(abs(v - t) < 0.01 for t in targets)


def make_tray(p):
    p.box((X0, X1), (YH, Y1), (0, TOP))
    p.box((XI0, XI1), (YH - 1, YF), (WALL, H), True)
    p.box((X0 - 1, X1 + 1), (YH - 1, YI + SEAM), (0.6, H), True)     # the back panel stands here
    p.chamfer(C, lambda x0, y0, z0, x1, y1, z1: at(z1, 0) and not at(y1, YH),
              lambda x0, y0, z0, x1, y1, z1: at(y0, Y1) and at(x0, x1) and at(x0, X0, X1) and z1 - z0 > 5)
    # Ledges under the board edges; the wide one takes the push on the terminal
    p.box((XI0 - .1, 1.3), (0.6, YF + .1), (WALL - .1, ZP))
    p.box((XI0 - .1, 27), (0.6, 2.2), (WALL - .1, ZP))               # stops before the relay pins
    p.box((XI0 - .1, XI1 + .1), (22.2, YF + .1), (WALL - .1, ZP))
    p.box((33.2, XI1 + .1), (0.6, YF + .1), (WALL - .1, ZP))
    # Tabs over the front edge of the board
    for x in ((2, 8), (13, 18)):
        p.prism('x', [(YF + .1, ZT - .3), (YF, ZT - .2), (YF - .9, ZT + .7), (YF - .9, ZT + 1.3), (YF + .1, ZT + 1.3)], *x)
    # USB shell, 0.4 mm around it
    p.window('y', (USB_X - 4.87, USB_X + 4.87), (USB_Z - 2, USB_Z + 2), YF - .5, Y1 + .5, 1.99)
    # Meter wires: slot centred on the KF141R's four holes (y 11.75 to 19.37, 6.78 above the board). Relay plug.
    p.window('x', (10.2, 20.92), (ZT + 5.28, ZT + 8.28), XI1 - .3, X1 + .5, 1.49)
    p.window('x', (1.05, 9.75), (ZT - .2, ZT + 5.2), XI1 - .3, X1 + .5, 0.8)
    p.chamfer(0.5, lambda x0, y0, z0, x1, y1, z1: at(x0, X1) and y0 > 1 and y1 < 21 and z0 > 5 and z1 < 15)
    # Snap grooves, and a lead-in for the lips
    zg = SNAP_Z
    for s, xi in ((-1, XI0), (1, XI1)):
        p.prism('y', [(xi - s * .3, zg - .85), (xi, zg - .8), (xi + s * .55, zg - .15), (xi + s * .55, zg + .15),
                      (xi, zg + .7), (xi - s * .3, zg + .75)], SNAP_Y[0] - 1.2, SNAP_Y[1] + .5, True)
        p.prism('y', [(xi - s * .1, TOP - .5), (xi + s * .5, TOP + .1), (xi - s * .1, TOP + .1)], -1, YF, True)
    # Thumb recess under the lid edge
    p.window('y', (20.5, 32.5), (TOP - 2.2, TOP + 3), Y1 - .8, Y1 + .5, 1.5)
    # Optional antenna lead: 0.4 mm skin to push out
    p.window('x', (4.5, 8.5), (15.5, 19.5), X0 + .4, XI0 + .1, 1.99)


def make_cover(p):
    p.prism('x', [(YB, R), (YB, H), (Y1, H), (Y1, ZL), (YI, ZL), (YI, R)], X0, X1)
    p.chamfer(C, lambda x0, y0, z0, x1, y1, z1: at(z0, H),
              lambda x0, y0, z0, x1, y1, z1: at(z0, ZL) and at(z1, H) and at(y0, Y1) and at(y1, Y1),
              lambda x0, y0, z0, x1, y1, z1: at(y1, YB) and z1 - z0 > 5)
    # Carry the tray's bottom side chamfers across the foot of the panel
    for x, d in ((X0, 1), (X1, -1)):
        p.prism('y', [(x - d * .5, C + .5), (x + d * (C + .5), -.5), (x - d * .5, -.5)], YB - .5, YI + .05, True)
    # Stops behind and over the back edge of the board
    p.prism('x', [(YI - .1, ZP + .1), (-.1, ZP + .1), (-.1, ZT + .2), (.9, ZT + .2), (.9, ZT + 1.4), (YI - .1, ZT + 1.4)], 4, 24)
    # Lips inside the side walls, with the snap ridges
    zs = SNAP_Z
    for s, xi, z0 in ((-1, XI0, 9), (1, XI1, 12)):
        xo = xi - s * LIP
        a, b = sorted((xo, xo - s * 1.2))
        p.prism('x', [(YI - .1, z0), (.3, z0), (1.3, z0 + 1), (1.3, ZL - 2.6), (21.7, ZL - 2.6), (22.5, ZL - 1.8),
                      (22.5, ZL + .1), (YI - .1, ZL + .1)], a, b)
        y0, y1 = SNAP_Y
        p.prism('z', [(xo - s * .2, y0 - .2), (xo, y0), (xo + s * .65, y0 + .65), (xo + s * .65, y1 - .65), (xo, y1),
                      (xo - s * .2, y1 + .2)], zs - .7, zs + .6)
        for t, d in ((-1, .7), (1, .6)):
            p.prism('y', [(xo, zs + t * d), (xo + s * .75, zs + t * (d - .75)), (xo + s * .75, zs + t * d)],
                    y0 - 1, y1 + 1, True)


def cylinder(p, x, y, z0, z1, name):
    b = adsk.fusion.TemporaryBRepManager.get().createCylinderOrCone(mm(x, y, z0), FIL_R / 10, mm(x, y, z1), FIL_R / 10)
    bf = p.c.features.baseFeatures.add()
    bf.startEdit()
    p.c.bRepBodies.add(b, bf)
    bf.finishEdit()
    b = bf.bodies.item(0)
    b.name = name
    return b


def make_buttons(p):
    for s in (-1, 1):
        x0, x1 = sorted(USB_X + s * v for v in TAB_X)
        y0, y1 = TAB_Y
        z = (ZL - 1, H + 1)
        # Raised pad, sloped at the bottom to print without support
        p.prism('x', [(17.2, H - .1), (18.1, H + TAB_UP), (y1 - .4, H + TAB_UP), (y1, H + TAB_UP - .4), (y1, H - .1)], x0, x1)
        p.box((x0 - SLIT, x0), (y0, y1 + .6), z, True)
        p.box((x1, x1 + SLIT), (y0, y1 + .6), z, True)
        p.box((x0 - SLIT, x1 + SLIT), (y1, y1 + .6), z, True)
        # Thinner on the inside where it bends
        p.prism('x', [(12.2, ZL - .1), (13, H - TAB_T), (16.2, H - TAB_T), (17, ZL - .1)], x0 - SLIT, x1 + SLIT, True)
        for (x, y), z1 in ((BTN, BTN_TOP), (LED, H + 2)):
            col = adsk.core.ObjectCollection.create()
            col.add(cylinder(p, USB_X + s * x, y, ZL - 1, z1, 'hole'))
            ci = p.c.features.combineFeatures.createInput(p.body, col)
            ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
            p.c.features.combineFeatures.add(ci)


def label(p, text, y, h=3.2, x=None):
    """Engrave on the lid, next to the terminals or centred on x."""
    c, A = p.c, adsk.core
    pi = c.constructionPlanes.createInput()
    pi.setByOffset(c.xYConstructionPlane, A.ValueInput.createByReal(H / 10))
    pl = c.constructionPlanes.add(pi)
    pl.isLightBulbOn = False
    sk = c.sketches.add(pl)
    ti = sk.sketchTexts.createInput2(text, h / 10)
    xa, xb = (x - 5.5, x + 5.5) if x else (15, X1 - 2.4)
    al = A.HorizontalAlignments
    ti.setAsMultiLine(mm(xa, y - h, 0), mm(xb, y + h, 0), al.CenterHorizontalAlignment if x else al.RightHorizontalAlignment,
                      A.VerticalAlignments.MiddleVerticalAlignment, 0)
    ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
    ei = c.features.extrudeFeatures.createInput(sk.sketchTexts.add(ti), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, A.ValueInput.createByReal(-0.04))
    ei.participantBodies = [p.body]
    c.features.extrudeFeatures.add(ei)
    sk.isVisible = False


def new_comp(root, name):
    o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    o.component.name = name
    return o


def flat_matrix():
    """Folded frame to print bed for the cover: y' = YH - HINGE_W + R - z, z' = y - YB."""
    m = adsk.core.Matrix3D.create()
    V = adsk.core.Vector3D.create
    m.setWithCoordinateSystem(mm(0, YH - HINGE_W + R, -YB), V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))
    return m


def hinge_joint(root, tray, cover):
    """Revolute joint, 0 (closed) to 90 degrees (flat, as printed). The axis is the pole between the two positions."""
    y, z = YB + R - HINGE_W / 2, R - HINGE_W / 2
    sk = tray.component.sketches.add(tray.component.yZConstructionPlane)
    sk.name = 'Hinge axis'
    a, b = (sk.modelToSketchSpace(mm(x, y, z)) for x in (X0, X1))
    ln = sk.sketchCurves.sketchLines.addByTwoPoints(a, b)
    G, K = adsk.fusion.JointGeometry, adsk.fusion.JointKeyPointTypes
    ji = root.asBuiltJoints.createInput(cover, tray, G.createByCurve(ln.createForAssemblyContext(tray), K.MiddleKeyPoint))
    ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
    j = root.asBuiltJoints.add(ji)
    j.name = 'Hinge'
    lim = j.jointMotion.rotationLimits
    lim.isMinimumValueEnabled = lim.isMaximumValueEnabled = True
    lim.minimumValue, lim.maximumValue = 0, math.pi / 2
    sk.isVisible = False
    return j


def build(root):
    ot, oc = new_comp(root, 'Case tray'), new_comp(root, 'Case cover')
    tray, cover = Part(ot.component), Part(oc.component)
    make_tray(tray)
    tray.body.name = 'tray'
    make_cover(cover)
    make_buttons(cover)
    for side, text in ((-1, 'RST'), (1, 'BOOT')):
        label(cover, text, 9.6, 2.6, USB_X + side * sum(TAB_X) / 2)
        cylinder(cover, USB_X + side * BTN[0], BTN[1], BTN_Z + .2, BTN_TOP, 'button pin (filament, not printed)')
        cylinder(cover, USB_X + side * LED[0], LED[1], BTN_Z + .7, H + TAB_UP, 'light pipe (filament, not printed)')
    for text, y in (('M1', 17.8), ('M2', 12.7), ('RELAY', 5.4)):
        label(cover, text, y)
    cover.body.name = 'cover'
    ot.isGrounded = True
    hinge_joint(root, ot, oc)

    t = adsk.fusion.TemporaryBRepManager.get()
    flat, lid = t.copy(tray.body), t.copy(cover.body)
    t.transform(lid, flat_matrix())
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    y0, y1 = YH - HINGE_W - .5, YH + .5
    strip = t.createBox(adsk.core.OrientedBoundingBox3D.create(
        mm((X0 + X1) / 2, (y0 + y1) / 2, HINGE_T / 2), X, Y, (X1 - X0 - 2 * C) / 10, (y1 - y0) / 10, HINGE_T / 10))
    U = adsk.fusion.BooleanTypes.UnionBooleanType
    t.booleanOperation(flat, strip, U)
    t.booleanOperation(flat, lid, U)
    o = new_comp(root, 'Case print')
    bf = o.component.features.baseFeatures.add()
    bf.startEdit()
    o.component.bRepBodies.add(flat, bf).name = 'case'
    bf.finishEdit()
    return ot, oc, o


def run(_context: str):
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    build(adsk.fusion.Design.cast(app.activeProduct).rootComponent)
