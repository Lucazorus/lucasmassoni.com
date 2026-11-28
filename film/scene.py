# Construit la scène « flux de bits » dans Blender et rend les images du film.
# Tout vient de film/choreo.py ; ici, on ne fait que remplir trois maillages par image
# (glyphes, traits, panneaux), placer la caméra et rendre.
#
# Lancement :
#   Blender -b --factory-startup --python film/scene.py -- --fmt d --frames 0:360:1 --out DOSSIER [--scale 1] [--samples 16]
#   --anchors FICHIER.json : n'écrit que les repères (pas de rendu)
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import choreo  # noqa: E402

FORMATS = {"d": (1440, 810), "m": (640, 1280)}
NG, NLN, NP = 16000, 4000, 400


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    o = {"fmt": "d", "frames": "0:360:1", "out": "/tmp/film", "scale": "1", "samples": "16", "anchors": ""}
    for i in range(0, len(a), 2):
        o[a[i].lstrip("-")] = a[i + 1]
    s = [int(x) for x in o["frames"].split(":")]
    o["list"] = list(range(*s))
    return o


# ---------------------------------------------------------------------------
# Matériaux
# ---------------------------------------------------------------------------
def nodes_clear(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt


def fog_nodes(nt):
    """facteur de brume selon la distance à la caméra, et fondu des glyphes trop proches"""
    cam = nt.nodes.new("ShaderNodeCameraData")
    far = nt.nodes.new("ShaderNodeMapRange")
    far.interpolation_type = "SMOOTHSTEP"
    far.inputs["From Min"].default_value, far.inputs["From Max"].default_value = 26.0, 80.0
    far.inputs["To Min"].default_value, far.inputs["To Max"].default_value = 1.0, 0.25
    near = nt.nodes.new("ShaderNodeMapRange")
    near.interpolation_type = "SMOOTHSTEP"
    near.inputs["From Min"].default_value, near.inputs["From Max"].default_value = 0.8, 2.0
    nt.links.new(cam.outputs["View Distance"], far.inputs["Value"])
    nt.links.new(cam.outputs["View Distance"], near.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(far.outputs[0], mul.inputs[0]); nt.links.new(near.outputs[0], mul.inputs[1])
    return mul.outputs[0]


def additive(name, atlas=None):
    mat = bpy.data.materials.new(name)
    nt = nodes_clear(mat)
    attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "col"
    fog = fog_nodes(nt)
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "MULTIPLY"
    nt.links.new(attr.outputs["Alpha"], s1.inputs[0]); nt.links.new(fog, s1.inputs[1])
    strength = s1.outputs[0]
    if atlas is not None:
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = atlas; tex.interpolation = "Linear"
        uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
        nt.links.new(uv.outputs[0], tex.inputs[0])
        s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = "MULTIPLY"
        nt.links.new(strength, s2.inputs[0]); nt.links.new(tex.outputs["Alpha"], s2.inputs[1])
        strength = s2.outputs[0]
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(attr.outputs["Color"], em.inputs["Color"]); nt.links.new(strength, em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(add.outputs[0], out.inputs[0])
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    return mat


def panel_mat():
    mat = bpy.data.materials.new("panneaux")
    nt = nodes_clear(mat)
    attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "col"
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    nt.links.new(attr.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(attr.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mix.outputs[0], out.inputs[0])
    mat.surface_render_method = "DITHERED"
    mat.use_backface_culling = False
    return mat


def floor_mat():
    mat = bpy.data.materials.new("sol")
    nt = nodes_clear(mat)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])

    def gridline(sock):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "ADD"; a.inputs[1].default_value = 0.5
        nt.links.new(sock, a.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(a.outputs[0], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sb.outputs[0], ab.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.011
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
        nt.links.new(ab.outputs[0], mr.inputs["Value"])
        return mr.outputs[0]

    gx, gy = gridline(sep.outputs["X"]), gridline(sep.outputs["Y"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(gx, mx.inputs[0]); nt.links.new(gy, mx.inputs[1])
    fog = fog_nodes(nt)
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(mx.outputs[0], m2.inputs[0]); nt.links.new(fog, m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = 0.09
    nt.links.new(m2.outputs[0], m3.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*choreo.BG, 1)
    mix.inputs["B"].default_value = (*choreo.SAGE, 1)
    nt.links.new(m3.outputs[0], mix.inputs["Factor"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    return mat


# ---------------------------------------------------------------------------
# Maillages à capacité fixe : des quadrilatères qu'on remplit à chaque image
# ---------------------------------------------------------------------------
def quad_mesh(name, n, mat):
    me = bpy.data.meshes.new(name)
    verts = np.zeros((n * 4, 3), np.float32)
    faces = np.arange(n * 4, dtype=np.int32).reshape(n, 4)
    me.vertices.add(n * 4)
    me.loops.add(n * 4)
    me.polygons.add(n)
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype=np.int32))
    me.update()
    me.uv_layers.new(name="UVMap")
    me.color_attributes.new("col", "FLOAT_COLOR", "CORNER")
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def fill_glyphs(me, g, cols, rows):
    P, R, U, S, C, K, A = g
    n = len(P)
    cap = len(me.polygons)
    if n > cap:
        print("TROP DE GLYPHES", n, cap)
        P, R, U, S, C, K, A = [x[:cap] for x in g]
        n = cap
    h = (S / 2)[:, None]
    co = np.zeros((cap, 4, 3), np.float32)
    co[:n, 0] = P - R * h - U * h
    co[:n, 1] = P + R * h - U * h
    co[:n, 2] = P + R * h + U * h
    co[:n, 3] = P - R * h + U * h
    uv = np.zeros((cap, 4, 2), np.float32)
    cc, rr = C % cols, C // cols
    u0, u1 = cc / cols, (cc + 1) / cols
    v1, v0 = 1 - rr / rows, 1 - (rr + 1) / rows
    uv[:n, 0] = np.stack([u0, v0], 1); uv[:n, 1] = np.stack([u1, v0], 1)
    uv[:n, 2] = np.stack([u1, v1], 1); uv[:n, 3] = np.stack([u0, v1], 1)
    col = np.zeros((cap, 4, 4), np.float32)
    col[:n, :, :3] = K[:, None, :]
    col[:n, :, 3] = A[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.uv_layers["UVMap"].uv.foreach_set("vector", uv.ravel())
    me.color_attributes["col"].data.foreach_set("color", col.ravel())
    me.update()


def fill_lines(me, l):
    cap = len(me.polygons)
    co = np.zeros((cap, 4, 3), np.float32)
    col = np.zeros((cap, 4, 4), np.float32)
    if l is not None:
        p0, p1, nrm, w, K, A = l
        n = min(len(p0), cap)
        p0, p1, nrm, w, K, A = p0[:n], p1[:n], nrm[:n], w[:n], K[:n], A[:n]
        d = p1 - p0
        side = np.cross(d, nrm)
        side = side / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9) * (w / 2)[:, None]
        # on prolonge un peu chaque segment pour que les angles se rejoignent
        dn = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * (w / 2)[:, None]
        a, b = p0 - dn, p1 + dn
        co[:n, 0], co[:n, 1], co[:n, 2], co[:n, 3] = a - side, b - side, b + side, a + side
        col[:n, :, :3] = K[:, None, :]
        col[:n, :, 3] = A[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.color_attributes["col"].data.foreach_set("color", col.ravel())
    me.update()


def fill_panels(me, panels):
    cap = len(me.polygons)
    co = np.zeros((cap, 4, 3), np.float32)
    col = np.zeros((cap, 4, 4), np.float32)
    for i, (c, r, u, w, h, K, a) in enumerate(panels[:cap]):
        hw, hh = r * w / 2, u * h / 2
        co[i] = [c - hw - hh, c + hw - hh, c + hw + hh, c - hw + hh]
        col[i, :, :3] = K
        col[i, :, 3] = a
    me.vertices.foreach_set("co", co.ravel())
    me.color_attributes["col"].data.foreach_set("color", col.ravel())
    me.update()


# ---------------------------------------------------------------------------
def setup(o):
    sc = bpy.context.scene
    for ob in list(sc.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc.render.engine = "BLENDER_EEVEE"
    w, h = FORMATS[o["fmt"]]
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = int(float(o["scale"]) * 100)
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.dither_intensity = 1.0
    ee = sc.eevee
    ee.taa_render_samples = int(o["samples"])
    ee.use_shadows = False
    ee.use_raytracing = False
    world = bpy.data.worlds.new("fond")
    world.use_nodes = True
    bgn = world.node_tree.nodes.get("Background")
    bgn.inputs["Color"].default_value = (*choreo.BG, 1)
    bgn.inputs["Strength"].default_value = 1.0
    sc.world = world

    atlas = bpy.data.images.load(os.path.join(ICI, "atlas.png"))
    atlas.alpha_mode = "STRAIGHT"
    glyphs = quad_mesh("glyphes", NG, additive("glyphes", atlas))
    lines = quad_mesh("traits", NLN, additive("traits"))
    panels = quad_mesh("panneaux", NP, panel_mat())
    bpy.ops.mesh.primitive_plane_add(size=160, location=(6, 10, 0))
    fl = bpy.context.active_object
    fl.data.materials.append(floor_mat())

    cam = bpy.data.cameras.new("cam")
    cam.sensor_width = 36
    cam.sensor_fit = "AUTO"
    cam.clip_start, cam.clip_end = 0.1, 400
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co

    bloom(sc)
    return sc, glyphs, lines, panels, co


def bloom(sc):
    """halo léger autour des éléments les plus lumineux"""
    try:
        nt = bpy.data.node_groups.new("halo", "CompositorNodeTree")
        rl = nt.nodes.new("CompositorNodeRLayers")
        gl = nt.nodes.new("CompositorNodeGlare")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Quality"].default_value = "High"
        gl.inputs["Threshold"].default_value = 0.75
        gl.inputs["Strength"].default_value = 0.55
        gl.inputs["Size"].default_value = 0.55
        out = nt.nodes.new("NodeGroupOutput")
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], out.inputs[0])
        sc.compositing_node_group = nt
        sc.render.use_compositing = True
        print("HALO OK")
    except Exception as e:  # le film reste correct sans halo
        print("HALO INDISPONIBLE", e)


def place_camera(co, sc, fmt, f):
    C, T, lens, sx, sy = choreo.camera(fmt, f)
    co.location = Vector(C)
    d = Vector(T) - Vector(C)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    co.data.lens = lens
    co.data.shift_x, co.data.shift_y = sx, sy


def update(f, sc, glyphs, lines, panels, co, fmt):
    F = choreo.frame(f)
    g, l, p = F.arrays()
    fill_glyphs(glyphs.data, g, choreo._ATLAS["cols"], choreo._ATLAS["rows"])
    fill_lines(lines.data, l)
    fill_panels(panels.data, p)
    place_camera(co, sc, fmt, f)
    return F


def project(sc, co, anchors):
    out = {}
    for k, p in anchors.items():
        v = world_to_camera_view(sc, co, Vector(p))
        if v.z <= 0.05 or not (-0.5 < v.x < 1.5 and -0.5 < v.y < 1.5):
            out[k] = None
        else:
            out[k] = [round(v.x, 4), round(1 - v.y, 4)]
    return out


def main():
    o = args()
    sc, glyphs, lines, panels, co = setup(o)
    if o["anchors"]:
        import json
        names = ["desordre", "doublon", "compteur", "titre", "impulsion", "total", "kpi", "carte", "zone1", "zone2", "zone3", "zone4"]
        rep = {k: [None] * choreo.N_IMAGES for k in names}
        for f in range(choreo.N_IMAGES):
            F = choreo.frame(f)
            place_camera(co, sc, o["fmt"], f)
            bpy.context.view_layer.update()
            pr = project(sc, co, F.anchors)
            for k, v in pr.items():
                if k in rep:
                    rep[k][f] = v
        w, h = FORMATS[o["fmt"]]
        json.dump({"w": w, "h": h, "n": choreo.N_IMAGES, "reperes": rep}, open(o["anchors"], "w"), separators=(",", ":"))
        print("REPERES ECRITS", o["anchors"])
        return
    os.makedirs(o["out"], exist_ok=True)
    import time
    for f in o["list"]:
        t = time.time()
        update(f, sc, glyphs, lines, panels, co, o["fmt"])
        sc.frame_set(f)
        sc.render.filepath = os.path.join(o["out"], f"{f:03d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"IMAGE {f} {time.time() - t:.2f}s", flush=True)


main()
