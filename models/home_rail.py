"""Home rail: an original wall rail on two wooden dowels, with lift-on attachments.

Every attachment drops over both dowels on two open saddles. The upper dowel
carries the weight and the lower one stops it swinging or tipping. It lifts off
by hand and slides anywhere between the brackets.

Axes as installed: X along the rail, Y out from the wall (wall is Y = 0),
Z up, with the upper dowel axis at Z = 0. All dimensions in mm.
Run: python home_rail.py [output_dir]
"""
import sys
from math import cos, radians, sin
from pathlib import Path

from build123d import *

# ---------------------------------------------------------------- parameters
dowel_d = 19.05         # measured dowel diameter (3/4 in); change this to refit all
dowel_pitch = 64.0      # upper to lower dowel, centre to centre
cup_clear = 0.35        # radial clearance, dowel in wall bracket
saddle_clear = 0.5      # radial clearance, dowel in attachment saddle
standoff = 21.0         # wall to dowel axis
dowel_len = 914.4       # 36 in dowel, only used for the preview
edge = 1.0              # chamfer on the flat faces
blend = 5.0             # radius that fills inside corners

# wall brackets
plate_t = 6.0
ring_t = 5.5
screw_out = 27.0        # screw centres beyond the outer dowel axes
plate_out = 38.0        # plate ends beyond the outer dowel axes
screw_d = 5.4           # clearance for a #10 screw
head_d = 11.0           # countersunk head
head_depth = 3.0
end_w = 24.0
end_cap = 4.0           # closed end of the cup
mid_w = 20.0

# saddle shared by all attachments
saddle_t = 7.0
back_leg = 6.0          # how far the rear legs drop below the dowel axes
lower_gap = 1.5         # extra room above the lower dowel, so the upper one carries

# hook
hook_w = 18.0
hook_z = -62.0          # centre of the hook bowl
hook_r = 15.0           # inside radius of the hook
hook_t = 8.0
hook_rise = 16.0
hook_lean = 18.0        # degrees the tip leans outward

# shelf
cheek_w = 10.0
cheek_t = 7.0
cheek_low_z = -80.0     # where the brace meets the spine
tray_w = 230.0
tray_d = 105.0
tray_t = 3.2
tray_rim = 9.0
tray_wall = 2.4
tray_gap = 5.5          # tray to saddle front, clears the inside corner blend
shelf_z = -20.0         # underside of the tray
cheek_span = 150.0      # centre to centre
tab_l = 14.0
tab_clear = 0.3
tab_inset = 22.0        # tab centre from the front and back of the tray

# sunglasses rack
rack_w = 60.0
rack_t = 4.5
rack_tiers = 3
rack_first = 24.0       # stem face to first lip centre
rack_pitch = 38.0
rack_drop = 16.0
rack_lip = 46.0
rack_floor_z = -54.0    # floor centre at the first lip

# bag dispenser
clip_w = 12.0
clip_span = 60.0
bin_w = 110.0
bin_d = 82.0
bin_h = 160.0
bin_top = -3.0
bin_wall = 2.0
bin_floor = 2.4
bin_r = 22.0
bin_hole = (62.0, 38.0)
catch_gap = 2.8
catch_t = 4.0
catch_h = 13.0
catch_z = -36.0         # seat of the catch
slot_clear = 0.5
window_w = 9.0
window_h = 88.0
window_pitch = 20.0
window_n = 4

# --------------------------------------------------------------------- helpers
saddle_ri = dowel_d / 2 + saddle_clear


def box2(y0, y1, z0, z1):
    return Pos((y0 + y1) / 2, (z0 + z1) / 2) * Rectangle(abs(y1 - y0), abs(z1 - z0))


def bar(p, q, t):
    """Round-ended bar between two points in the YZ profile."""
    p, q = Vector(*p), Vector(*q)
    d = q - p
    n = Vector(-d.Y, d.X).normalized() * (t / 2)
    body = make_face(Polyline(p + n, q + n, q - n, p - n, close=True))
    return body + Pos(p.X, p.Y) * Circle(t / 2) + Pos(q.X, q.Y) * Circle(t / 2)


def soften(profile, r=blend):
    """Fill inside corners without moving the outside ones."""
    return offset(offset(profile, r, kind=Kind.ARC), -r, kind=Kind.ARC)


