"""Put a hand from an existing wall-hanger STL on the home rail connector.

The hand is only cut off its original wall plate at the wrist and scaled evenly;
its shape is not changed. It glues onto a square post on a back plate that
carries the same key as every other attachment.

The hanger STL is not in this repository because its licence is not known.
Defaults suit "funny_hanger.stl": the hand points along -Y, its plate is at +Y.
Needs build123d, numpy, trimesh and manifold3d.
Run: python middle_finger_hook.py hanger.stl [output_dir]
"""
import sys
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh
from build123d import Axis, Box, Pos, chamfer, export_stl

import home_rail as h

# ---------------------------------------------------------------- parameters
scale = 2.9
cut_y = 9.0                     # wrist cut, in the STL's own units
wrist = (1.2, 11.0)             # X and Z of the post there; keeps 2 mm of wall around it
post = (13.0, 12.0, 20.0)       # width, height, length
post_z = -53.5
post_clear = 0.2


def as_solid(mesh):
    mesh.merge_vertices()
    return mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, np.float32), np.asarray(mesh.faces, np.uint32)))


def as_mesh(solid):
    m = solid.to_mesh()
    return trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)


def hand(path):
    """The hand in its installed position."""
    solid = as_solid(trimesh.load(path)).trim_by_plane((0, -1, 0), -cut_y)
    solid = solid.translate((-wrist[0], -cut_y, -wrist[1])).rotate((0, 0, 180)).scale((scale,) * 3)
    pocket = [post[0] + 2 * post_clear, 2 * (post[2] + 0.5), post[1] + 2 * post_clear]
    solid -= mf.Manifold.cube(pocket, True)
    side = -(h.key_w - post[0]) / 2     # the post is level with the plate's bed side
    return solid.translate((side, h.back_y(), post_z))


def back():
    """Back plate with the key and the post; prints on its side, no supports."""
    w, ht, ln = post
    stub = Pos(0, h.back_y() + ln / 2 - 0.5, post_z) * Box(w, ln + 1, ht)
    stub = chamfer(stub.faces().sort_by(Axis.Y)[-1].edges(), 1.0)
    return (h.prism(h.back_plate(h.hook_plate_z), h.key_w)
            + Pos(-(h.key_w - w) / 2, 0, 0) * stub + h.key())


if __name__ == "__main__":
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "models/output/middle_finger_hook")
    out.mkdir(parents=True, exist_ok=True)
    plate = back()
    export_stl(plate, str(out / "installed_back.stl"), tolerance=0.02, angular_tolerance=0.15)
    export_stl(h.flat(plate), str(out / "back.stl"), tolerance=0.02, angular_tolerance=0.15)
    mesh = as_mesh(hand(sys.argv[1]))
    mesh.export(out / "installed_hand.stl")
    # print the hand on its side so the layers run along the finger
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), [0, 1, 0]))
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(out / "hand.stl")
    print("hand", np.round(mesh.extents, 1), f"{mesh.volume / 1000:.1f} cm3",
          "watertight", mesh.is_watertight, "bodies", len(mesh.split()))
