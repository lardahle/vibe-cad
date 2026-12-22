"""Four variations on the home rail's peg, each with a knob on the end.

Same dowels, same dock face, same key, so any peg fits any dock.
Run: python home_rail_pegs.py [output_dir]
"""
import sys
from pathlib import Path

from build123d import *

import home_rail as h

half = h.key_w / 2


def slab(w0, w1):
    """Everything between two heights as printed (X is up on the bed)."""
    return Pos((w0 + w1) / 2, 0, 0) * Box(w1 - w0, 600, 600)


def axis_plane(p, q):
    """Plane at p whose normal runs along p-q, for turned shapes."""
    return Plane(origin=(0, p.X, p.Y), x_dir=(1, 0, 0), z_dir=(0, q.X - p.X, q.Y - p.Y))


def plate(edge=h.edge, bottom=h.hook_plate_z):
    return h.prism(h.back_plate(bottom), h.key_w, edge)


def dock(edge=h.edge, corner=0.0):
    prof = h.dock_profile()
    if corner:
        ro = h.saddle_ri + h.saddle_t
        for z in (ro - 1.5, -h.dowel_pitch + h.lower_gap + ro - 1.5):
            for y, s in ((h.standoff - ro, 1), (h.standoff + ro, -1)):
                if s < 0 and z < 0:
                    continue                # the lower block runs into the face there
                cy, cz = y + s * corner, z - corner
                prof -= h.box2(min(y, cy), max(y, cy), cz, z) - Pos(cy, cz) * Circle(corner)
    return h.cut_dock_face(h.prism(prof, h.dock_w, edge))


# --- ball: turned round peg and a ball, rounded block
def ball_peg():
    shaft_d, neck_d, ball_r, reach, rise = 15.0, 11.4, 12.5, 40.0, 11.0
    root = Vector(h.back_y() - 3, -57)
    tip = Vector(h.back_y() + reach, -57 + rise)
    n = (tip - root).length
    pl = axis_plane(root, tip)
    shaft = pl * Pos(0, 0, n / 2) * Cone(shaft_d / 2, neck_d / 2, n)
    ball = pl * Pos(0, 0, n + ball_r * 0.55) * Sphere(ball_r)
    # shaft is dropped so it rests on the bed; both get a small flat to print on
    turned = Pos(-(half - shaft_d * 0.35), 0, 0) * shaft + ball
    return plate() + (turned & slab(-half, 40)) + h.key()


# --- dip: the peg sags in the middle so straps settle there
def dip_peg():
    b = h.back_y()
    prof = make_face(Polyline((b - 3, -40), (b + 47, -40), (b + 47, -53), (b - 3, -68), close=True))
    prof -= Pos(b + 19, -28) * Circle(26)
    arm = h.prism(prof, h.key_w, 2.4)
    c, d = Vector(b + 45, -43.5), Vector(0.80, 0.60)
    knob = h.prism(h.tapered(c - d * 4.5, c + d * 5.5, 23, 20), h.key_w, 3.4)
    return plate() + arm + knob + h.key()


# --- button: short stub with a tall flat button
def button_peg():
    b, r = h.back_y(), 13.0
    root, tip = Vector(b - 3, -56), Vector(b + 26, -50)
    d = (tip - root).normalized()
    shaft = Pos(-(half - 7.5), 0, 0) * h.prism(h.tapered(root, tip, 14, 12), 15.0, 3.6)
    disc = axis_plane(tip, tip + d) * Pos(0, 0, 3.5) * Cylinder(r, 8)
    disc = chamfer(disc.edges().filter_by(GeomType.CIRCLE), 1.6)
    return plate() + shaft + (disc & slab(-half, half)) + h.key()


# --- bevel: long steep peg, cut-gem knob, wide bevels on the block
def bevel_peg():
    b = h.back_y()
    root, tip = Vector(b - 3, -62), Vector(b + 50, -40)
    d = (tip - root).normalized()
    shaft = Pos(-(half - 7.5), 0, 0) * h.prism(h.tapered(root, tip, 16, 11), 15.0, 3.6)
    n = Vector(-d.Y, d.X)
    c = tip + d * 3
    gem = make_face(Polyline(
        c - d * 6 + n * 5.5, c + n * 11, c + d * 3 + n * 11, c + d * 9 + n * 4,
        c + d * 9 - n * 4, c + d * 3 - n * 11, c - n * 11, c - d * 6 - n * 5.5, close=True))
    return plate(2.4) + shaft + h.prism(gem, h.key_w, 3.4) + h.key()


# --- salute: a J-shaped arm whose upright is a hand, printed separately
arm_gap = 20.0          # room for a strap between back plate and hand
arm_z = (-78.0, -66.0)
hand_t = 14.0
tenon = (14.0, 9.0, 9.0)        # width, height, length
tenon_clear = 0.15
finger_w = 9.5
finger_x = (-14.25, -4.75, 4.75, 14.25)         # little, ring, middle, index
finger_top = (-36.0, -31.5, 13.0, -32.5)
groove = 2.2


