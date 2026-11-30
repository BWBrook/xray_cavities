"""Paired slab maps and annular support for the collaboration's private figure set."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
import numpy as np


def plot_unit(identity, panels, output):
    fig, axes = plt.subplots(2, 4, figsize=(13.3, 7.4), width_ratios=[1, 1, 1, 1.55], layout="constrained")
    title = f"{identity['case']}   {identity['actual_age_myr']:.4f} Myr"
    if identity["cohort"] == "exposed_pilot":
        title += "   ·   exposed pilot"
    fig.suptitle(title, fontsize=15)
    norm = TwoSlopeNorm(vmin=-0.3, vcenter=0, vmax=0.3)
    image = None
    for row, depth in enumerate(("slab30", "slab10")):
        grid, full, slab, fits, excluded = panels[depth]
        # Display uniform 0.5-kpc pixels; selection and areas used every native pixel.
        disp = np.arange(-125.0, 125.0, .5) + .25
        ix = np.searchsorted(grid.ue, disp, side="right") - 1
        iz = np.searchsorted(grid.ze, disp, side="right") - 1
        view = np.ix_(iz, ix)
        def contour(ax, mask, color, width):
            m = mask[view]
            if m.any() and not m.all():
                ax.contour(disp, disp, m.astype(int), levels=[.5], colors=color, linewidths=width)
        for col, arm in enumerate(("old", "velocity", "exclusion")):
            ax = axes[row, col]
            if arm == "exclusion":
                if excluded is not None:
                    ax.imshow(excluded[view], origin="lower", extent=(-125, 125, -125, 125),
                              cmap="Greys", interpolation="nearest", vmin=0, vmax=1)
            elif arm in fits and fits[arm][1] is not None:
                selected = fits[arm][1]
                image = ax.imshow(selected.deficit[view], origin="lower", extent=(-125, 125, -125, 125),
                                  cmap="RdBu_r", norm=norm, interpolation="nearest")
                contour(ax, selected.mask, "#172326", .9)
            else:
                ax.text(.5, .08, "Fit unavailable", ha="center", transform=ax.transAxes, fontsize=8)
            contour(ax, full > 0, "#38bb5f" if arm != "exclusion" else "#cc5585", .9)
            circle = plt.Circle((0, 0), 120, fill=False, ls=":", lw=.65, color="#7c7777")
            ax.add_patch(circle)
            ax.set(xlim=(-125, 125), ylim=(-125, 125), aspect="equal", xticks=(-100, 0, 100), yticks=(-100, 0, 100))
            ax.tick_params(labelsize=7)
            if row == 0:
                ax.set_title(("Unmasked fit", "Velocity-excluded fit", "Excluded fitting pixels")[col], fontsize=10)
            if row == 1:
                ax.set_xlabel("x (kpc)", fontsize=8)
            if col == 0:
                ax.set_ylabel(f"±{depth[4:]} kpc slab\nz (kpc)", fontsize=9)
        ax = axes[row, 3]
        old = fits["old"][0].rows
        x = np.array([a["r_center_kpc"] for a in old])
        ax.plot(x, [a["baseline_profile"] for a in old], color="#4a4a4a", lw=1.2, label="Unmasked fit")
        if "velocity" in fits:
            rows = fits["velocity"][0].rows
            direct = np.array([a["support_class"] == "direct" for a in rows])
            if any(a["log_slope_profile"] is not None for a in rows):
                ax.plot(x, [a["log_slope_profile"] for a in rows], color="#ce6334", lw=1.6, label="Velocity-excluded fit")
                ax.scatter(x[direct], [a["retained_median"] for a in rows if a["support_class"] == "direct"],
                           color="#2e7992", s=10, zorder=3, label="Measured median")
            for c, col in (("inner_extrapolated", "#efd5a2"), ("interpolated", "#bddde7"), ("outer_extrapolated", "#decfe3")):
                for a in rows:
                    if a["support_class"] == c:
                        ax.axvspan(a["r_inner_kpc"], a["r_outer_kpc"], color=col, alpha=.55, lw=0, zorder=-1)
        ax.set(yscale="log", xlim=(0, 180), xlabel="Radius (kpc)", ylabel="1-keV brightness (mJy sr⁻¹)")
        ax.tick_params(labelsize=8)
        if row == 0:
            ax.set_title("Radial background and support", fontsize=10)
            ax.legend(loc="best", fontsize=7, frameon=False)
    if image is not None:
        fig.colorbar(image, ax=axes[:, :2], fraction=.03, pad=.02, shrink=.80, label="Fractional brightness deficit",
                     orientation="horizontal", extend="both")
    legends = [Line2D([], [], color="#172326", label="Selected outline"), Line2D([], [], color="#38bb5f", label="Full lobe"),
               Line2D([], [], color="#cc5585", label="Full lobe on exclusion panel"),
               Line2D([], [], lw=5, color="#efd5a2", label="Inward extrapolation"),
               Line2D([], [], lw=5, color="#bddde7", label="Interpolated")]
    fig.legend(handles=legends, loc="outside lower center", ncol=5, frameon=False, fontsize=8)
    fig.savefig(output, dpi=113, facecolor="white")
    plt.close(fig)
