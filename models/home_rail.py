"""Home rail: an original modular wall rail on two wooden dowels.

Docks wrap around both dowels, so they cannot be lifted off. Thread them on from
the end before the end brackets go up; they slide anywhere along the dowels. The
wall brackets carry the same dock face. Every attachment has the same key on its
back: push it into the dock's upper window and drop it about 10 mm. A tongue
hooks behind the dock face, a peg below stops it twisting, and a sprung latch
closes over the tongue so it cannot be lifted out by accident. To remove, press
the paddle on the side of the dock towards the wall and lift.

The blocks are round where they wrap the dowels, with a flat face between them for
the attachments; the hooks are a dipped arch with a ball on the end.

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
dowel_pitch = 68.0      # upper to lower dowel, centre to centre
cup_clear = 0.35        # radial clearance, dowel in wall bracket
saddle_clear = 0.5      # radial clearance, dowel in attachment saddle
standoff = 21.0         # wall to dowel axis
dowel_len = 914.4       # 36 in dowel, only used for the preview
edge = 0.8              # chamfer on the flat faces
blend = 3.0             # radius that fills inside corners

# wall brackets
plate_t = 6.0
screw_out = 29.0        # screw centres beyond the outer dowel axes
plate_out = 39.0        # plate ends beyond the outer dowel axes
screw_d = 5.4           # clearance for a #10 screw
head_d = 11.0           # countersunk head
head_depth = 3.0
end_cap = 4.0           # closed end of the cup

# dock: a round block around each dowel, with the face that takes the key
dock_w = 32.0
saddle_t = 7.0          # also the thickness of the dock face
lower_play = 1.0        # extra room above and below the lower dowel
face_bottom = -dowel_pitch     # the flat face ends where the lower block curves away

# key: shared by every attachment. Tune key_clear if the fit is loose or tight.
key_w = 18.0
key_clear = 0.3         # each side, key to window
bridge_sag = 0.4        # extra room under the bridged side of the windows, up on the bed
key_seat = -34.0        # the neck rests here, on the lower edge of the window
key_neck = 8.0
key_drop = 9.0          # how far the tongue hangs behind the face
key_t = 6.5             # tongue thickness
key_wedge = (0.15, 0.7)  # gap behind the face at the root and at the tip
key_lift = 9.4          # lift needed to free the tongue
# latch: a leaf standing on the lower block, with a head that fills the gap
# between the tongue and the upper block, so a lift is stopped in compression
latch_t = 2.0
latch_gap = 0.7         # leaf to the back of the tongue
latch_over = 3.2        # how far the head reaches over the tongue
latch_play = (0.4, 0.8)  # head to tongue, head to upper block
latch_root = 2.0        # gusset where the leaf stands
paddle = 11.0           # how far the round release sticks out of the dock's side
paddle_r = 3.5
peg_z = (-67.0, -60.0)
peg_l = 4.0
back_t = 7.0            # attachment back plate
back_gap = 0.2          # back plate to dock face
back_top = -14.0
back_r = 5.0            # rounds the front corners of the back plate

# hook: an arch that dips so straps settle in it, with a ball on the end
hook_plate_z = -73.0
arch_reach = 47.0       # back plate to the end of the arch
arch_top = -40.0
arch_low = (-68.0, -53.0)       # underside at the plate and at the ball
dip_r = 26.0
dip_c = (19.0, -28.0)   # centre of the dip, out from the plate and up
arch_ch = 2.4
ball_r = 12.5
ball_c = (48.0, -44.0)
# round ball: a separate part that glues onto a post, so no flat shows
round_reach = 42.0      # back plate to the end of the arch, where the dip ends
round_z = -47.0
round_seat = 8.5        # ball centre to the face that meets the arch; prints on it
pin = (9.0, 9.0)        # square post, side and length
pin_clear = 0.15

# shelf
cheek_t = 6.0
cheek_low_z = -80.0     # where the brace meets the spine
tray_w = 230.0
tray_d = 105.0
tray_t = 3.2
tray_rim = 9.0
tray_wall = 2.4
tray_gap = 1.0          # tray to dock face
shelf_z = -18.0         # underside of the tray
cheek_span = 150.0      # centre to centre
tab_l = 14.0
tab_clear = 0.3
tray_r = 3.0
tab_inset = 22.0        # tab centre from the front and back of the tray

# sunglasses rack
rack_w = 50.0           # the key sits flush with one side so it prints without support
rack_t = 4.5
rack_tiers = 3
rack_first = 24.0       # stem face to first lip centre
rack_pitch = 38.0
rack_drop = 16.0
rack_lip = 46.0
rack_floor_z = -54.0    # floor centre at the first lip

# bag dispenser
clip_span = 46.0
bin_w = 110.0
bin_d = 82.0
bin_h = 160.0
bin_top = -3.0
bin_wall = 2.0
bin_floor = 2.4
bin_r = 6.0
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


def face_y():
    """Front of the dock face."""
    return spine_y() + saddle_t


def back_y():
    """Front of an attachment's back plate."""
    return face_y() + back_gap + back_t