def salute_arm():
    b = h.back_y()
    prof = h.soften(h.back_plate(arm_z[0]) + h.box2(b - 1, b + arm_gap, *arm_z), 5.0)
    zc = sum(arm_z) / 2
    w, ht, ln = tenon
    pin = Pos(0, b + arm_gap + ln / 2 - 0.5, zc) * Box(w, ln + 1, ht)
    pin = chamfer(pin.faces().sort_by(Axis.Y)[-1].edges(), 0.8)
    pin = Pos(-(h.key_w - w) / 2, 0, 0) * pin       # level with the bed side
    return h.prism(prof, h.key_w, h.edge) + pin + h.key()


def salute_hand():
    """Back of the hand faces the room; that face prints down on the bed."""
    y0 = h.back_y() + arm_gap
    face = Plane((0, y0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))     # local y is Z up

    def slab_of(sk, ch):
        part = extrude(face * sk, -hand_t)
        return chamfer(part.edges().group_by(Axis.Y)[-1] + part.edges().group_by(Axis.Y)[0], ch)

    palm = slab_of(make_face(Polyline((-12, -84), (11, -84), (19, -64), (19, -45), (-19, -45),
                                      (-19, -64), close=True)), 2.0)
    hand = palm
    for x, top in zip(finger_x, finger_top):
        w = finger_w / 2 + (0.4 if top > 0 else 0)
        c = 2.6
        sk = make_face(Polyline((x - w, -56), (x - w, top - c), (x - w + c, top), (x + w - c, top),
                                (x + w, top - c), (x + w, -56), close=True))
        hand += slab_of(sk, 2.0)
    # thumb, folded up along the index side
    a, d = Vector(17, -70), Vector(0.40, 0.917)
    n = Vector(-d.Y, d.X)
    thumb = [a - n * 5, a + d * 25 - n * 5, a + d * 28 - n * 2.2, a + d * 28 + n * 2.2,
             a + d * 25 + n * 5, a + n * 5]
    hand += slab_of(make_face(Polyline(*[(v.X, v.Y) for v in thumb], close=True)), 2.0)

    def vee(p, q, depth=groove):
        """45 degree groove in the visible face from p to q."""
        p, q = Vector(*p), Vector(*q)
        u = (q - p).normalized()
        m = Vector(-u.Y, u.X)
        y1 = y0 + hand_t
        pl = Plane(origin=(p.X, y1, p.Y), x_dir=(m.X, 0, m.Y), z_dir=(u.X, 0, u.Y))
        tri = make_face(Polyline((-depth, 0), (depth, 0), (0, depth), close=True))
        cutter = extrude(pl * tri, (q - p).length)
        if cutter.bounding_box().max.Y > y1 + 0.1:      # triangle must point into the hand
            cutter = extrude(pl * make_face(Polyline((-depth, 0), (depth, 0), (0, -depth), close=True)),
                             (q - p).length)
        return cutter

    for x in (-9.5, 0.0, 9.5):
        hand -= vee((x, -57), (x, -30))
    x = finger_x[2]
    for z in (-13, -11):                                # finger joint
        hand -= vee((x - 3.4, z), (x + 3.4, z), 0.7)
    nail = [(x - 2.9, 1.5), (x - 2.9, 9), (x + 2.9, 9), (x + 2.9, 1.5)]
    for p, q in zip(nail, nail[1:] + nail[:1]):
        hand -= vee(p, q, 0.7)
    w, ht, ln = (v + 2 * tenon_clear for v in tenon)
    hand -= Pos(-(h.key_w - tenon[0]) / 2, y0 + ln / 2, sum(arm_z) / 2) * Box(w, ln, ht)
    return hand


def hand_flat(p):
    """Visible face down on the bed."""
    return h.bed(Rotation(-90, 0, 0) * p)


PEGS = {
    "ball": (lambda: dock(corner=6.0), ball_peg),
    "dip": (dock, dip_peg),
    "button": (dock, button_peg),
    "bevel": (lambda: dock(edge=2.6), bevel_peg),
    "salute": (dock, salute_arm),
}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "models/output/home_rail_pegs")
    out.mkdir(parents=True, exist_ok=True)
    for name, makers in PEGS.items():
        for kind, make in zip(("dock", "peg"), makers):
            p = h.flat(make())
            s = p.bounding_box().size
            print(f"{name:7s}{kind:5s} {s.X:6.1f} x {s.Y:6.1f} x {s.Z:5.1f}  "
                  f"{p.volume / 1000:5.1f} cm3  solids={len(p.solids())} valid={p.is_valid}")
            export_stl(p, str(out / f"{name}_{kind}.stl"), tolerance=0.02, angular_tolerance=0.15)
    p = hand_flat(salute_hand())
    s = p.bounding_box().size
    print(f"salute hand  {s.X:6.1f} x {s.Y:6.1f} x {s.Z:5.1f}  {p.volume / 1000:5.1f} cm3  "
          f"solids={len(p.solids())} valid={p.is_valid}")
    export_stl(p, str(out / "salute_hand.stl"), tolerance=0.02, angular_tolerance=0.15)
