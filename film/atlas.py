# Planche de caractères Share Tech Mono (police technique du site), rendue par Blender.
# Lancement : Blender -b --factory-startup --python film/atlas.py -- <sortie.png>
import bpy, sys, os, json

ICI = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(ICI, "..", "src", "app", "ShareTechMono-Regular.ttf")
CHARS = "".join(chr(c) for c in range(33, 127)) + "éèêëàâçôûùîïÉÈÊÀÇ€°·’œ"
COLS, ROWS, CELL = 16, 8, 128
EM = 0.66  # taille du caractère dans une case

def main(out):
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = COLS * CELL, ROWS * CELL
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.eevee.taa_render_samples = 32
    font = bpy.data.fonts.load(FONT)
    mat = bpy.data.materials.new("blanc")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 1, 1, 1); em.inputs["Strength"].default_value = 1
    outn = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], outn.inputs[0])
    # une unité = une case
    for i, ch in enumerate(CHARS):
        c, r = i % COLS, i // COLS
        cu = bpy.data.curves.new(f"c{i}", "FONT")
        cu.body = ch; cu.font = font; cu.size = EM
        cu.align_x = "CENTER"; cu.align_y = "BOTTOM_BASELINE"
        ob = bpy.data.objects.new(f"c{i}", cu)
        ob.data.materials.append(mat)
        ob.location = (c + 0.5, -(r + 1) + 0.29, 0)
        sc.collection.objects.link(ob)
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = COLS
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (COLS / 2, -ROWS / 2, 10)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    # avance d'un caractère (police à chasse fixe) mesurée sur « 0 »
    json.dump({"chars": CHARS, "cols": COLS, "rows": ROWS, "em": EM}, open(out.replace(".png", ".json"), "w"), ensure_ascii=False)

main(sys.argv[sys.argv.index("--") + 1])
