# Blender modelling stage. Export evaluated bevels and split corner normals.
import numpy as np
from pathlib import Path

exec(Path("set.py").read_text().split("for x in range(-5")[0])
out = Path(sys.argv[-1])
materials = [ebony, ivory, gold, stone] + [
    material(k, c, 0, 0.6)
    for k, c in [
        ("dark", (0.06, 0.02, 0.01)),
        ("light", (0.4, 0.2, 0.1)),
        ("ruby", (0.5, 0.01, 0.02)),
        ("felt", (0.01, 0.04, 0.04)),
        ("lamp", (1, 0.6, 0.1)),
    ]
]
dark, light, ruby, felt, lamp = materials[4:]
data = {}


def export(key):
    b.context.view_layer.update()
    deps = b.context.evaluated_depsgraph_get()
    groups = []
    for o in list(sc.objects):
        if o.type != "MESH":
            continue
        obj = o.evaluated_get(deps)
        mesh = obj.data
        mesh.calc_loop_triangles()
        tri = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
        mesh.loop_triangles.foreach_get("loops", tri)
        ids = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", ids)
        xyz = np.empty(len(mesh.vertices) * 3, dtype="f")
        mesh.vertices.foreach_get("co", xyz)
        n = np.empty(len(mesh.loops) * 3, dtype="f")
        mesh.corner_normals.foreach_get("vector", n)
        m = np.array(obj.matrix_world)
        groups.append(
            np.c_[
                xyz.reshape(-1, 3)[ids[tri]] @ m[:3, :3].T + m[:3, 3],
                n.reshape(-1, 3)[tri] @ np.linalg.inv(m[:3, :3]),
                np.full(len(tri), materials.index(o.data.materials[0])),
            ]
        )
        # Preserve parent transforms until all children have been emitted.
    data[key] = np.concatenate(groups).astype("f")
    b.ops.object.select_all(action="SELECT")
    b.ops.object.delete(use_global=False)


for kind in ["P", "K", "k", "Q", "R"]:
    p = chessman(kind.lower() if kind in "PRK" else kind, 0, 0)
    for o in p.children:
        if kind.isupper() and o.data.materials[0] == ebony:
            o.data.materials[0] = ivory
    turn([(0, -0.004), (0.308, -0.004), (0.31, 0.021), (0, 0.021)], felt, p)
    export(kind)
# A hollow coronet, scalloped into eight points. Jewels sit in gold bezels.
turn(
    [
        (0.28, 0.01),
        (0.32, 0.0),
        (0.347, 0.012),
        (0.35, 0.043),
        (0.33, 0.05),
        (0.35, 0.185),
        (0.37, 0.192),
        (0.37, 0.217),
        (0.31, 0.219),
        (0.28, 0.01),
    ],
    gold,
    None,
)
turn([(0.34, 0.066), (0.346, 0.072), (0.351, 0.142), (0.343, 0.15)], ruby, None)
verts = []
faces = []
n = 192
for i in range(n):
    a = i * 2 * pi / n
    v = (0.5 + 0.5 * cos(8 * a)) ** 2
    h = 0.292 + 0.24 * v
    r = 0.383 + 0.08 * v
    for rad, z in [(0.353, 0.20), (r, h), (r - 0.033, h), (0.309, 0.20)]:
        verts.append((rad * cos(a), rad * sin(a), z))
    for j in range(3):
        faces.append(
            (4 * i + j, 4 * ((i + 1) % n) + j, 4 * ((i + 1) % n) + j + 1, 4 * i + j + 1)
        )
me = b.data.meshes.new("Crown")
me.from_pydata(verts, [], faces)
o = b.data.objects.new("Crown", me)
sc.collection.objects.link(o)
finish(o, gold, None, 0.006)
for i in range(8):
    a = i * pi / 4
    ball(0.462 * cos(a), 0.462 * sin(a), 0.535, 0.039, gold, None)
    ball(0.35 * cos(a), 0.35 * sin(a), 0.111, 0.05, gold, None)
    ball(0.372 * cos(a), 0.372 * sin(a), 0.111, 0.036, ruby, None)
export("crown")
for x in range(8):
    for y in range(8):
        box(
            x,
            -y,
            -0.061,
            0.998,
            0.998,
            0.122,
            light if (x + y) % 2 == 0 else dark,
            None,
            0.008,
        )
box(3.5, -3.5, -0.19, 8.5, 8.5, 0.21, dark, None, 0.046)
box(3.5, -3.5, -0.219, 8.53, 8.53, 0.034, gold)
box(3.5, -3.5, -0.41, 30, 30, 0.19, dark, None, 0.05)
export("table")
# Double-dial brass clock
box(0, 0, 0.59, 2.42, 0.62, 1.17, dark, None, 0.085)
for x in [-0.57, 0.57]:
    for rad, dep, y, mat in [(0.493, 0.09, -0.32, gold), (0.45, 0.09, -0.369, ebony)]:
        b.ops.mesh.primitive_cylinder_add(
            vertices=64,
            radius=rad,
            depth=dep,
            location=(x, y, 0.59),
            rotation=(pi / 2, 0, 0),
        )
        finish(b.context.object, mat, None, 0.01)
    for i in range(12):
        a = i * pi / 6
        box(
            x + 0.391 * sin(a),
            -0.422,
            0.59 + 0.391 * cos(a),
            0.017,
            0.015,
            0.058,
            ivory,
        ).rotation_euler.y = a
    for a, h in [(-1, 0.23), (0.28, 0.32)]:
        box(
            x + 0.5 * h * sin(a), -0.434, 0.59 + 0.5 * h * cos(a), 0.023, 0.012, h, gold
        ).rotation_euler.y = a
    box(x, 0, 1.236, 0.31, 0.3, 0.115, gold, None, 0.035)
export("clock")
np.savez_compressed(out, **data)
