import build123d as bd
from cad import model

cable = 5.0        # mm, cable diameter
clearance = 0.4    # mm, added to each cable slot
count = 3
pitch = 10.0       # mm between cables
depth = 16.0       # mm along the cables
height = 12.0      # mm
tab = 16.0         # mm, screw tab length
tab_t = 5.0        # mm, screw tab thickness
screw = 4.5        # mm, M4 clearance hole
head = 9.0         # mm, countersink diameter
mouth = 4.2        # mm, slot opening, narrower than the cable


@model
def cable_clip():
    block_l = count * pitch + 4
    slot = cable + clearance
    slot_z = height - slot / 2 - 1.6
    body = bd.Pos(0, 0, height / 2) * bd.Box(block_l, depth, height)
    body = bd.fillet(body.edges().filter_by(bd.Axis.Z), 2.5)
    tab_x = -block_l / 2 - tab / 2 + 3
    plate = bd.Pos(tab_x, 0, tab_t / 2) * bd.Box(tab + 6, depth, tab_t)
    plate = bd.fillet(plate.edges().filter_by(bd.Axis.Z).group_by(bd.Axis.X)[0], 6)
    part = body + plate
    for i in range(count):
        x = (i - (count - 1) / 2) * pitch
        part -= bd.Pos(x, 0, slot_z) * bd.Rot(90, 0, 0) * bd.Cylinder(slot / 2, depth * 2)
        part -= bd.Pos(x, 0, height) * bd.Box(mouth, depth * 2, 2 * (height - slot_z))
    hole_x = tab_x - 2
    part -= bd.Pos(hole_x, 0, 0) * bd.Cylinder(screw / 2, 40)
    part -= bd.Pos(hole_x, 0, tab_t - (head - screw) / 4) * bd.Cone(screw / 2, head / 2, (head - screw) / 2)
    part.label = "cable_clip"
    part.color = "#d9572b"
    return part


if __name__ == "__main__":
    cable_clip()