def key_profile():
    y_b, y_f = spine_y(), face_y()
    root, tip = key_wedge
    y_o = y_b - root - key_t
    z_t, z_s, z_e = key_seat + key_neck, key_seat, key_seat - key_drop
    tongue = make_face(Polyline(
        (y_o, z_t - 0.8), (y_o + 0.8, z_t), (y_f + 1, z_t), (y_f + 1, z_s), (y_b - root, z_s),
        (y_b - tip, z_e), (y_o + 1.5, z_e), (y_o, z_e + 1.5), close=True))
    return tongue + box2(y_f - peg_l, y_f + 1, *peg_z)


def key(x=0):
    """The key as its own solid, so styling an attachment never alters the fit."""
    return Pos(x, 0, 0) * prism(key_profile(), key_w, 0)


def back_plate(bottom, top=back_top):
    y_0, y_1, r = face_y() + back_gap, back_y(), back_r
    return make_face([
        Line((y_1, bottom + r), (y_1, top - r)), RadiusArc((y_1, top - r), (y_1 - r, top), -r),
        Line((y_1 - r, top), (y_0, top)), Line((y_0, top), (y_0, bottom)),
        Line((y_0, bottom), (y_1 - r, bottom)), RadiusArc((y_1 - r, bottom), (y_1, bottom + r), -r)])


def cut_dock_face(p):
    """Windows for the key, plus the space the tongue needs behind the face."""
    w = key_w + 2 * key_clear + bridge_sag
    x = bridge_sag / 2
    y_b, y_f = spine_y(), face_y()
    top = key_seat + key_neck + key_lift + 0.6
    p -= Pos(x, (y_b + y_f) / 2, (key_seat + top) / 2) * Box(w, saddle_t + 1, top - key_seat)
    y_o = y_b - key_wedge[0] - key_t - 0.6
    z_e = key_seat - key_drop - 0.6
    p -= Pos(x, (y_o + y_b) / 2, (z_e + top) / 2) * Box(w, y_b - y_o, top - z_e)
    lo, hi = peg_z[0] - 0.4, peg_z[1] + key_lift + 0.6
    d = peg_l + 0.5
    p -= Pos(x, y_f - d / 2 + 0.5, (lo + hi) / 2) * Box(w, d + 1, hi - lo)
    return p


def block(z):
    """Round block around a dowel whose axis is at height z."""
    return Pos(standoff, z) * Circle(saddle_ri + saddle_t)


def latch():
    """Sprung leaf with its head over the tongue, and the paddle that frees it."""
    ro = saddle_ri + saddle_t
    y_t = spine_y() - key_wedge[0] - key_t      # back of the tongue
    y_f = y_t - latch_gap
    y_r = y_f - latch_t
    z_0, z_1 = -dowel_pitch + ro, -ro - 0.4     # low enough to swing back under the block
    z_h = key_seat + key_neck + latch_play[0]
    g = latch_root
    leaf = make_face(Polyline(
        (y_r - g, z_0 - 2), (y_r - g, z_0), (y_r, z_0 + g), (y_r, z_1), (y_t + latch_over, z_1),
        (y_t + latch_over, z_h), (y_f, z_h), (y_f, z_0 + g), (y_f + g, z_0), (y_f + g, z_0 - 2), close=True))
    # the head follows the round underside of the upper block
    leaf -= Pos(standoff, 0) * Circle(ro + latch_play[1])
    press = Pos((y_r + y_t + latch_over) / 2, z_h + paddle_r) * Circle(paddle_r)
    return prism(leaf, dock_w, 0) + Pos(dock_w / 2 + (paddle - 1) / 2, 0, 0) * prism(press, paddle + 1, 0)


