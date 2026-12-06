#!/usr/bin/env python3
"""
build_chiral_cg.py - coarse-grained 3D chiral (compression -> twist) lattice as a
beam network for LAMMPS (BPM package, bond_style bpm/rotational), same method as
the woven re-entrant lattice model.

Geometry
  Nx x Ny x Nz cubic cells (edge L). Every cell face carries a small square ring at
  the face centre, rotated by alpha, joined to the four face corners by tilted arms.
  Squeezing a face rotates its ring; with all outer faces of one handedness the whole
  block twists about the loading axis (z).

Beam model
  Every strut is a solid beam = chain of spherical beads (diameter d, spacing 0.8 d)
  joined by bpm/rotational bonds (stretch, shear, twist, bend; breakable). Struts meet
  in shared node beads, so the joints are rigid (welded, like a printed part).
  Contact between struts: granular Hooke + Coulomb friction. Beads near a node are
  grouped into one molecule so the welded joint itself is not treated as contact.

Units: lj, lengths in mm, E = 1, rho = 1 (stresses come out in units of E).

Outputs: chiral_lattice.data (bpm/sphere), chiral_lattice.bonds (bond coeffs and
variables), chiral_lattice_ovito.data (atom_style bond, topology for OVITO).

    python3 build_chiral_cg.py                      # 4x4x4 right-handed
    python3 build_chiral_cg.py --hand -1            # left-handed
    python3 build_chiral_cg.py --alpha 0            # achiral control
"""
import argparse
import numpy as np
from scipy.spatial import cKDTree

p = argparse.ArgumentParser()
p.add_argument("--Nx", type=int, default=4)
p.add_argument("--Ny", type=int, default=4)
p.add_argument("--Nz", type=int, default=4)
p.add_argument("--L", type=float, default=12.0, help="cell edge [mm]")
p.add_argument("--d", type=float, default=1.0, help="strut diameter [mm]")
p.add_argument("--ring", type=float, default=0.25, help="ring radius / L")
p.add_argument("--alpha", type=float, default=40.0, help="ring rotation [deg]; 0 = achiral")
p.add_argument("--hand", type=int, default=1, choices=[1, -1], help="+1 right, -1 left")
p.add_argument("--ds_ratio", type=float, default=0.8, help="bead spacing / d")
p.add_argument("--grip", type=float, default=0.6, help="grip band thickness at bottom/top [mm]")
p.add_argument("--sigma_f", type=float, default=0.25, help="failure stress / E (0.25 ~ 25 %% strain)")
p.add_argument("--zeta", type=float, default=0.3, help="fraction of critical bond damping")
p.add_argument("--nu", type=float, default=0.30, help="Poisson ratio of the strut material")
args = p.parse_args()

Nx, Ny, Nz, L, d = args.Nx, args.Ny, args.Nz, args.L, args.d
E, nu, rho = 1.0, args.nu, 1.0
alpha = np.radians(args.alpha)
ex, ey, ez = np.eye(3)

# ---- faces: (centre, u, v, side) with u x v = +axis; side = +1/-1 on outer faces -----
faces = []
for k in range(Nz + 1):
    for i in range(Nx):
        for j in range(Ny):
            faces.append((np.array([(i + .5) * L, (j + .5) * L, k * L]), ex, ey, (k == Nz) - (k == 0)))
for i in range(Nx + 1):
    for j in range(Ny):
        for k in range(Nz):
            faces.append((np.array([i * L, (j + .5) * L, (k + .5) * L]), ey, ez, (i == Nx) - (i == 0)))
for j in range(Ny + 1):
    for k in range(Nz):
        for i in range(Nx):
            faces.append((np.array([(i + .5) * L, j * L, (k + .5) * L]), ez, ex, (j == Ny) - (j == 0)))

node_pos, node_key = [], {}
def node(x):
    key = tuple(np.round(x, 6))
    if key not in node_key:
        node_key[key] = len(node_pos)
        node_pos.append(np.array(x, float))
    return node_key[key]

