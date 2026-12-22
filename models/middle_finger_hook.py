"""Middle finger hook for the home rail, posed from an existing hand model.

The hand is the MIT-licensed generic hand in third_party/webxr-generic-hand.
Its own finger joints are used to close the fist and to curl the middle finger
into the arch that things hang from. The hand glues onto a square post on a
back plate that carries the same key as every other attachment.

Needs build123d, numpy, scipy, scikit-image, trimesh, libigl and manifold3d.
Run: python middle_finger_hook.py [output_dir]
"""
import json
import struct
import sys
from pathlib import Path

import igl
import manifold3d as mf
import numpy as np
import trimesh
from build123d import Axis, Box, Pos, chamfer, export_stl
from scipy import ndimage
from scipy.spatial.transform import Rotation
from skimage.measure import marching_cubes

import home_rail as h

SOURCE = Path(__file__).parent / "third_party/webxr-generic-hand/right.glb"

# ---------------------------------------------------------------- parameters
hand_scale = 0.66
hand_pitch = 20.0                               # degrees, whole hand tilted up
curl = {                                        # bend at knuckle, middle joint, end joint
    "index": (88, 102, 60),
    "middle": (-27, 52, 54),
    "ring": (88, 102, 60),
    "pinky": (86, 102, 60),
}
thumb = ((0, 20, 25), (0, 45, 0), (0, 60, 0))   # rotation vectors in degrees
finger_fat = 1.5                                # middle finger thickness, for strength
finger_long = (0.95, 1.65)                      # first bone, and the two beyond it
cut_behind_knuckle = 26.0                       # where the fist is cut to meet the plate
voxel = 0.6
fill_r = 7.0                                    # closes the hollows inside the fist
smooth = 0.8

post = (13.0, 12.0, 18.0)                       # width, height, length
post_z = -56.0
post_in_hand = -5.0                             # post centre, relative to the knuckle height
post_clear = 0.2

BONES = {"index": (6, 7, 8, 9), "middle": (11, 12, 13, 14),
         "ring": (16, 17, 18, 19), "pinky": (21, 22, 23, 24)}