def dock_profile():
    body = box2(spine_y(), face_y(), face_bottom, 0) + block(0) + block(-dowel_pitch)
    body -= Pos(standoff, 0) * Circle(saddle_ri)
    for dz in (-lower_play, lower_play):
        body -= Pos(standoff, dz - dowel_pitch) * Circle(saddle_ri)
    return body - Pos(standoff, -dowel_pitch) * Rectangle(2 * saddle_ri, 2 * lower_play)


# ----------------------------------------------------------------------- parts
def dock():
    return cut_dock_face(prism(dock_profile(), dock_w)) + latch()


def bracket(through):
    w = dock_w
    ri = dowel_d / 2 + cup_clear
    ro = saddle_ri + saddle_t
    prof = box2(0, plate_t, -dowel_pitch - plate_out, plate_out)
    bore = None
    for z in (0, -dowel_pitch):
        prof += block(z) + box2(0, standoff, z - ro, z + ro)     # round in front, solid to the wall
        hole = Pos(standoff, z) * Circle(ri)
        bore = hole if bore is None else bore + hole
    prof += box2(spine_y(), face_y(), face_bottom, 0)
    p = prism(prof, w)
    depth = w if through else w - end_cap
    p -= extrude(Plane.YZ.offset(w / 2 - depth) * bore, depth, dir=(1, 0, 0))
    for z in (screw_out, -dowel_pitch - screw_out):
        axis = Plane((0, 0, z), z_dir=(0, 1, 0))
        p -= extrude(axis * Circle(screw_d / 2), plate_t)
        p -= Plane((0, plate_t - head_depth / 2, z), z_dir=(0, 1, 0)) * Cone(
            screw_d / 2, head_d / 2, head_depth)
    return cut_dock_face(p) + latch()


def arch_part(reach):
    b = back_y()
    slope = (arch_low[1] - arch_low[0]) / arch_reach
    arch = make_face(Polyline((b - 3, arch_top), (b + reach, arch_top),
                              (b + reach, arch_low[0] + slope * reach), (b - 3, arch_low[0]), close=True))
    arch -= Pos(b + dip_c[0], dip_c[1]) * Circle(dip_r)
    return prism(back_plate(hook_plate_z), key_w) + prism(arch, key_w, arch_ch) + key()


def hook():
    """One piece. The ball has a flat on each side, level with the arch."""
    ball = Pos(0, back_y() + ball_c[0], ball_c[1]) * Rotation(0, 90, 0) * Sphere(ball_r)
    ball &= Pos(0, back_y() + ball_c[0], ball_c[1]) * Box(key_w, 3 * ball_r, 3 * ball_r)
    return arch_part(arch_reach) + ball


def round_hook():
    """Arch with a square post for the round ball."""
    a, ln = pin
    post = Pos(0, back_y() + round_reach + ln / 2 - 0.5, round_z) * Box(a, ln + 1, a)
    post = chamfer(post.faces().sort_by(Axis.Y)[-1].edges(), 0.8)
    return arch_part(round_reach) + Pos(-(key_w - a) / 2, 0, 0) * post


def round_ball():
    a, ln = pin[0] + 2 * pin_clear, pin[1] + 0.5
    face = back_y() + round_reach
    ball = Pos(0, face + round_seat, round_z) * Rotation(-90, 0, 0) * Sphere(ball_r)
    lo, hi = face, face + round_seat + ball_r - 0.1
    ball &= Pos(0, (lo + hi) / 2, round_z) * Box(3 * ball_r, hi - lo, 3 * ball_r)
    return ball - Pos(-(key_w - pin[0]) / 2, face + ln / 2, round_z) * Box(a, ln, a)


def shelf_y0():
    return face_y() + tray_gap


def tab_ys():
    y0 = shelf_y0()
    return y0 + tab_inset, y0 + tray_d - tab_inset


