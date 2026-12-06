# Coarse-Grained Simulation of Compression–Twist Coupling in a 3D Chiral Lattice

![LAMMPS](https://img.shields.io/badge/LAMMPS-BPM%20Simulation-blue?style=for-the-badge)
![Structure](https://img.shields.io/badge/Chiral-Mechanical%20Metamaterial-black?style=for-the-badge)
![Lattice](https://img.shields.io/badge/Cubic%20Chiral-4x4x4-orange?style=for-the-badge)
![Loading](https://img.shields.io/badge/Compression-50%25%20Strain-red?style=for-the-badge)
![Model](https://img.shields.io/badge/bpm%2Frotational-Beam%20Bonds-purple?style=for-the-badge)
![Platen](https://img.shields.io/badge/fix%20rigid-Free%20Rotating%20Platen-teal?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-Geometry%20Builder-yellow?style=for-the-badge)
![OVITO](https://img.shields.io/badge/OVITO-Visualization-green?style=for-the-badge)
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.24904972-blue?style=for-the-badge)](https://doi.org/10.5281/zenodo.24904972)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey?style=for-the-badge)](http://creativecommons.org/licenses/by-nc/4.0/)

A coarse-grained **simulation of a 3D chiral mechanical metamaterial under uniaxial compression to 50 % strain**, using LAMMPS. Squeezing the block makes its top turn: the chirality converts an axial push into a rotation.

**How the lattice is built**
- The block is made of 4 × 4 × 4 cubic cells with a 12 mm edge, giving a 48 mm cube.
- Every cell face carries a small square ring at its centre. The ring is rotated by α = 40° and joined to the four face corners by tilted arms.
- All outer faces have the same handedness seen from outside, so the small ring rotations add up and the whole block twists about the loading axis.
- Each 1 mm strut is a chain of breakable beam beads (BPM package, `bond_style bpm/rotational`) that resist stretching, shear, bending and twisting.
- Struts meet in shared node beads, so the joints are welded, like a 3D-printed part. Different struts that touch interact through frictional contact.

**What the simulation captures**
- the **compression–twist coupling**: the top platen rotates by −10.1° at 50 % strain;
- the **mirror symmetry** of the effect: the left-handed lattice twists by exactly +10.1°, the achiral control by only +0.3°;
- the **stress peak** near 14 % strain, followed by layer buckling and strut breakage;
- the **partial unwinding** of the twist during collapse and its build-up again during **densification**.

It also shows that the chiral lattice hardly bulges sideways (about 1 %), while the achiral control bulges by 17 % and throws off fragments.


<img width="640" height="480" alt="chiral" src="https://github.com/user-attachments/assets/741170f1-b265-45ed-9e34-89a4b692cf38" />

---

## Physics

The simulation captures the compression response of a chiral lattice at the strut scale:

- **Struts:** each strut is a chain of spherical beads (diameter d) joined by `bpm/rotational` beam bonds. The stretching, shear, twist and bending stiffness follow from the strut diameter, Young's modulus and Poisson's ratio, with the same formulas as the woven re-entrant model.
- **Geometry:** a Python script builds the lattice directly. There are no external CAD files.
- **Chirality:** the face rings are rotated by α and the arms join them to the face corners off-axis. Squeezing a face makes its ring rotate; α = 0 makes the arms point straight at the ring, which removes the chirality.
- **Joints:** struts share their node beads, so the joints are rigid (welded). The beads next to each node are grouped into one molecule, so the welded joint itself is not treated as contact.
- **Contact:** different struts touch through linear-spring (Hooke) contact with Coulomb friction (`pair_style granular`, μ = 0.3).
- **Breakage:** bonds break when the combined load ratio reaches 1, so struts can fail progressively.
- **Loading:** displacement-controlled. The bottom face struts are clamped. The top face struts form one rigid platen (`fix rigid single`) that moves down at a constant strain rate and is **free to rotate about z**, with no tilt and no sideways slip.
- **Platen walls:** frictional granular walls at the bottom (fixed) and the top (moving with the platen) stop broken pieces from passing through the platens.
- **Boundaries:** all boundaries are shrink-wrapped, so the block can freely shrink, bulge or twist.
- **Measurements:** twist from a reference bead on the platen (the one farthest from the axis); lateral strain from the in-plane radius of gyration of a mid-height band. That radius does not change under rotation, so the twist does not affect the lateral strain.

A rigid-body rotation of the platen was checked first: it leaves the beam bonds stress-free, so a free-rotating platen adds no false forces.

---

## Loading Rate Regime

Units are LAMMPS `lj`. Lengths are in mm; the strut Young's modulus E = 1 and density ρ = 1, so the unit of time τ is set by the strut wave speed √(E/ρ) = 1 mm/τ.

| Process                                          | Time scale (τ) | This Simulation                     |
| ------------------------------------------------ | -------------- | ----------------------------------- |
| Fastest bead vibration (contact), period         | ~2.4           | Resolved (dt ≈ 0.026, ~90 steps)    |
| Elastic wave along a strut over the block height | ~50            | Yes                                 |
| Loading to 50 % strain at `erate 1e-4` (default) | 5,000          | Yes                                 |
| Quasi-static laboratory test                     | minutes        | No                                  |

The lattice is far more compliant than its struts, so the loading is not fully quasi-static. Run at a 2× slower rate (`-var erate 5e-5`) and check that the curves agree before drawing quantitative conclusions. In the 2 × 2 × 4 test block, 5× slower loading gave the same twist.

---

## Chiral Lattice

![Chiral lattice, compression curves](compression_results.png)

The parent cell is a cube of edge L.

- **Faces:** every face of every cell carries a square ring at its centre, of radius 0.25 L, rotated by α in the face plane.
- **Arms:** four tilted arms join each ring to the four corners of its face. With α ≠ 0 the arms are off-axis, so an in-plane squeeze turns into a ring rotation.
- **Handedness:** the rotation sense is set per face so that all outer faces look the same from outside. Their rotations add up into a twist of the block about z.

| Parameter            | Script option         | Default  | Role                                                         |
| -------------------- | --------------------- | -------- | ------------------------------------------------------------ |
| Cells                | `--Nx --Ny --Nz`      | 4 4 4    | Block size (z = loading direction)                           |
| Cell edge            | `--L`                 | 12.0 mm  | Block 48 × 48 × 48 mm                                        |
| Strut diameter       | `--d`                 | 1.0 mm   | Relative density 6.8 %                                       |
| Ring radius          | `--ring`              | 0.25 L   | Size of the face ring                                        |
| Ring rotation        | `--alpha`             | 40°      | Chirality; 0 = achiral control                               |
| Handedness           | `--hand`              | +1       | +1 right (top turns clockwise from above), −1 left           |
| Bead spacing         | `--ds_ratio`          | 0.8      | Bead spacing / d                                             |
| Grip band            | `--grip`              | 0.6 mm   | Thickness of the clamped bottom and rigid top bands          |
| Failure stress / E   | `--sigma_f`           | 0.25     | Bond breakage threshold (~25 % strut strain)                 |
| Bond damping         | `--zeta`              | 0.3      | Fraction of critical damping                                 |
| Strut Poisson ratio  | `--nu`                | 0.30     | Shear and torsion stiffness of the beams                     |

The geometry builder prints the lattice size, the relative density, the number of beads, bonds, struts and nodes, and the maximum number of bonds per bead.

---

## Geometry

```
One cell face (looking along its normal), L = 12 mm

   corner o-------------------------o corner
          |  \                      |
          |    \ arm                |
          |      o-------o          |
          |      |  ring |--------  |      ring of radius 0.25 L, rotated by alpha = 40 deg
          |  ----|   +   |          |      arms join ring corners to face corners off-axis
          |      o-------o          |
          |                \        |      squeeze the face -> the ring rotates
          |                  \      |
   corner o-------------------------o corner

Block: 4 x 4 x 4 cells

z = 48   =========================   <- rigid top platen: moves down, free to rotate about z
         |   |   |   |   |   |   |
         |   cubic chiral cells  |       every outer face has the same handedness
         |   |   |   |   |   |   |
z =  0   =========================   <- bottom face struts, clamped
        x = 0                 x = 48

x, y: lateral directions (lateral strain measured as a radius in the x-y plane)
z:    loading direction (compression), twist axis
Boundary: shrink-wrapped (s s s), no periodic images, platen walls at z_min and z_max
```

- **Lattice**: 4 × 4 × 4 cells, 48 × 48 × 48 mm
- **Struts**: 1.0 mm solid beams, relative density 6.8 %
- **Bead spacing**: about 0.8 mm (0.8 d)
- **Beads**: 11,645

---

## Simulation Phases

| Phase       | Run Steps   | Simulated Strain | Description                                                        |
| ----------- | ----------- | ---------------- | ------------------------------------------------------------------ |
| Geometry    | -           | -                | Python builds the lattice and writes `chiral_lattice.data`         |
| Compression | ~189,000    | 0 → 50 %         | Top platen moves down at `erate 1e-4`, free to rotate; bottom fixed |
| **Total**   | **~189,000** | **50 %**        | -                                                                  |

There is no separate relaxation stage: the lattice is built stress-free and loaded straight away. The exact step count is printed at the start of the run (`timestep ..., steps ...`). The full run took 3 min 33 s on 14 cores and about 9 minutes on 2 cores.

---

## Key Event Timeline

There is one dump frame per 1 % strain. The values below are from the right-handed default run (`erate 1e-4`); use `stress_strain.txt` for your own run.

| Event                                                     | Strain  | Dump frame |
| --------------------------------------------------------- | ------- | ---------- |
| Platen starts moving and rotating                         | ~0.5 %  | 0 to 1     |
| Twist −1.6°                                               | 5 %     | 5          |
| Stress peak, 0.106 × 10⁻³ E; twist about −6°              | ~14 %   | 14         |
| Layers buckle, struts break, twist winds back to −2.5°    | 14–24 % | 14 to 24   |
| Densification starts, twist builds up again               | ~24 %   | 24         |
| End of run: twist −10.1°, lateral strain +1.3 %, 97.6 % bonds intact (12,181) | 50 % | 50 |

---

## Material Parameters

### Struts

| Parameter                      | Symbol | Value  | Unit (lj)   |
| ------------------------------ | ------ | ------ | ----------- |
| Young's modulus                | E      | 1.0    | stress      |
| Poisson's ratio (strut)        | ν_s    | 0.30   | -           |
| Density                        | ρ      | 1.0    | mass/volume |
| Strut diameter                 | d      | 1.0    | mm          |
| Bead spacing                   | ds     | ~0.80  | mm          |
| Failure stress / E             | σ_f    | 0.25   | -           |
| Damping (fraction of critical) | ζ      | 0.3    | -           |

Stresses scale with E: multiply the output stress by your strut modulus (for example in MPa) to get physical values. For a stiff printed resin with E = 2 GPa, the peak stress becomes about 0.2 MPa.

### Beam Bonds (`bond_style bpm/rotational normalize yes`)

| Coefficient           | Formula                | Value (ds = 0.8) |
| --------------------- | ---------------------- | ---------------- |
| Radial stiffness      | K_r = E A              | 0.785            |
| Shear stiffness       | K_s = 0.9 G A          | 0.272            |
| Twist stiffness       | K_t = G J / ds         | 0.0472           |
| Bend stiffness        | K_b = E I / ds         | 0.0614           |
| Critical radial force | F_r,c = σ_f A          | 0.196            |
| Critical shear force  | F_s,c = 0.6 σ_f A      | 0.118            |
| Critical twist torque | τ_t,c = 0.6 σ_f J / a  | 0.0295           |
| Critical bend torque  | τ_b,c = σ_f I / a      | 0.0245           |

The builder uses the mean bead spacing of the actual lattice, so the exact values differ slightly. They are written into `chiral_lattice.bonds`.

### Contact and Dynamics

| Parameter                | Symbol | Value                                                  |
| ------------------------ | ------ | ------------------------------------------------------ |
| Contact model            | -      | `granular` Hooke normal + `linear_history` tangential  |
| Normal contact stiffness | k_n    | 2.2 (= 2.2 E d)                                        |
| Tangential stiffness     | k_t    | 0.5 k_n                                                |
| Friction coefficient     | μ      | 0.3                                                    |
| Timestep                 | dt     | ≈ 0.026 (= 0.07 / ω_max)                               |
| Integrator               | -      | `fix nve/bpm/sphere` (positions and rotations)         |
| Top platen               | -      | `fix rigid single`, force off in x y z, torque on about z only |
| Strain rate              | erate  | 1 × 10⁻⁴                                               |
| Communication cutoff     | -      | 4.0 mm                                                 |

### Boundary Conditions

| Group          | Condition                                  | Description                                             |
| -------------- | ------------------------------------------ | ------------------------------------------------------- |
| `gripB`        | `fix move linear 0 0 0`                    | Bottom face struts (bead type 2), fixed                 |
| `gripT`        | `fix rigid single` + velocity −v along z   | Top face struts (bead type 3), rigid platen, rotates about z |
| `mobile`       | `fix nve/bpm/sphere`                       | All other beads, free                                   |
| Platen walls   | `fix wall/gran/region`                     | Frictional planes at the bottom and the moving top      |
| All directions | Shrink-wrapped (s)                         | No periodic images, sides free to move in or out        |

---

## Governing Equations

### Chiral Geometry

```
face centre c, in-plane unit vectors u, v, ring radius r = 0.25 L

ring corner k :  c + r [ cos(alpha*h + k pi/2 + pi/4) u + sin(alpha*h + k pi/2 + pi/4) v ],  k = 0..3
arm k         :  ring corner k  ->  face corner k
h             :  +1 / -1, chosen per face so all outer faces look the same from outside
alpha = 0     :  arms point straight at the ring (achiral, stretch-dominated)
```

### Bond Breaking (`bpm/rotational`)

```
B = max{ 0,  F_r / F_r,c  +  |F_s| / F_s,c  +  |tau_t| / tau_t,c  +  |tau_b| / tau_b,c }

the bond breaks when B >= 1
```

### Strain, Stress, Twist and Lateral Strain

```
L_g          = z_min(top grip) - z_max(bottom grip)      gauge length
A_0          = W x D                                     nominal area (block footprint)

eps_z(t)     = ( d_0 - d(t) ) / L_g                      compressive strain (> 0), d = distance between grip centres
F(t)         = 0.5 ( F_z,top - F_z,bottom )              compressive force (> 0)
sigma(t)     = F(t) / A_0                                compressive stress (> 0)

phi(t)       = atan2 of the reference platen bead about the block axis, unwrapped   twist (deg)
R_xy(t)      = sqrt( Rg_xx^2 + Rg_yy^2 ) of the mid-height band                     rotation-invariant radius
eps_lat(t)   = R_xy(t) / R_xy(0) - 1                     lateral strain
nu(t)        = -eps_lat / eps_z                          Poisson's ratio
```

---

## Group Definitions

```
gripB    <- bead type 2: beads with z < z_min + 0.6 mm   (bottom face, fixed)
gripT    <- bead type 3: beads with z > z_max - 0.6 mm   (top face, rigid platen)
grips    <- gripB + gripT
mobile   <- all - grips                                   (integrated with nve/bpm/sphere)
band     <- mobile beads in the middle 20 % of the height (lateral strain)
```

Each node and the beads next to it form one molecule; the rest of each strut is its own molecule. Contact is switched off within a molecule.

---

## Output Files

| File                         | Frequency          | Content                                                                       |
| ---------------------------- | ------------------ | ----------------------------------------------------------------------------- |
| `chiral_lattice.data`        | once               | Lattice (atom_style bpm/sphere) with bonds                                    |
| `chiral_lattice.bonds`       | once               | Bond coefficients, strut diameter, contact stiffness, timestep, bead volume   |
| `chiral_lattice_ovito.data`  | once               | Same lattice in atom_style bond, for OVITO                                    |
| `stress_strain.txt`          | every 0.1 % strain | step, strain, stress, force, lateral strain, ν, intact bonds, twist (deg)     |
| `lattice.dump`               | every 1 % strain   | id, mol, type, x, y, z, bond count, `v_svm`, `v_szz` (51 frames)              |
| `lattice_bonds.dump`         | every 1 % strain   | Current bond list, so broken bonds disappear in OVITO                         |
| `log.lammps`                 | every 1 % strain   | Full log with thermo output                                                   |
| `compression_results.png`    | after run          | Stress–strain, twist, lateral strain, intact bonds                            |
| `chiral_view.ovito`          | after run          | OVITO session: struts as blue tubes                                           |
| `chiral_vonmises.ovito`      | after run          | OVITO session: von Mises stress per bead                                      |
| `chiral_axial.ovito`         | after run          | OVITO session: axial stress σ_zz per bead (blue = compression)                |
| `frame_000/025/050.png`, `frames_overview.png` | after run (optional) | Rendered frames at 0, 25 and 50 % strain                |

### Per-Bead Quantities in `lattice.dump`

| Column  | Quantity                                         |
| ------- | ------------------------------------------------ |
| `id`    | Bead ID                                          |
| `mol`   | Molecule (node cluster or strut)                 |
| `type`  | 1 = free, 2 = bottom grip, 3 = top platen        |
| `x y z` | Position (mm)                                    |
| `c_nb`  | Number of intact bonds of the bead               |
| `v_svm` | von Mises stress (units of E)                    |
| `v_szz` | Axial stress σ_zz (units of E, < 0 = compression) |

---

## Repository Structure

```
chiral_cg/
|
|-- build_chiral_cg.py          # Builds the chiral lattice (chiral_lattice.data, .bonds, _ovito.data)
|-- in.chiral_compression       # Main LAMMPS script (grips, free-rotating platen, compression to 50 %, outputs)
|-- run_chiral.sh               # One-command pipeline for Ubuntu / WSL (build, mpirun, plots)
|-- plot_compression.py         # Stress-strain, twist, lateral strain, damage (one or several runs)
|-- make_chiral_session.py      # Ready-made OVITO sessions (view, von Mises, axial)
|-- render_frames.py            # Optional: renders 0 / 25 / 50 % frames with OVITO's Python module
|-- README.md                   # This file
|
|-- compression_results.png     # Example runs: right-handed, left-handed and achiral
|-- frames_R.png                # Right-handed lattice at 0, 25 and 50 % strain
|-- frames_A.png                # Achiral control at 0, 25 and 50 % strain
|
|-- sample_run_right_handed/    # Finished default run: data, bonds, dumps, stress_strain.txt, log.lammps
```

---

## How to Run

### Requirements

- LAMMPS with the **BPM**, **GRANULAR**, **MOLECULE** and **RIGID** packages, built with MPI: <https://www.lammps.org>
- Python 3 with numpy, scipy and matplotlib (ovito optional, for the session files and rendered frames)
- OpenMPI or MPICH for parallel runs
- OVITO for trajectory visualization: <https://www.ovito.org>

On Ubuntu or WSL, build LAMMPS once:

```
sudo apt update
sudo apt install -y build-essential cmake git openmpi-bin libopenmpi-dev python3-venv dos2unix
git clone -b stable --depth 1 https://github.com/lammps/lammps.git ~/lammps
cd ~/lammps && mkdir build && cd build
cmake ../cmake -D BUILD_MPI=on -D PKG_BPM=on -D PKG_GRANULAR=on -D PKG_MOLECULE=on -D PKG_RIGID=on -D PKG_EXTRA-FIX=on
make -j 14 && sudo cp lmp /usr/local/bin/lmp
```

### Step 1: Choose the lattice

```
python3 build_chiral_cg.py                      # 4x4x4 right-handed (default)
```

Useful variations:

```
python3 build_chiral_cg.py --hand -1            # left-handed (twist reverses sign)
python3 build_chiral_cg.py --alpha 0            # achiral control (no twist)
python3 build_chiral_cg.py --alpha 25           # weaker chirality
python3 build_chiral_cg.py --d 1.5              # thicker, stiffer struts
python3 build_chiral_cg.py --Nx 2 --Ny 2 --Nz 4 # slim column (more twist per cell)
python3 build_chiral_cg.py --nu 0.33            # e.g. aluminium-like strut Poisson ratio
```

### Step 2: Run the simulation

Full pipeline in one line (geometry, MD, plots):

```
nohup ./run_chiral.sh > run.out 2>&1 &
tail -F run.out
```

Or step by step:

```
python3 build_chiral_cg.py
mpirun -np 14 lmp -in in.chiral_compression -log log.lammps
python3 plot_compression.py
python3 make_chiral_session.py
```

Change simulation settings without editing the script:

```
mpirun -np 14 lmp -in in.chiral_compression -var erate 5e-5 -var strain 0.6 -var mu 0.5
mpirun -np 14 lmp -in in.chiral_compression -var free_rot 0     # clamp the platen rotation
BUILD="--hand -1" ./run_chiral.sh                                 # pass options to the builder
```

Run each control in its own folder, because the output files have the same names:

```
cd ..
cp -r chiral_cg chiral_cg_left    && (cd chiral_cg_left    && BUILD="--hand -1" ./run_chiral.sh)
cp -r chiral_cg chiral_cg_achiral && (cd chiral_cg_achiral && BUILD="--alpha 0" ./run_chiral.sh)
python3 chiral_cg/plot_compression.py right=chiral_cg/stress_strain.txt \
        left=chiral_cg_left/stress_strain.txt achiral=chiral_cg_achiral/stress_strain.txt
```

If the files are on a Windows drive under WSL, mount it first: `sudo mount -t drvfs D: /mnt/d`. If the files were edited or extracted on Windows, convert line endings: `dos2unix *.py *.sh in.chiral_compression`.

### Step 3: Visualize in OVITO

1. Run `python3 make_chiral_session.py` in the run folder
2. Open OVITO, then `File > Load Session State` and select `chiral_vonmises.ovito`
3. Press **Play**: the 51 frames show the lattice from 0 to 50 % strain
4. `chiral_view.ovito` shows all struts as blue tubes; `chiral_axial.ovito` colours them by σ_zz
5. Or load `chiral_lattice_ovito.data` manually, add **Load trajectory** with `lattice.dump`, and a second **Load trajectory** with `lattice_bonds.dump` (columns: Bond Index, Particle Identifiers.1, Particle Identifiers.2, Bond Type) so broken bonds disappear
6. Add **Color coding** on `v_svm`; set the particle radius to 0.5 and the bond width to 1.0, with bonds using particle colours
7. Use the top view (looking along z) to see the platen and the layers rotate

Each dump frame is 1 % strain (frame 14 = 14 %, frame 50 = 50 %).

---

## What to Look for in Results

### Compression–Twist Coupling

The top platen rotates from the first percent of strain. In the default run the twist is −1.6° at 5 % strain and −10.1° at 50 %. The panel "Twist" in `compression_results.png` should move away from zero, with the sign set by the handedness.

### Elastic Stage, 0–14 %

The twist grows roughly linearly, about −0.33° per % strain, while the stress rises to its peak of 0.106 × 10⁻³ E.

### Collapse, 14–24 %

Layers buckle and struts start to break. The twist partly winds back, from about −6° to −2.5°, because the collapsing layers rotate back.

### Densification, 24–50 %

The cells close up and the struts pack together. The twist builds up again and reaches −10.1° at 50 %. About 2.4 % of the bonds break by the end.

### Effect of the Chirality

In the three example runs (`compression_results.png`):

| Version                         | Twist at 5 % | Twist at 50 % | Peak stress (× 10⁻³ E) | Lateral strain at 50 % | Intact bonds |
| ------------------------------- | ------------ | ------------- | ---------------------- | ---------------------- | ------------ |
| **Right-handed, α = 40° (default)** | **−1.6°**    | **−10.1°**    | **0.106**              | **+1.3 %**             | **97.6 %**   |
| Left-handed, α = 40°            | +1.6°        | +10.1°        | 0.106                  | +1.0 %                 | 97.6 %       |
| Achiral, α = 0°                 | 0.0°         | +0.3°         | 0.307                  | +17.0 %                | 96.5 %       |

The left- and right-handed lattices give exactly mirrored twist and identical stress and damage, so the twist comes from the chirality. With α = 0 the arms point straight at the rings and stretch instead of bending. That gives a stiffer, stretch-dominated lattice with about 3× the peak stress, but it is more brittle and breaks earlier. Keep this in mind when comparing: the achiral version is not just "the same lattice without twist".

![Achiral control at 0, 25 and 50 % strain](frames_A.png)

### Size Effect

Wider blocks twist less per cell. In 10 % strain tests, a slim 1 × 1 × 3 column twisted about 4.3° per cell and a 2 × 2 × 4 block about 2° per cell. This size effect is known from 3D chiral metamaterials.

### Loose Debris

Beyond the collapse stage, the achiral block throws off broken strut pieces. The platen walls keep them from passing through the platens.

---

## Common Errors and Fixes

| Error or symptom                                    | Cause                                                     | Fix                                                                           |
| --------------------------------------------------- | --------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `package RIGID is not installed` (from `run_chiral.sh`) | LAMMPS built without RIGID                            | Rebuild with `-D PKG_RIGID=on`                                                |
| `ERROR: LAMMPS package BPM is not installed`        | LAMMPS built without BPM, GRANULAR or MOLECULE            | Rebuild with `-D PKG_BPM=on -D PKG_GRANULAR=on -D PKG_MOLECULE=on`            |
| `LAMMPS executable not found`                       | Executable has another name                               | `LMP=lmp_mpi ./run_chiral.sh`, or give the full path                          |
| `ERROR: Bond atoms missing`                         | A bond crossing a processor boundary beyond the ghost cutoff | Keep `comm_modify vel yes cutoff 4.0`; restart the run                     |
| `could not separate initial contacts`               | Struts too thick for the cell size                        | Increase `--L` or reduce `--d`                                                |
| Twist close to zero                                 | `--alpha 0`, or `-var free_rot 0`                         | Rebuild with `--alpha 40`; leave `free_rot` at 1                              |
| Outputs of two runs overwrite each other            | Controls run in the same folder                           | Copy the folder for each control (see Step 2)                                 |
| `Lost atoms` or exploding beads                     | Timestep too large after editing the geometry             | Use `-var dt0 0.01`, or rebuild so `dtauto` is recomputed                     |
| `tail: cannot open 'log.lammps'`                    | LAMMPS has not started yet                                | Use `tail -F run.out`                                                         |
| `$'\r': command not found`                          | Windows line endings                                      | `dos2unix *.py *.sh in.chiral_compression`                                    |
| OVITO warning about the PyPI package in Conda       | `ovito` installed with pip in a Conda Python              | Harmless; or `pip uninstall -y ovito PySide6` and install OVITO from conda    |
| Vulkan `VkInstanceCreateInfo` "ERROR" when rendering | Graphics driver check under WSL                          | Harmless; the images are still written                                        |
| OVITO session cannot find the data files            | Session saved Linux paths                                 | Load the files by hand (Step 3, item 5)                                       |
| `not enough slots` from mpirun                      | Fewer cores than `-np`                                    | `NP=$(nproc) ./run_chiral.sh`                                                 |
| Noisy stress, negative values early on              | Dynamic loading of a compliant lattice                    | Lower the rate (`-var erate 5e-5`) or add damping (`-var visc 1e-4`)          |

---

## Limitations

- **Dynamic loading:** not fully quasi-static; check with `-var erate 5e-5`.
- **Elastic-brittle struts:** the beam bonds stay linear elastic until they snap; there is no plasticity, so the post-peak response is buckling plus fracture. This suits soft printed materials (TPU, resins) best. For a metal such as aluminium, the stiffness and the small-strain twist are right, but real struts would yield well before the elastic peak, so the collapse stage would come out too strong and too brittle.
- **Normalised units:** E = 1; scale stresses by the real modulus of the strut material.

---

## Extending the Model

| Extension                          | What to change                                                                 |
| ---------------------------------- | ------------------------------------------------------------------------------ |
| Rate convergence                   | Repeat with `-var erate 5e-5`, `2e-5`                                          |
| Twist vs chirality                 | Sweep `--alpha` (0, 10, 20, 30, 40, 50°)                                       |
| Twist vs aspect ratio              | Change `--Nx --Ny --Nz` (slim columns twist more per cell)                     |
| Strut thickness and density        | Change `--d` or `--L`                                                          |
| Clamped vs free rotation           | `-var free_rot 0` gives the torque built up by a clamped platen                |
| Friction effects                   | `-var mu 0`, `0.5`, `1.0`                                                      |
| Tension instead of compression     | Change the sign of the platen velocity in `in.chiral_compression`              |
| Cyclic loading and energy absorption | Reverse the platen velocity after a chosen strain and integrate the hysteresis |
| Real material                      | Set `--nu` and scale stresses by E of the printed material                     |
| Comparison with the atomistic model | Same cell in `chiral_al` (Al99.eam.alloy, nanoscale)                          |

---

## Citation

If you use this code in your research, please cite:

```
@software{mishra_2026_chiral_cg,
  author    = {Mishra, Akshansh},
  title     = {Coarse-Grained Simulation of Compression-Twist Coupling
               in a 3D Chiral Lattice},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24904972},
  url       = {https://doi.org/10.5281/zenodo.24904972}
}
```

Plain text citation:

> Mishra, A. (2026). *Coarse-Grained Simulation of Compression–Twist Coupling in a 3D Chiral Lattice* [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.24904972>

The modelling approach follows the woven re-entrant lattice model:

> Mishra, A. (2026). *Coarse-Grained Simulation of Compression and Auxetic Response in a 3D Woven Re-entrant Lattice* [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.24517090>

Please also cite the BPM package:

> J. T. Clemmer, J. M. Monti, J. B. Lechman, "A soft departure from jamming: the compaction of deformable granular matter under high pressures", *Soft Matter* 20, 1702-1718 (2024). doi:10.1039/D3SM01373A

---

## Author

**Akshansh Mishra**
GitHub: <https://github.com/akshansh11>

---

## License

<a rel="license" href="http://creativecommons.org/licenses/by-nc/4.0/"><img alt="Creative Commons Licence" style="border-width:0" src="https://i.creativecommons.org/l/by-nc/4.0/88x31.png" /></a><br />
This work is licensed under a <a rel="license" href="http://creativecommons.org/licenses/by-nc/4.0/">Creative Commons Attribution-NonCommercial 4.0 International License</a>.

You are free to:

- **Share**: copy and redistribute the material in any medium or format
- **Adapt**: remix, transform, and build upon the material

Under the following terms:

- **Attribution**: You must give appropriate credit to Akshansh Mishra and provide a link to this repository
- **NonCommercial**: You may not use the material for commercial purposes

Copyright 2026 Akshansh Mishra. All rights reserved for commercial use.
