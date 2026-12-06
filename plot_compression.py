"""
plot_compression.py - stress-strain, twist, lateral strain and damage of the chiral
lattice from stress_strain.txt (written by in.chiral_compression).

    python3 plot_compression.py                                   # -> compression_results.png
    python3 plot_compression.py right=runR/stress_strain.txt achiral=runA/stress_strain.txt
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

args = sys.argv[1:] or ["stress_strain.txt"]
runs = [(a.split("=", 1) if "=" in a else (None, a)) for a in args]
cols = ["#257de0", "#f47230", "#00b894", "#f2a600"]
plt.rcParams.update({"font.size": 10})
fig, ax = plt.subplots(2, 2, figsize=(11, 8))
for c, (lab, f) in zip(cols, runs):
    d = np.loadtxt(f, comments="#")
    eps, sig, lat, nb, tw = d[:, 1], d[:, 2], d[:, 4], d[:, 6], d[:, 7]
    w = max(1, len(eps) // 60)                    # moving average: the dynamic stress is noisy
    k = np.ones(w)
    sigs = np.convolve(sig, k, mode="same") / np.convolve(np.ones_like(sig), k, mode="same")  # no edge dip
    kw = dict(color=c, lw=1.8, label=lab)
    ax[0, 0].plot(100 * eps, 1000 * sigs, **kw)
    ax[0, 1].plot(100 * eps, tw, **kw)
    ax[1, 0].plot(100 * eps, 100 * lat, **kw)
    ax[1, 1].plot(100 * eps, 100 * nb / nb[0], **kw)
    i5 = np.argmin(abs(eps - 0.05))
    print(f"{lab or f}: max strain {100*eps.max():.1f} %, twist at 5 % {tw[i5]:.2f} deg, "
          f"at end {tw[-1]:.2f} deg, peak stress {1000*sigs.max():.3g} x1e-3 E, "
          f"lateral strain at end {100*lat[-1]:.2f} %, bonds intact {100*nb[-1]/nb[0]:.1f} %")
ax[0, 0].set(xlabel="compressive strain (%)", ylabel="compressive stress (10$^{-3}$ E)",
             title="Stress-strain (moving average)")
ax[0, 1].set(xlabel="compressive strain (%)", ylabel="twist of top platen (deg)",
             title="Twist vs compression")
ax[1, 0].set(xlabel="compressive strain (%)", ylabel="lateral strain (%)",
             title="Lateral strain at mid-height (< 0: shrinks)")
ax[1, 1].set(xlabel="compressive strain (%)", ylabel="intact bonds (%)", title="Damage")
for a in ax.flat:
    a.grid(color="#e6e6e6", lw=0.8)
    a.spines[["top", "right"]].set_visible(False)
    if any(l for l, _ in runs):
        a.legend(frameon=False, fontsize=9)
ax[0, 1].axhline(0, color="#999999", lw=0.8)
ax[1, 0].axhline(0, color="#999999", lw=0.8)
plt.tight_layout()
plt.savefig("compression_results.png", dpi=150)
print("wrote compression_results.png")
