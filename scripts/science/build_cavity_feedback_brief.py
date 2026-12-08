"""Build a two-page science brief from archived measurements, without new physics."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
OUTPUT = ASSETS / "cavity_feedback_brief_2026-12-08"
INPUTS = {
    "sources": ASSETS / "source_simulation_matching_2026-12-08/source_matches.csv",
    "energy": ASSETS / "cavity_power_radio_bias_2026-12-07/staged_tracks.csv",
    "ages": ASSETS / "buoyant_gravity_bias_2026-12-08/simulation_epochs.csv",
    "slopes": ASSETS / "cavity_power_radio_literature_2026-12-08/matched_slopes.csv",
    "parent_cavities": ASSETS / "buoyant_gravity_bias_2026-12-08/observed_parent_cavities.csv",
    "observed_sizes": ASSETS / "buoyant_gravity_bias_2026-12-08/observed_size_age_distributions.csv",
    "size_comparison": ASSETS / "buoyant_gravity_bias_2026-12-08/native_observed_size_comparison.csv",
}
CASES = ("C-HI", "C-LO", "G-HI", "G-LO")
COLORS = {"C-HI": "#2562A1", "C-LO": "#16816B", "G-HI": "#C76B1B", "G-LO": "#8C5299"}
STEM = "cavity_jet_power_science_brief"


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def keyed(values):
    result = {(row["case"], int(row["index"])): row for row in values}
    if len(result) != len(values):
        raise ValueError("Duplicate case-age input")
    return result


def make_summary(inputs=INPUTS):
    source_rows = rows(inputs["sources"])
    sources = [row for row in source_rows if row["m500_rexcess_msun"]]
    energy, ages = keyed(rows(inputs["energy"])), keyed(rows(inputs["ages"]))
    expected = {(case, age) for case in CASES for age in (10, 20, 30, 40, 50)} - {("G-HI", 50)}
    if set(energy) != expected or set(ages) != expected:
        raise ValueError("Expected the same 19 valid epochs; G-HI/50 must be excluded")
    at_30 = {}
    for case in CASES:
        e, a = energy[(case, 30)], ages[(case, 30)]
        fraction = float(e["h_2p5pv_erg"]) / float(e["cumulative_net_gas_delivery_erg"])
        if not math.isclose(fraction, float(e["f_h_2p5pv"]), rel_tol=1e-12):
            raise ValueError("Enthalpy-to-delivery ratio does not reproduce archive")
        if not math.isclose(float(e["buoyant_rise_effective_age_myr"]), float(a["native_effective_myr"]), rel_tol=1e-12):
            raise ValueError("Independent clock archive does not reproduce staged tracks")
        at_30[case] = dict(enthalpy_fraction=fraction, buoyant_age_myr=float(a["native_effective_myr"]),
                           age_bias=float(a["native_over_true"]),
                           sigma295_frontal_age_myr=float(a["sigma295_effective_myr"]),
                           sigma295_sky_age_myr=float(a["sigma295_sky_effective_myr"]))
    slopes = {}
    flattening = []
    for row in rows(inputs["slopes"]):
        if row["radio_coordinate"] != "1p4ghz":
            continue
        flattening.append(1 - float(row["slope_true_age_2p5pv"]) / float(row["slope_true"]))
        if int(row["index"]) == 30:
            slopes[row["environment"]] = {key: float(row[key]) for key in
                ("slope_true", "slope_true_age_2p5pv", "slope_buoyant_rise_2p5pv")}
    if len(source_rows) != 44 or len(sources) != 36 or len(flattening) != 9:
        raise ValueError("Unexpected source or matched-pair coverage")
    early = [float(ages[(case, 10)]["native_over_true"]) for case in CASES]
    latest = [ages[max(key for key in ages if key[0] == case)] for case in CASES]
    late = [float(row["native_over_true"]) for row in latest]
    parent = rows(inputs["parent_cavities"])
    if len(parent) != 49 or any(row["true_dynamical_age_myr"] for row in parent):
        raise ValueError("Expected 49 parent cavities with no known true ages")
    parent_sources = {row["source"]: row["sigma_status"] for row in parent}
    observed_sizes = next(row for row in rows(inputs["observed_sizes"]) if row["sample"] == "cluster_parent")
    sizes = keyed(rows(inputs["size_comparison"]))
    return dict(
        source_count=len(source_rows), catalogue_associated=len(sources),
        environment_counts=dict(Counter(row["environment_primary"] for row in sources)),
        willott_f10_counts=dict(Counter(row["closest_case_willott_f10"] for row in sources)),
        cavagnolo_counts=dict(Counter(row["closest_case_cavagnolo"] for row in sources)),
        retained_epochs=len(energy), at_30_myr=at_30, full_loss_rest1p4ghz_slopes_30_myr=slopes,
        fractional_slope_reduction_range=[min(flattening), max(flattening)],
        stage_comparison=dict(early_true_age_myr=10, early_native_bias_range=[min(early), max(early)],
                              latest_native_bias_range=[min(late), max(late)],
                              latest_true_age_myr={r["case"]: float(r["true_age_myr"]) for r in latest}),
        observed_cluster_cavities=dict(count=int(observed_sizes["cavities"]),
            median_projected_centroid_kpc=float(observed_sizes["centroid_radius_kpc_median"]),
            projected_centroid_ge_50kpc=int(observed_sizes["centroid_ge_50kpc_cavities"]),
            median_published_buoyant_age_myr=float(observed_sizes["parent_published_age_myr_median"])),
        c_hi_50_centroid_range_kpc=[float(sizes[("C-HI", 50)][key]) for key in
                                  ("centroid_radius_min_kpc", "centroid_radius_max_kpc")],
        c_lo_50_centroid_range_kpc=[float(sizes[("C-LO", 50)][key]) for key in
                                  ("centroid_radius_min_kpc", "centroid_radius_max_kpc")],
        parent_sigma_provenance=dict(Counter(parent_sources.values())),
        parent_area_replay_median=dict(frontal=median(float(r["recomputed_over_published"]) for r in parent),
                                      sky=median(float(r["projected_section_over_published"]) for r in parent)),
        input_sha256={key: hashlib.sha256(path.read_bytes()).hexdigest() for key, path in inputs.items()},
        scope="Archived native geometry and full-loss radio; no X-ray recovery or spectral-age inference",
        mass_convention="M500 = 0.7 times published halo mass, for approximate matching only",
        power_reference="Nominal bipolar kinetic labels for source matching; actual cumulative net gas delivery D for energetics",
    )


def plot_panels(output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.3,
                         "axes.labelsize": 9.3, "axes.titlesize": 10.0,
                         "xtick.labelsize": 8.8, "ytick.labelsize": 8.8,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(7.35, 2.13))
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.24, top=0.76, wspace=0.63)
    sources = [row for row in rows(INPUTS["sources"]) if row["m500_rexcess_msun"]]
    ax = axes[0]
    ax.scatter([math.log10(float(r["m500_rexcess_msun"])) for r in sources],
               [math.log10(float(r["q_willott_f10_erg_s"])) for r in sources],
               s=12, color="#7C858D", alpha=0.7, linewidths=0, zorder=2)
    for case in CASES:
        mass = 1.4e14 if case.startswith("C") else 1.33e13
        power = 2e45 if case.endswith("HI") else 2e43
        ax.scatter(math.log10(mass), math.log10(power), marker="*", s=95,
                   color=COLORS[case], edgecolors="white", linewidths=0.45, zorder=4)
    ax.set(xlim=(11.8, 15.3), ylim=(40, 47.2), xticks=(12, 13, 14, 15), yticks=(40, 42, 44, 46),
           xlabel=r"$\log_{10}(M_{500}/M_\odot)$", ylabel=r"$\log_{10}(Q/{\rm erg\,s^{-1}})$")
    ax.set_title("a  Observed source regimes", loc="left", pad=8)
    energy, ages = keyed(rows(INPUTS["energy"])), keyed(rows(INPUTS["ages"]))
    for case in CASES:
        points = sorted(key for key in energy if key[0] == case)
        t = [float(energy[key]["true_age_myr"]) for key in points]
        style = dict(color=COLORS[case], marker="o", markersize=3.0, linewidth=1.5,
                     linestyle="-" if case.endswith("HI") else "--")
        axes[1].plot(t, [100 * float(energy[key]["f_h_2p5pv"]) for key in points], **style)
        axes[2].plot(t, [float(ages[key]["native_over_true"]) for key in points], **style)
    axes[1].set(xlim=(7, 53), ylim=(0, 105), xticks=(10, 30, 50), yticks=(0, 50, 100),
                xlabel="True age (Myr)", ylabel=r"$H_{2.5}/D$ (%)")
    axes[1].set_title("b  Enthalpy recovery", loc="left", pad=8)
    axes[2].set(xlim=(7, 53), ylim=(0.7, 6), xticks=(10, 30, 50), yticks=(1, 3, 5),
                xlabel="True age (Myr)", ylabel=r"$t_{\rm buoy}/t_{\rm true}$")
    axes[2].set_title("c  Buoyancy clock bias", loc="left", pad=8)
    axes[2].axhline(1, color="#555555", linewidth=0.7, linestyle=":")
    axes[1].axhline(100, color="#555555", linewidth=0.7, linestyle=":")
    for ax in axes:
        ax.grid(axis="y", color="#D8DDE1", linewidth=0.5, zorder=0)
        ax.tick_params(length=3, pad=2)
    handles = [Line2D([], [], color=COLORS[c], marker="o", markersize=3.5, linewidth=1.5,
                       linestyle="-" if c.endswith("HI") else "--", label=c) for c in CASES]
    handles.append(Line2D([], [], color="#7C858D", marker="o", markersize=3.5, linestyle="", label="Observed (a)"))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.52, 1.02),
               ncol=5, frameon=False, fontsize=9.0, handlelength=1.3, columnspacing=1.1)
    for extension in ("png", "pdf"):
        fig.savefig(str(output / ("key_science_panels." + extension)), dpi=360, facecolor="white")
    plt.close(fig)


def build_pdf(output, summary):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.platypus import Paragraph, Table, TableStyle

    target = output / (STEM + ".pdf")
    canvas = Canvas(str(target), pagesize=letter, invariant=1)
    canvas.setTitle("Cavity estimates of jet feedback")
    canvas.setAuthor("X-ray Cavities project science summary")
    canvas.setSubject("Observed source matching and separate enthalpy and buoyancy-age biases")
    left, width, y = 40.5, 531.0, 754.0
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=11, leading=13.3,
                          textColor=colors.HexColor("#161616"), alignment=TA_LEFT)
    small = ParagraphStyle("Small", parent=body, fontSize=9.2, leading=11)
    heading = ParagraphStyle("Heading", parent=body, fontName="Helvetica-Bold", fontSize=12,
                             leading=14.2)
    step = ParagraphStyle("Step", parent=heading, fontSize=11.2, leading=13.5)
    bottoms = []

    def paragraph(text, style=body, after=5):
        nonlocal y
        # Keep inline scripts inside the line box rather than against the next line.
        text = text.replace("<sub>", '<sub rise="{}" size="{}">'.format(style.fontSize * 0.20, style.fontSize * 0.73))
        text = text.replace("<super>", '<super rise="{}" size="{}">'.format(style.fontSize * 0.35, style.fontSize * 0.73))
        item = Paragraph(text, style)
        _, height = item.wrap(width, 800)
        item.drawOn(canvas, left, y - height)
        y -= height + after

    def finish_page(number):
        if y < 40:
            raise ValueError("Page {} exceeds its content budget: bottom = {:.1f} pt".format(number, y))
        bottoms.append(y)
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawRightString(left + width, 24, "{} / 2".format(number))
        canvas.showPage()

    canvas.setFillColor(colors.black)
    canvas.setFont("Helvetica-Bold", 20)
    canvas.drawString(left, y, "Cavity estimates of jet feedback")
    y -= 15
    paragraph("Science summary | 8 December 2026", small, after=6)
    paragraph("Cavity methods can bias the relation between jet power Q<sub>jet</sub> and radio luminosity L<sub>radio</sub> "
              "even before X-ray volume errors: enthalpy misses delivered energy, and buoyancy need not measure elapsed age.", after=5)
    paragraph("<b>Setup.</b> Cluster (C)/group (G) halo masses: 2.0 &times; 10<super>14</super>/1.9 &times; 10<super>13</super> solar masses. "
              "HI/LO bipolar kinetic powers: 2 &times; 10<super>45</super>/2 &times; 10<super>43</super> erg s<super>-1</super>; "
              "speed 0.1c, 15-degree half-opening angle, HD gas with adiabatic index 5/3. Stretched 960 &times; 960 &times; 1014 grid; "
              "x/y/z limits &plusmn;200/&plusmn;200/&plusmn;250 kpc; central cells 0.05 kpc. "
              "19 selected epochs at 10-50 Myr; G-HI/50 excluded for boundary interaction.", small, after=7)

    paragraph("1 Relevance to observed cavity samples", heading, after=3)
    paragraph("Total 0.1-2.4 keV L<sub>500</sub> and the REXCESS/MCXC scaling "
              "(L<sub>500</sub>/E(z)<super>7/3</super> &prop; M<sub>500</sub><super>1.64</super>) "
              "give approximate masses for 36 of 44 named B&icirc;rzan/Cavagnolo sources, including four shared-parent associations; "
              "eight lack secure global inputs. "
              "Adopt M<sub>500</sub> = 0.7 M<sub>halo</sub> for the simulations. Radio powers use Willott's 151-MHz scaling "
              "(Q &prop; f<super>3/2</super>L<sub>151</sub><super>6/7</super>; f = 10, spectral index 0.8). "
              "Of the 36, 29 are nearer C and seven nearer G; nearest-case counts in log mass and power are <b>23 C-LO, 6 C-HI, "
              "6 G-LO and 1 G-HI</b>. The cases probe relevant regimes, but many sources lie outside the power bracket. "
              "C-LO predominance is calibration-dependent: Cavagnolo's cavity-calibrated "
              "Q &prop; (&nu;L<sub>&nu;</sub>)<super>0.75</super> relation places more sources in HI. "
              "Parent halo mass need not describe a galactic corona.", after=5)

    image_height = width * 2.13 / 7.35
    canvas.drawImage(str(output / "key_science_panels.png"), left, y - image_height,
                     width=width, height=image_height, mask="auto")
    y -= image_height + 2
    paragraph("<b>Figure.</b> (a) Catalogue-associated sources, Willott f = 10; stars mark the four simulations. "
              "(b-c) Native lobe geometry and initial gravity isolate energy and clock biases, without X-ray recovery errors.", small, after=7)

    paragraph("2 Enthalpy undercounts delivered energy", heading, after=3)
    values = summary["at_30_myr"]
    percentages = ", ".join("{:.0f}%".format(100 * values[case]["enthalpy_fraction"]) for case in CASES)
    paragraph("Use H = 2.5 &sum;<sub>i</sub> p<sub>i</sub>V<sub>i</sub> over full cells with tracer &gt; 10<super>-3</super>. "
              "D is the actual cumulative net gas energy delivered by the injector, not nominal Q &times; t. "
              "At 30 Myr, H/D is <b>" + percentages + "</b> for C-HI, C-LO, G-HI and G-LO. "
              "Recovery is poorer for powerful jets and group atmospheres, consistent with stronger-shock feedback outside the lobes; "
              "the shortfall is not itself a shock-energy measurement. With full-loss 1.4-GHz radio luminosities, replacing D/t by H/t "
              "flattens the matched HI-LO log Q versus log L<sub>radio</sub> slope from <b>0.933 to 0.810</b> (C) "
              "and <b>0.912 to 0.813</b> (G) at 30 Myr. "
              "All nine matched pairs flatten, by 4-17%. Using 4pV instead raises normalisation by 1.6, not the slope.", after=6)

    paragraph("3 Understanding the buoyancy clock", heading, after=5)
    paragraph("Step 1 What does this clock estimate", step, after=3)
    paragraph("Treat a light bubble as rising at its current terminal speed, with buoyancy balanced by drag. "
              "The standard estimate is <b>t<sub>b</sub> = R[0.75 S/(2gV)]<super>1/2</super></b>. "
              "Here R is the bubble-centroid distance from the nucleus, V its volume, S the cross-section opposing its motion, "
              "and g the gravity at R. It is a travel-time proxy based on the present bubble, "
              "not an integration of its expansion history. Our baseline supplies the known initial gravity and native frontal area. "
              "Even then, the clock overestimates every retained simulation age (panel c): the jets are still actively driven. "
              "Page 2 separates evolutionary stage, inferred gravity and area convention.", after=9)

    paragraph("<b>References and methods.</b> "
              '<link href="https://heasarc.gsfc.nasa.gov/W3Browse/all/mcxc.html">MCXC</link>; '
              '<link href="https://arxiv.org/abs/1101.2043">Planck Collaboration (2011), Table 2</link>; '
              '<link href="https://arxiv.org/abs/astro-ph/9905388">Willott et al. (1999)</link>; '
              '<link href="https://arxiv.org/abs/1006.5699">Cavagnolo et al. (2010)</link>; '
              '<link href="https://arxiv.org/abs/astro-ph/0402348">B&icirc;rzan et al. (2004)</link>; '
              '<link href="https://arxiv.org/abs/2511.01193">Stewart et al. (2025), Table 1</link>. '
              '<link href="https://github.com/BWBrook/xray_cavities/blob/main/docs/exchange/logs/2026-12-08-cavity-feedback-science-brief.md">'
              'Project input tables and reproduction</link>.', small, after=0)
    finish_page(1)

    y = 754.0
    canvas.setFillColor(colors.black)
    canvas.setFont("Helvetica-Bold", 18)
    canvas.drawString(left, y, "Buoyancy clock bias step by step")
    y -= 23

    paragraph("Step 2 Are the observed bubbles early or late", step, after=3)
    paragraph("At 10 Myr our baseline t<sub>b</sub>/t<sub>true</sub> is <b>4.4-5.5</b>; at the latest valid "
              "40-50 Myr outputs it is <b>1.3-2.9</b>. Later expansion is closer to the clock, but not unbiased. "
              "The observed sample does not establish that most cavities belong to our latest bins. "
              "Among 45 cluster cavities with published geometry in the B&icirc;rzan sample, the median quoted buoyant age is 42 Myr, "
              "but the median projected centroid distance is only 23 kpc; just 7 are at least 50 kpc out. "
              "C-HI/50 centroids are 103-107 kpc out and C-LO/50 centroids about 52 kpc out. "
              "Typical projected sizes are therefore smaller than our latest cluster lobes, not evidence for a predominantly late-time match. "
              "Large systems such as MS 0735 and Hydra A's outer cavities "
              "are relevant late-time comparisons; smaller sources need joint matching in power, environment and geometry. "
              "Projection matters, and using a quoted buoyant age to select a true-age bin would be circular.", after=8)

    paragraph("Step 3 Stellar motions approximate the gravitational field", step, after=3)
    paragraph("B&icirc;rzan et al. (2004) use <b>g<sub>&sigma;</sub> = 2&sigma;<sub>*</sub><super>2</super>/R</b>, "
              "an isothermal-sphere approximation based on central stellar dispersion; they adopt 280 km/s when it is unavailable. "
              "B&icirc;rzan (2008) uses Rafferty (2006) cavity properties, whose default is 295 km/s. "
              "Of the 24 B&icirc;rzan (2008) systems, 11 have measured and 13 default dispersions. Cavagnolo (2010) follows the buoyant method, "
              "but does not publish all new per-source inputs: <b>do not assume every value is measured or set to 295 km/s</b>. "
              "Five poorly confined objects instead use 0.65 times the gas sound speed and are excluded from its calibration fit.", after=5)
    paragraph("Central stellar motions need not trace the total halo gravity at the cavity radius. "
              "At fixed geometry, t<sub>b,&sigma;</sub>/t<sub>b,g0</sub> = [Rg<sub>0</sub>/2]<super>1/2</super>/&sigma;<sub>*</sub>. "
              "Too small a dispersion gives too weak gravity, too long an age and too low a power; too large does the reverse. "
              "This gravity error is additional to the terminal-clock error already present with known g<sub>0</sub>.", after=8)

    paragraph("Step 4 The frontal area is not the sky area", step, after=3)
    paragraph("For a prolate lobe with long semi-axis a along its motion and transverse semi-axis b, "
              "<b>S<sub>front</sub> = &pi;b<super>2</super></b> is the face pushing through the gas; "
              "<b>S<sub>sky</sub> = &pi;ab</b> is its elongated side-on silhouette. Replacing the former by the latter "
              "multiplies the age by (a/b)<super>1/2</super>: an aspect ratio of 4 doubles the age and halves H/t. "
              "Our replay of 49 published parent ages agrees better with sky area, but this does not verify Cavagnolo's "
              "unpublished new-source implementation. Our three map azimuths are all side-on, not an inclination test; "
              "tilting the jet also changes its apparent centroid distance.", after=5)

    paragraph("<b>Illustration at true age 30 Myr.</b> Each row holds the native lobe geometry fixed except for the stated area change. "
              "The 295-km/s choice is a sensitivity test, not a stellar measurement in these simulations.", small, after=5)
    header = ["Case", "Known initial gravity\nFrontal area", "Assume 295 km/s\nSame frontal area", "Also use sky area\nSame 295 km/s"]
    table_rows = [header] + [[case] + ["{:.1f} Myr".format(values[case][key]) for key in
                    ("buoyant_age_myr", "sigma295_frontal_age_myr", "sigma295_sky_age_myr")] for case in CASES]
    table = Table(table_rows, colWidths=[64, 153, 157, 157])
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("LEADING", (0, 0), (-1, -1), 11), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDF0F2")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9D9D9")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    _, table_height = table.wrap(width, 800)
    table.drawOn(canvas, left, y - table_height)
    y -= table_height + 8

    paragraph("Step 5 Age bias can flatten or steepen the radio relation", step, after=3)
    paragraph("The two factors multiply: <b>Q<sub>cav</sub>/(D/t) = (H/D)(t/t<sub>eff</sub>)</b>, "
              "where t<sub>eff</sub> is the enthalpy-weighted harmonic age of the two lobes. "
              "If the high-power source has the larger fractional age overestimate, its power is suppressed more and the slope flattens. "
              "The reverse steepens it. At 30 Myr our native clock steepens the cluster slope (0.810 to 0.916) "
              "but flattens the group slope (0.813 to 0.694). With 295 km/s plus sky area, the cluster clock also flattens at 40-50 Myr. "
              "Thus stage and method can change the sign. Radio evolution and possible composition-dependent f(Q) add uncertainty; "
              "four histories do not establish a population slope. Spectral ages remain excluded.", after=7)

    paragraph("<b>Clock references.</b> "
              '<link href="https://arxiv.org/abs/astro-ph/0402348">B&icirc;rzan et al. (2004), section 3</link>; '
              '<link href="https://arxiv.org/abs/astro-ph/0605323">Rafferty et al. (2006), Table 1 and Appendix</link>; '
              '<link href="https://arxiv.org/abs/0806.1929">B&icirc;rzan et al. (2008), section 2</link>; '
              '<link href="https://arxiv.org/abs/1006.5699">Cavagnolo et al. (2010), sections 3.1 and 4.3</link>. '
              '<link href="https://github.com/BWBrook/xray_cavities/blob/main/docs/science/buoyant_gravity_bias_2026-12-08.md">'
              'Project age, size, gravity and area audit</link>.', small, after=0)
    finish_page(2)
    canvas.save()
    return target, bottoms


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--plots-only", action="store_true")
    parser.add_argument("--document-only", action="store_true")
    args = parser.parse_args()
    if args.plots_only and args.document_only:
        parser.error("Choose at most one build phase")
    args.output.mkdir(parents=True, exist_ok=True)
    summary = make_summary()
    if not args.document_only:
        plot_panels(args.output)
    if not args.plots_only:
        target, bottoms = build_pdf(args.output, summary)
        from pypdf import PdfReader
        if len(PdfReader(str(target)).pages) != 2:
            raise ValueError("The expanded brief must contain exactly two pages")
        summary["document"] = dict(pages=2, lowest_content_y_pt_by_page=bottoms, filename=target.name)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print("Built " + str(args.output))


if __name__ == "__main__":
    main()