struts = []
for c, u, v, side in faces:
    s = args.hand * (side if side != 0 else 1)   # same handedness seen from outside
    ring = []
    for jj in range(4):
        phi = np.pi / 4 + jj * np.pi / 2
        q = c + (L / np.sqrt(2)) * (np.cos(phi) * u + np.sin(phi) * v)
        pr = c + args.ring * L * (np.cos(phi + s * alpha) * u + np.sin(phi + s * alpha) * v)
        ir, ic = node(pr), node(q)
        ring.append(ir)
        struts.append((ir, ic))
    for jj in range(4):
        struts.append((ring[jj], ring[(jj + 1) % 4]))
node_pos = np.array(node_pos)
nnode = len(node_pos)

# ---- beads: shared node beads + interior beads along every strut -------------------
ds_target = args.ds_ratio * d
pos = list(node_pos)
bonds, bead_strut, bead_rank = [], [-1] * nnode, [0] * nnode   # rank = beads from nearest node
for si, (i, j) in enumerate(struts):
    ln = np.linalg.norm(node_pos[j] - node_pos[i])
    n = max(1, int(round(ln / ds_target)))
    prev = i
    for m in range(1, n):
        pos.append(node_pos[i] + (node_pos[j] - node_pos[i]) * m / n)
        bead_strut.append(si)
        bead_rank.append(min(m, n - m))
        cur = len(pos) - 1
        bonds.append((prev, cur))
        prev = cur
    bonds.append((prev, j))
pos = np.array(pos)
bonds = np.array(bonds)
bead_strut = np.array(bead_strut)
bead_rank = np.array(bead_rank)
nb = len(pos)
bl = np.linalg.norm(pos[bonds[:, 0]] - pos[bonds[:, 1]], axis=1)

# ---- molecules: node clusters (node + first k beads of each strut) and strut bodies ---
# nearest node of each interior bead along its strut
near_node = np.arange(nb)
for si, (i, j) in enumerate(struts):
    idx = np.where(bead_strut == si)[0]
    if len(idx):
        half = len(idx) / 2.0
        near_node[idx] = np.where(np.arange(len(idx)) < half, i, j)
bond_set = set(map(tuple, np.sort(bonds, axis=1)))
tree = cKDTree(pos)
close = np.array(sorted(tree.query_pairs(d * 0.999)))

def molecules(k):
    mol = np.empty(nb, int)
    mol[:nnode] = np.arange(nnode) + 1                     # node clusters: ids 1..nnode
    inter = np.arange(nnode, nb)
    in_cluster = bead_rank[inter] <= k
    mol[inter] = np.where(in_cluster, near_node[inter] + 1, nnode + 1 + bead_strut[inter])
    return mol

for k in range(1, 12):
    mol = molecules(k)
    bad = [(a, b) for a, b in close if mol[a] != mol[b] and (a, b) not in bond_set]
    if not bad:
        break
else:
    raise SystemExit("could not separate initial contacts; increase --L or reduce --d")
_, mol = np.unique(mol, return_inverse=True)
mol += 1
k_node = k

# ---- grips ------------------------------------------------------------------------
z = pos[:, 2]
types = np.ones(nb, int)
types[z < z.min() + args.grip] = 2
types[z > z.max() - args.grip] = 3

