"""
render_frames.py - render the chiral lattice at 0 %, 25 % and 50 % strain with OVITO
(CPU Tachyon renderer), beads coloured by von Mises stress, broken bonds removed.

    python3 render_frames.py            # -> frame_*.png and frames_overview.png
    python3 render_frames.py 0.002      # colour range maximum (units of E)
"""
import sys
import numpy as np
from ovito.io import import_file
from ovito.modifiers import LoadTrajectoryModifier, ColorCodingModifier, ComputePropertyModifier
from ovito.vis import Viewport, TachyonRenderer

vmax = float(sys.argv[1]) if len(sys.argv) > 1 else 0.003
pl = import_file("chiral_lattice_ovito.data", atom_style="bond")
traj = LoadTrajectoryModifier()
traj.source.load("lattice.dump")
pl.modifiers.append(traj)
bonds = LoadTrajectoryModifier()           # bonds per frame: broken ones disappear
bonds.source.load("lattice_bonds.dump", columns=["", "Particle Identifiers.1", "Particle Identifiers.2", "Bond Type"])
pl.modifiers.append(bonds)
pl.modifiers.append(ColorCodingModifier(property="v_svm", start_value=0.0, end_value=vmax,
                                        gradient=ColorCodingModifier.Viridis()))
pl.modifiers.append(ComputePropertyModifier(operate_on="bonds", output_property="Color",
    expressions=["(@1.Color.R+@2.Color.R)/2", "(@1.Color.G+@2.Color.G)/2", "(@1.Color.B+@2.Color.B)/2"]))
pl.add_to_scene()
src = pl.source.data
src.cell.vis.enabled = False
src.particles.vis.radius = 0.5
src.particles.bonds.vis.width = 1.0
nf = traj.source.num_frames
frames = sorted({0, (nf - 1) // 2, nf - 1})
r = TachyonRenderer(ambient_occlusion=True, shadows=False)
imgs = []
for fr in frames:
    vp = Viewport(type=Viewport.Type.Perspective, camera_dir=(-1, -0.75, -0.55), fov=np.radians(30))
    vp.zoom_all(size=(600, 760))
    fn = f"frame_{fr:03d}.png"
    vp.render_image(size=(600, 760), filename=fn, frame=fr, renderer=r, background=(1, 1, 1))
    imgs.append(fn)
try:
    from PIL import Image
    ims = [Image.open(f) for f in imgs]
    out = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)), "white")
    x = 0
    for i in ims:
        out.paste(i, (x, 0)); x += i.width
    out.save("frames_overview.png")
    print("wrote", ", ".join(imgs), "and frames_overview.png")
except ImportError:
    print("wrote", ", ".join(imgs))
