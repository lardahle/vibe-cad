"""Four looks for the home rail. Same dowels, same dock face, same key.

Only the outside changes, so any attachment fits any dock.
Run: python home_rail_styles.py [output_dir]
"""
import sys
from pathlib import Path

from build123d import *

import home_rail as h

flute_pitch = 3.6       # one rib every 3.6 mm (5 across a hook)
flute_depth = 0.9
facet_edge = 2.2
soft_edge = 2.6
peg_edge = 0.8


def poly(*pts):
    return make_face(Polyline(*pts, close=True))


def dock_from(outer_profile, edge_ch):
    """Cut the shared saddles, windows and tongue space into any outer shape."""
    low = -h.dowel_pitch + h.lower_gap
    y_in = h.spine_y()
    prof = outer_profile
    for z, end in ((0, -40), (low, -140)):
        prof -= Pos(h.standoff, z) * Circle(h.saddle_ri)
        prof -= h.box2(h.standoff - h.saddle_ri, y_in, z + end, z)
    return prof


def saddle_outline(shape_at):
    """Face plate plus one saddle outline per dowel, open underneath."""
    low = -h.dowel_pitch + h.lower_gap
    ro = h.saddle_ri + h.saddle_t
    y0, y1 = h.standoff - ro, h.face_y()
    body = h.box2(h.spine_y(), y1, h.face_bottom, 0)
    for z, leg_end in ((0, -h.back_leg - 3.5), (low, -h.dowel_pitch - h.back_leg - 3.5)):
        body += shape_at(z, ro) + h.box2(y0, y0 + h.saddle_t, leg_end, z)
    return body


# --- soft: one continuous round ribbon, generous radii
def soft_dock():
    return h.cut_dock_face(h.prism(h.dock_profile(), h.dock_w, soft_edge))


def soft_hook():
    b, t, r = h.back_y(), h.back_t, 17.0
    cy, cz = b + r, h.hook_z
    bowl = Pos(cy, cz) * Circle(r + t) - Pos(cy, cz) * Circle(r)
    bowl -= h.box2(cy - 60, cy + 60, cz, cz + 60)
    # the tip rolls outwards in a second, smaller curve
    ry, rz, rr = cy + r + t + 9.0, cz, 9.0
    roll = Pos(ry, rz) * Circle(rr + t) - Pos(ry, rz) * Circle(rr)
    roll -= h.box2(ry - 60, ry + 60, rz - 60, rz)
    roll -= h.box2(ry, ry + 60, rz - 60, rz + 60)
    roll += Pos(ry, rz + rr + t / 2) * Circle(t / 2)
    return h.prism(h.back_plate(cz) + bowl + roll, h.key_w, 2.0) + h.key()


# --- peg: plain square block, one tilted knobbed peg
def peg_dock():
    def square(z, ro):
        return h.box2(h.standoff - ro, h.standoff + ro, z, z + ro - 1.5)
    prof = dock_from(saddle_outline(square), peg_edge)
    return h.cut_dock_face(h.prism(prof, h.dock_w, peg_edge))


def peg_hook():
    b = h.back_y()
    plate = h.prism(h.back_plate(-78), h.key_w, peg_edge)
    root, tip = Vector(b - 3, -56), Vector(b + 44, -44)
    d = (tip - root).normalized()
    n = Vector(-d.Y, d.X)
    peg = poly(root + n * 7.5, tip + n * 5.5, tip - n * 5.5, root - n * 7.5)
    shaft = h.prism(peg, 15.0, 3.6)
    knob_c = tip + d * 1.5
    k0, k1 = knob_c - d * 5, knob_c + d * 5
    knob = poly(k0 + n * 9.5, k1 + n * 9.5, k1 - n * 9.5, k0 - n * 9.5)
    drop = (h.key_w - 15.0) / 2          # rest the shaft on the bed with the plate
    return plate + Pos(-drop, 0, 0) * shaft + h.prism(knob, h.key_w, 3.4) + h.key()


# --- fluted: fine ribs that run the whole way round every part
def fluted(profile, w):
    n = round(w / flute_pitch)
    p = w / n
    return Part() + [Pos((i - (n - 1) / 2) * p, 0, 0) * h.prism(profile, p, flute_depth)
                     for i in range(n)]


def fluted_dock():
    return h.cut_dock_face(fluted(h.dock_profile(), h.dock_w))


def fluted_hook():
    b, t, r = h.back_y(), h.back_t, h.hook_r
    cy, cz = b + r, h.hook_z
    bowl = Pos(cy, cz) * Circle(r + t) - Pos(cy, cz) * Circle(r)
    bowl -= h.box2(cy - 60, cy + 60, cz, cz + 60)
    tip = h.box2(cy + r, cy + r + t, cz, cz + 14) + Pos(cy + r + t / 2, cz + 14) * Circle(t / 2)
    return fluted(h.back_plate(cz) + bowl + tip, h.key_w) + h.key()


# --- facet: straight runs and 45 degree corners, no curves
def facet_dock():
    def oct_top(z, ro):
        c, k = h.standoff, ro * 0.52
        return poly((c - ro, z), (c - ro, z + k), (c - k, z + ro), (c + k, z + ro),
                    (c + ro, z + k), (c + ro, z))
    prof = dock_from(saddle_outline(oct_top), facet_edge)
    return h.cut_dock_face(h.prism(prof, h.dock_w, facet_edge))


def facet_hook():
    b, t = h.back_y(), h.back_t
    prof = poly((b - t, h.back_top), (b, h.back_top), (b, -64),
                (b + 13, -77), (b + 25, -77), (b + 37, -55), (b + 45, -57.5),
                (b + 30, -85.5), (b + 9.5, -85.5), (b - t, -69))
    return h.prism(prof, h.key_w, facet_edge) + h.key()


STYLES = {
    "soft": (soft_dock, soft_hook),
    "peg": (peg_dock, peg_hook),
    "fluted": (fluted_dock, fluted_hook),
    "facet": (facet_dock, facet_hook),
}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "models/output/home_rail_styles")
    out.mkdir(parents=True, exist_ok=True)
    for style, makers in STYLES.items():
        for kind, make in zip(("dock", "hook"), makers):
            p = h.flat(make())
            s = p.bounding_box().size
            print(f"{style:7s}{kind:5s} {s.X:6.1f} x {s.Y:6.1f} x {s.Z:5.1f}  "
                  f"{p.volume / 1000:5.1f} cm3  solids={len(p.solids())} valid={p.is_valid}")
            export_stl(p, str(out / f"{style}_{kind}.stl"), tolerance=0.02, angular_tolerance=0.15)