def cheek():
    t = cheek_t
    y_in = face_y() + back_gap
    y_tip = shelf_y0() + tray_d - 8
    arm = box2(y_in, y_tip, shelf_z - t, shelf_z)
    brace = bar((y_in + t / 2, cheek_low_z), (y_tip - t / 2, shelf_z - t / 2), t)
    brace -= box2(-50, 300, shelf_z, 100)
    prof = soften(back_plate(cheek_low_z, shelf_z) + arm + brace)
    for y in tab_ys():
        prof += box2(y - tab_l / 2, y + tab_l / 2, shelf_z - 1, shelf_z + tray_t - 0.4)
    return prism(prof, key_w, 0.6) + key()


def tray():
    y0 = shelf_y0()
    c = Pos(0, y0 + tray_d / 2, shelf_z)
    p = c * extrude(RectangleRounded(tray_w, tray_d, tray_r), tray_rim)
    p -= c * Pos(0, 0, tray_t) * extrude(
        RectangleRounded(tray_w - 2 * tray_wall, tray_d - 2 * tray_wall, tray_r - tray_wall), tray_rim)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].edges(), 0.8)
    for x in (-cheek_span / 2, cheek_span / 2):
        for y in tab_ys():
            p -= Pos(x, y, shelf_z) * Box(key_w + 2 * tab_clear, tab_l + 2 * tab_clear, 3 * tray_t)
    return p


def rack():
    t = rack_t
    y_out = back_y()
    prev = (y_out - t / 2, rack_floor_z + rack_drop * rack_first / rack_pitch)
    extra = None
    for i in range(rack_tiers):
        foot = (y_out + rack_first + i * rack_pitch, rack_floor_z - i * rack_drop)
        tip = (foot[0], foot[1] + rack_lip)
        piece = bar(prev, foot, t) + bar(foot, tip, t)
        extra = piece if extra is None else extra + piece
        prev = foot
    body = prism(soften(back_plate(-80) + extra), rack_w, 0.6)
    return body + key((key_w - rack_w) / 2)


def clip():
    y_out = back_y()
    y_c = y_out + catch_gap
    catch = box2(y_out - 1, y_c + catch_t, catch_z - 5, catch_z)
    catch += box2(y_c, y_c + catch_t, catch_z - 5, catch_z + catch_h - catch_t / 2)
    catch += Pos(y_c + catch_t / 2, catch_z + catch_h - catch_t / 2) * Circle(catch_t / 2)
    return prism(back_plate(-80) + catch, key_w, 0.6) + key()


def bag_bin():
    y0 = back_y() + 0.2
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
        p -= Pos(x, y0, catch_z - h / 2) * Box(key_w + 2 * slot_clear, 6 * bin_wall, h)
    return p


# ------------------------------------------------------------- print and export
def flat(p):
    """X-extruded parts print on their side so layers run along the load."""
    return bed(Rotation(0, -90, 0) * p)


def bed(p):
    b = p.bounding_box()
    return Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z) * p


def flat_flipped(p):
    return bed(Rotation(0, 90, 0) * p)


def build():
    """Installed part, print orientation, quantity for two rails."""
    end = bracket(False)      # cup opens towards +X, so it goes on the -X end
    return {
        "end_bracket_a": (end, flat, 2),
        "end_bracket_b": (mirror(end, Plane.YZ), flat_flipped, 2),
        "middle_bracket": (bracket(True), flat, 2),
        "dock": (dock(), flat, 7),
        "coat_hook": (hook(), flat, 8),
        "shelf_cheek": (cheek(), flat, 2),
        "shelf_tray": (tray(), bed, 1),
        "sunglasses_rack": (rack(), flat, 1),
        "bag_clip": (clip(), flat, 2),
        "bag_bin": (bag_bin(), bed, 1),
    }


def round_ball_option():
    """Use these two, glued together, in place of each coat_hook."""
    return {
        "coat_hook_arch": (round_hook(), flat, 8),
        "coat_hook_ball": (round_ball(), lambda p: bed(Rotation(90, 0, 0) * p), 8),
    }


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "models/output/home_rail")
    out.mkdir(parents=True, exist_ok=True)
    for name, (part, orient, qty) in {**build(), **round_ball_option()}.items():
        p = orient(part)
        s = p.bounding_box().size
        print(f"{name:16s} x{qty}  {s.X:6.1f} x {s.Y:6.1f} x {s.Z:6.1f}  "
              f"{p.volume / 1000:6.1f} cm3  solids={len(p.solids())} valid={p.is_valid}")
        export_stl(p, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.15)
        export_step(p, str(out / f"{name}.step"))
