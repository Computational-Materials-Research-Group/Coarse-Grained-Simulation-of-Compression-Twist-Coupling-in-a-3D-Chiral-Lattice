"""
make_chiral_session.py - ready-made OVITO sessions for the chiral lattice compression run.

    python make_chiral_session.py            # writes the sessions

Sessions (open in OVITO with File > Load Session State, then press Play):
  chiral_view.ovito     struts as solid blue tubes, broken bonds removed
  chiral_vonmises.ovito struts coloured by von Mises stress (units of E)
  chiral_axial.ovito    struts coloured by axial stress sigma_zz (blue = compression, red = tension)

Needs in the same folder: chiral_lattice_ovito.data, chiral_lattice.bonds,
lattice.dump, lattice_bonds.dump.   pip install ovito
"""
import re
import numpy as np
import ovito
from ovito.io import import_file
from ovito.modifiers import LoadTrajectoryModifier, AssignColorModifier, ColorCodingModifier

BLUE = (0.25, 0.42, 0.85)
dfib = float(re.search(r"variable dfib equal ([0-9.eE+-]+)", open("chiral_lattice.bonds").read()).group(1))

def base():
    p = import_file("chiral_lattice_ovito.data", atom_style="bond")
    t = LoadTrajectoryModifier(); p.modifiers.append(t)
    t.source.load("lattice.dump")                                    # positions, c_nb, svm, szz
    b = LoadTrajectoryModifier(); p.modifiers.append(b)
    b.source.load("lattice_bonds.dump",                              # bonds still intact
                  columns=["Bond Index", "Particle Identifiers.1", "Particle Identifiers.2", "Bond Type"])
    d = p.source.data
    d.particles.vis.radius = dfib / 2
    d.particles.bonds.vis.width = dfib                                # beads + bonds = smooth tubes
    d.particles.bonds.vis.use_particle_colors = True
    d.cell.vis.enabled = False
    return p, t

def reset():
    for q in list(ovito.scene.pipelines):
        q.remove_from_scene()

# 1) uniform blue tubes
p, traj = base()
p.modifiers.append(AssignColorModifier(color=BLUE))
p.add_to_scene()
ovito.scene.save("chiral_view.ovito")
nfr = traj.source.num_frames
mid = nfr // 4                                                        # ~12 % strain, near peak load

# 2) von Mises stress
reset()
p, _ = base()
s = np.asarray(p.compute(mid).particles["v_svm"])
vmax = float(np.percentile(s, 95)) or 1e-6
p.modifiers.append(ColorCodingModifier(property="v_svm", start_value=0.0, end_value=vmax,
                                       gradient=ColorCodingModifier.Viridis()))
p.add_to_scene()
ovito.scene.save("chiral_vonmises.ovito")

# 3) axial stress
reset()
p, _ = base()
a = np.asarray(p.compute(mid).particles["v_szz"])
lim = float(np.percentile(np.abs(a), 95)) or 1e-6
p.modifiers.append(ColorCodingModifier(property="v_szz", start_value=-lim, end_value=lim,
                                       gradient=ColorCodingModifier.BlueWhiteRed()))
p.add_to_scene()
ovito.scene.save("chiral_axial.ovito")
print(f"wrote chiral_view.ovito, chiral_vonmises.ovito (0-{vmax:.3g}), "
      f"chiral_axial.ovito (+-{lim:.3g}); {nfr} frames")