def prism(profile, w, ch=edge):
    """Extrude a YZ profile along X, centred, with chamfered flat faces."""
    s = Plane.YZ.offset(-w / 2) * profile
    part = extrude(s, w, dir=(1, 0, 0))
    ends = part.edges().group_by(Axis.X)
    return chamfer(ends[0] + ends[-1], ch) if ch else part


def spine_y():
    """Inner face of the spine that runs down in front of the dowels."""
    return standoff + saddle_ri


def hang_profile(t, extra, spine_bottom):
    """Spine with a saddle over each dowel, plus the attachment's own profile."""
    y_in = spine_y()
    y_mid = standoff - saddle_ri - t / 2          # rear leg centreline
    low = -dowel_pitch + lower_gap
    body = box2(y_in, y_in + t, spine_bottom, 0) + extra
    for z, leg_end in ((0, -back_leg), (low, -dowel_pitch - back_leg)):
        body += Pos(standoff, z) * Circle(saddle_ri + t) - box2(-60, 200, z - 60, z)
        body += box2(y_mid - t / 2, y_mid + t / 2, leg_end, z)
        body += Pos(y_mid, leg_end) * Circle(t / 2)
    body = soften(body)
    for z, end in ((0, -back_leg - t), (low, -dowel_pitch - back_leg - t)):
        body -= Pos(standoff, z) * Circle(saddle_ri)
        body -= box2(standoff - saddle_ri, y_in, end, z)
    return body


# ----------------------------------------------------------------------- parts
def bracket(w, through):
    ri = dowel_d / 2 + cup_clear
    ro = ri + ring_t
    prof = box2(0, plate_t, -dowel_pitch - plate_out, plate_out)
    bore = None
    for z in (0, -dowel_pitch):
        prof += Pos(standoff, z) * Circle(ro) + box2(0, standoff, z - ro * 0.62, z + ro * 0.62)
        hole = Pos(standoff, z) * Circle(ri)
        bore = hole if bore is None else bore + hole
    p = prism(soften(prof, 4.0), w)
    depth = w if through else w - end_cap
    p -= extrude(Plane.YZ.offset(w / 2 - depth) * bore, depth, dir=(1, 0, 0))
    for z in (screw_out, -dowel_pitch - screw_out):
        axis = Plane((0, 0, z), z_dir=(0, 1, 0))
        p -= extrude(axis * Circle(screw_d / 2), plate_t)
        p -= Plane((0, plate_t - head_depth / 2, z), z_dir=(0, 1, 0)) * Cone(
            screw_d / 2, head_d / 2, head_depth)
    return p


def hook():
    y_out = standoff + saddle_ri + saddle_t
    cy = y_out + hook_r
    cz = hook_z
    r_mid = hook_r + hook_t / 2
    bowl = Pos(cy, cz) * Circle(hook_r + hook_t) - Pos(cy, cz) * Circle(hook_r)
    bowl -= box2(cy - 60, cy + 60, cz, cz + 60)
    a = radians(hook_lean)
    start = (cy + r_mid, cz)
    tip = (start[0] + hook_rise * sin(a), cz + hook_rise * cos(a))
    extra = bowl + bar(start, tip, hook_t) + Pos(*tip) * Circle(hook_t * 0.68)
    return prism(hang_profile(saddle_t, extra, cz), hook_w, 1.5)


def shelf_y0():
    return standoff + saddle_ri + saddle_t + tray_gap


def tab_ys():
    y0 = shelf_y0()
    return y0 + tab_inset, y0 + tray_d - tab_inset


def cheek():
    y_in = standoff + saddle_ri
    y_tip = shelf_y0() + tray_d - 8
    t = cheek_t
    arm = box2(y_in, y_tip, shelf_z - t, shelf_z)
    brace = bar((y_in + t / 2, cheek_low_z), (y_tip - t / 2, shelf_z - t / 2), t)
    brace -= box2(-50, 300, shelf_z, 100)
    prof = hang_profile(saddle_t, arm + brace, cheek_low_z)
    for y in tab_ys():
        prof += box2(y - tab_l / 2, y + tab_l / 2, shelf_z - 1, shelf_z + tray_t - 0.4)
    return prism(prof, cheek_w, 0.6)