# ---------------------------------------------------------------- hand model
def read_hand():
    """Vertices (mm), triangles, per-joint weights and joint positions."""
    raw = SOURCE.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, blob = json.loads(raw[20:20 + n]), raw[28 + n:]
    kinds = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def read(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        c, t = width[a["type"]], np.dtype(kinds[a["componentType"]])
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = view.get("byteStride") or c * t.itemsize
        return np.stack([np.frombuffer(blob, t, c, start + k * step)
                         for k in range(a["count"])]).astype(float)

    prim = doc["meshes"][0]["primitives"][0]
    at = prim["attributes"]
    v = read(at["POSITION"]) * 1000
    f = read(prim["indices"]).astype(int).reshape(-1, 3)
    w = np.zeros((len(v), 25))
    np.add.at(w, (np.arange(len(v))[:, None], read(at["JOINTS_0"]).astype(int)), read(at["WEIGHTS_0"]))
    w /= w.sum(1, keepdims=True)
    inv = read(doc["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    joints = np.array([np.linalg.inv(m)[:3, 3] for m in inv]) * 1000
    # merge vertices that were split for texture seams
    _, first, back = np.unique(np.round(v, 3), axis=0, return_index=True, return_inverse=True)
    f = back.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return v[first], f, w[first], joints


def refine(v, f, w):
    """One Loop subdivision that carries the joint weights along."""
    x = np.c_[v, w]
    x = np.c_[x, np.zeros((len(x), (-x.shape[1]) % 3))]
    parts = [trimesh.remesh.subdivide_loop(x[:, k:k + 3], f, iterations=1)
             for k in range(0, x.shape[1], 3)]
    x = np.hstack([p[0] for p in parts])[:, :3 + w.shape[1]]
    w = np.clip(x[:, 3:], 0, None)
    return x[:, :3], parts[0][1], w / w.sum(1, keepdims=True)


def turn(point, rotvec):
    m = np.eye(4)
    m[:3, :3] = Rotation.from_rotvec(np.radians(rotvec)).as_matrix()
    m[:3, 3] = point - m[:3, :3] @ point
    return m


def pose_hand():
    """Pose the hand and return it with fingers along +Y and palm up."""
    v, f, w, joints = read_hand()
    v, f, w = refine(v, f, w)
    joints = joints.copy()

    # thicken and stretch the middle finger along its own bones
    c = list(BONES["middle"])
    base, d = joints[c[0]].copy(), joints[c[3]] - joints[c[0]]
    d /= np.linalg.norm(d)
    knots = (joints[c] - base) @ d
    seg = np.diff(knots) * np.array([finger_long[0], finger_long[1], finger_long[1]])
    new_knots = np.r_[0, np.cumsum(seg)]
    t = (v - base) @ d
    core = np.stack([np.interp(np.clip(t, 0, None), knots, joints[c][:, k]) for k in range(3)], 1)
    core += np.outer(t - (core - base) @ d, d)
    shift = np.where(t > knots[-1], t - knots[-1] + new_knots[-1],
                     np.where(t < 0, t, np.interp(t, knots, new_knots))) - t
    ramp = w[:, c].sum(1)[:, None]
    v = v + ((v - core) * (finger_fat - 1) + np.outer(shift, d)) * ramp
    joints[c] += np.outer(new_knots - knots, d)

    move = np.repeat(np.eye(4)[None], 25, 0)
    for name, (a, b, e, tip) in BONES.items():
        axis = np.cross(joints[b] - joints[a], [-1, 0, 0])
        axis /= np.linalg.norm(axis)
        m = np.eye(4)
        for j, angle in zip((a, b, e), curl[name]):
            m = m @ turn(joints[j], axis * angle)
            move[j] = m
        move[tip] = m
    m = np.eye(4)
    for j, r in zip((1, 2, 3), thumb):
        m = m @ turn(joints[j], np.array(r, float))
        move[j] = m
    move[4] = m
    v = np.einsum("vj,jab,vb->va", w, move, np.c_[v, np.ones(len(v))])[:, :3]
    joints = np.array([(move[j] @ np.r_[joints[j], 1])[:3] for j in range(25)])

    tilt = Rotation.from_euler("x", hand_pitch, degrees=True).as_matrix()

    def place(p):
        return np.c_[-p[:, 2], -p[:, 1], -p[:, 0]] @ tilt.T * hand_scale

    v, joints = place(v), place(joints)
    origin = np.array([joints[c[1]][0], joints[c[0]][1] - cut_behind_knuckle, joints[c[0]][2]])
    return v - origin, f, joints - origin


def solid_hand():
    """Fuse overlaps and fill hollows so the hand prints as one solid."""
    v, f, joints = pose_hand()
    lo, hi = v.min(0) - 6, v.max(0) + 6
    lo[1] = -5
    n = np.ceil((hi - lo) / voxel).astype(int)
    axes = [lo[i] + voxel * np.arange(n[i]) for i in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    inside = np.abs(igl.fast_winding_number(v, f.astype(np.int64), grid).reshape(n)) > 0.5
    grown = ndimage.distance_transform_edt(~inside) * voxel < fill_r
    closed = ndimage.distance_transform_edt(grown) * voxel > fill_r + voxel / 2
    closed &= (axes[1] < cut_behind_knuckle + 4)[None, :, None]     # leave the arch alone
    field = ndimage.gaussian_filter((inside | closed).astype(np.float32), smooth / voxel)
    field[[0, -1]] = 0
    field[:, [0, -1]] = 0
    field[:, :, [0, -1]] = 0
    pts, tri, _, _ = marching_cubes(field, 0.5)
    mesh = trimesh.Trimesh(pts * voxel + lo, tri[:, ::-1])
    if mesh.volume < 0:
        mesh.invert()
    mesh = max(mesh.split(), key=lambda m: m.volume)
    solid = mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, np.float32), np.asarray(mesh.faces, np.uint32)))
    solid = solid.trim_by_plane((0, 1, 0), 0).simplify(0.03)
    pocket = [post[0] + 2 * post_clear, 2 * (post[2] + 0.5), post[1] + 2 * post_clear]
    solid -= mf.Manifold.cube(pocket, True).translate((0, 0, post_in_hand))
    # move into the installed position in front of the back plate
    return solid.translate((0, h.back_y(), post_z - post_in_hand)), joints


def as_trimesh(solid):
    m = solid.to_mesh()
    return trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)


def back():
    """Back plate with the key and the post; prints on its side, no supports."""
    w, ht, ln = post
    stub = Pos(0, h.back_y() + ln / 2 - 0.5, post_z) * Box(w, ln + 1, ht)
    stub = chamfer(stub.faces().sort_by(Axis.Y)[-1].edges(), 1.0)
    side = (h.key_w - w) / 2
    # the post shares the bed side with the plate, so the hand sits off centre by the same amount
    return (h.prism(h.back_plate(h.hook_plate_z), h.key_w) + Pos(-side, 0, 0) * stub + h.key()), -side


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "models/output/middle_finger_hook")
    out.mkdir(parents=True, exist_ok=True)
    plate, side = back()
    solid, joints = solid_hand()
    solid = solid.translate((side, 0, 0))
    hand = as_trimesh(solid)
    export_stl(plate, str(out / "installed_back.stl"), tolerance=0.02, angular_tolerance=0.15)
    hand.export(out / "installed_hand.stl")
    export_stl(h.flat(plate), str(out / "back.stl"), tolerance=0.02, angular_tolerance=0.15)
    # print the hand on its side so the layers run along the finger
    hand.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), [0, 1, 0]))
    hand.apply_translation(-hand.bounds[0])
    hand.export(out / "hand.stl")
    print("hand", np.round(hand.extents, 1), f"{hand.volume / 1000:.1f} cm3",
          "watertight", hand.is_watertight, "bodies", len(hand.split()))
    print("joints from the plate:", {k: np.round(joints[i], 1).tolist()
                                     for k, i in zip(("knuckle", "middle", "end", "tip"), BONES["middle"])})