# ---- beam coefficients (same formulas as the woven lattice builder) -----------------
ds = bl.mean()
a_r = d / 2
A, I, J = np.pi * a_r**2, np.pi * a_r**4 / 4, np.pi * a_r**4 / 2
G = E / (2 * (1 + nu))
m = rho * A * ds
Irot = 0.4 * m * a_r**2
sf, zeta = args.sigma_f, args.zeta
kr, ks, kt, kb = E * A, 0.9 * G * A, G * J / ds, E * I / ds
Fcr, Fcs, Tct, Tcb = sf * A, 0.6 * sf * A, 0.6 * sf * J / a_r, sf * I / a_r
gn = zeta * 2 * np.sqrt(kr / ds * m / 2)
gs = zeta * 2 * np.sqrt(ks / ds * m / 2)
gr = zeta * 2 * np.sqrt(kb * Irot / 2)
gt = zeta * 2 * np.sqrt(kt * Irot / 2)
kn0 = 2.2 * E * d
w = max(np.sqrt(kn0 / (m / 2)), np.sqrt(kr / ds / (m / 2)), np.sqrt(kb / (Irot / 2)), np.sqrt(kt / (Irot / 2)))
with open("chiral_lattice.bonds", "w") as f:
    f.write("# bond_coeff type Kr Ks Kt Kb Fcr Fcs Tct Tcb gnorm gslide groll gtwist\n")
    f.write(f"bond_coeff 1 {kr:.6g} {ks:.6g} {kt:.6g} {kb:.6g} {Fcr:.6g} {Fcs:.6g} "
            f"{Tct:.6g} {Tcb:.6g} {gn:.6g} {gs:.6g} {gr:.6g} {gt:.6g}\n")
    f.write(f"variable dfib equal {d:.6g}\n")
    f.write(f"variable kn0 equal {kn0:.6g}\n")
    f.write(f"variable dtauto equal {0.07 / w:.4g}\n")
    f.write(f"variable vbead equal {A * ds:.6g}\n")       # strut volume per bead (stress units)

# ---- data files ---------------------------------------------------------------------
maxb = np.bincount(bonds.ravel(), minlength=nb).max()
dens = m / (np.pi / 6 * d**3)
pad = np.array([0.5 * L, 0.5 * L, 0.3 * L])
lo, hi = pos.min(0) - pad, pos.max(0) + pad
def write(fname, style):
    with open(fname, "w") as f:
        f.write(f"chiral lattice {Nx}x{Ny}x{Nz} L={L} d={d} alpha={args.alpha} hand={args.hand}\n\n")
        f.write(f"{nb} atoms\n{len(bonds)} bonds\n3 atom types\n1 bond types\n")
        if style == "bpm":
            f.write(f"{maxb + 4} extra bond per atom\n300 extra special per atom\n")
        f.write("\n")
        for kk, ax in enumerate("xyz"):
            f.write(f"{lo[kk]:.6f} {hi[kk]:.6f} {ax}lo {ax}hi\n")
        if style == "bond":
            f.write(f"\nMasses\n\n1 {m:.6g}\n2 {m:.6g}\n3 {m:.6g}\n")
        f.write(f"\nAtoms # {'bpm/sphere' if style == 'bpm' else 'bond'}\n\n")
        for i, pp in enumerate(pos):
            if style == "bpm":
                f.write(f"{i+1} {mol[i]} {types[i]} {d:.6g} {dens:.6g} {pp[0]:.6f} {pp[1]:.6f} {pp[2]:.6f}\n")
            else:
                f.write(f"{i+1} {mol[i]} {types[i]} {pp[0]:.6f} {pp[1]:.6f} {pp[2]:.6f}\n")
        f.write("\nBonds\n\n")
        f.writelines(f"{kk+1} 1 {i+1} {j+1}\n" for kk, (i, j) in enumerate(bonds))
write("chiral_lattice.data", "bpm")
write("chiral_lattice_ovito.data", "bond")

print(f"cells {Nx}x{Ny}x{Nz}, L = {L} mm, strut diameter {d} mm, alpha = {args.alpha} deg, hand = {args.hand}")
print(f"lattice {np.ptp(pos[:,0]):.1f} x {np.ptp(pos[:,1]):.1f} x {np.ptp(pos[:,2]):.1f} mm, "
      f"relative density {nb * A * ds / (np.ptp(pos[:,0]) * np.ptp(pos[:,1]) * np.ptp(pos[:,2])):.3f}")
print(f"beads {nb}, bonds {len(bonds)}, struts {len(struts)}, nodes {nnode}, max bonds/bead {maxb}")
print(f"bead spacing {bl.min():.3f}-{bl.max():.3f}, node clusters k = {k_node} beads, molecules {mol.max()}")
print(f"grip beads: bottom {np.sum(types == 2)}, top {np.sum(types == 3)}; stable dt {0.07 / w:.4g}")
print("wrote chiral_lattice.data, chiral_lattice.bonds, chiral_lattice_ovito.data")