def tray():
    y0 = shelf_y0()
    c = Pos(0, y0 + tray_d / 2, shelf_z)
    p = c * extrude(RectangleRounded(tray_w, tray_d, 12), tray_rim)
    p -= c * Pos(0, 0, tray_t) * extrude(
        RectangleRounded(tray_w - 2 * tray_wall, tray_d - 2 * tray_wall, 12 - tray_wall), tray_rim)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].edges(), 0.8)
    for x in (-cheek_span / 2, cheek_span / 2):
        for y in tab_ys():
            p -= Pos(x, y, shelf_z) * Box(cheek_w + 2 * tab_clear, tab_l + 2 * tab_clear, 3 * tray_t)
    return p


def rack():
    t = rack_t
    y_out = standoff + saddle_ri + t
    prev = (y_out - t / 2, rack_floor_z + rack_drop * rack_first / rack_pitch)
    extra = None
    for i in range(rack_tiers):
        foot = (y_out + rack_first + i * rack_pitch, rack_floor_z - i * rack_drop)
        tip = (foot[0], foot[1] + rack_lip)
        piece = bar(prev, foot, t) + bar(foot, tip, t)
        extra = piece if extra is None else extra + piece
        prev = foot
    return prism(hang_profile(t, extra, -dowel_pitch - back_leg), rack_w, 0.6)


def clip():
    y_out = standoff + saddle_ri + saddle_t
    y_c = y_out + catch_gap
    catch = box2(y_out - 1, y_c + catch_t, catch_z - 5, catch_z)
    catch += box2(y_c, y_c + catch_t, catch_z - 5, catch_z + catch_h - catch_t / 2)
    catch += Pos(y_c + catch_t / 2, catch_z + catch_h - catch_t / 2) * Circle(catch_t / 2)
    prof = hang_profile(saddle_t, box2(y_out - 2, y_out, -50, -40), -dowel_pitch - back_leg)
    return prism(prof + catch, clip_w, 0.6)


def bag_bin():
    y0 = standoff + saddle_ri + saddle_t + 0.2
    z0 = bin_top - bin_h
    c = Pos(0, y0 + bin_d / 2, z0)
    p = c * extrude(RectangleRounded(bin_w, bin_d, bin_r), bin_h)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].edges(), 1.6)
    p -= c * Pos(0, 0, bin_floor) * extrude(
        RectangleRounded(bin_w - 2 * bin_wall, bin_d - 2 * bin_wall, bin_r - bin_wall), bin_h)
    p -= c * extrude(SlotOverall(*bin_hole), bin_floor * 3, both=True)
    # view slots in the front, round-topped so they print without support
    for i in range(window_n):
        x = (i - (window_n - 1) / 2) * window_pitch
        pl = Plane((x, y0 + bin_d + 1, z0 + bin_h / 2), x_dir=(0, 0, 1), z_dir=(0, -1, 0))
        p -= extrude(pl * SlotOverall(window_h, window_w), 12)
    # openings in the back wall; their top edge hangs on the clip catches
    h = catch_h + 5 + 1.5
    for x in (-clip_span / 2, clip_span / 2):
        p -= Pos(x, y0, catch_z - h / 2) * Box(clip_w + 2 * slot_clear, 6 * bin_wall, h)
    return p


# ------------------------------------------------------------- print and export
def flat(p):
    """X-extruded parts print on their side so layers run along the load."""
    return bed(Rotation(0, -90, 0) * p)


def bed(p):
    b = p.bounding_box()
    return Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z) * p


def build():
    return {
        "end_bracket": (bracket(end_w, False), flat, 4),
        "middle_bracket": (bracket(mid_w, True), flat, 2),
        "coat_hook": (hook(), flat, 8),
        "shelf_cheek": (cheek(), flat, 2),
        "shelf_tray": (tray(), bed, 1),
        "sunglasses_rack": (rack(), flat, 1),
        "bag_clip": (clip(), flat, 2),
        "bag_bin": (bag_bin(), bed, 1),
    }


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "models/output/home_rail")
    out.mkdir(parents=True, exist_ok=True)
    for name, (part, orient, qty) in build().items():
        p = orient(part)
        s = p.bounding_box().size
        print(f"{name:16s} x{qty}  {s.X:6.1f} x {s.Y:6.1f} x {s.Z:6.1f}  "
              f"{p.volume / 1000:6.1f} cm3  solids={len(p.solids())} valid={p.is_valid}")
        export_stl(p, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.15)
        export_step(p, str(out / f"{name}.step"))
