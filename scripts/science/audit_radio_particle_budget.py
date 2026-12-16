"""Check production cut-offs and illustrative radio particle-budget factors.

This reads compact provenance only. It does not run PRAiSE, change archived
luminosities, or fit a particle-content relation to observed jet powers.
"""

import ast
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RADIO = ROOT / "docs/science/assets/four_case_selected_age_observables_2026-08-26"
CASES = {
    "C-HI": "completed_radio_pair_1/C-HI",
    "C-LO": "completed_radio_final/C-LO",
    "G-HI": "completed_radio_pair_1/G-HI",
    "G-LO": "completed_pair_2/G-LO-radio",
}
OUTPUT = ROOT / "docs/science/assets/radio_particle_budget_2026-12-16"

# Published membership, not inferred powers: C18 Table 1 and I17 Table 1.
FRI_SOURCES = (
    "3C31", "3C66B", "3C76.1", "3C293", "3C296", "3C310", "3C338",
    "3C346", "3C386", "3C442A", "3C449", "3C465", "NGC6109",
    "NGC6251", "NGC7385", "PKS0620-52", "PKS0625-35", "PKS0625-53",
    "PKS0915-11", "PKS1648+05", "PKS1839-48", "PKS1954-55",
    "TOOT1301+3658", "TOOT1255+3556", "TOOT1626+4523", "TOOT1630+4534",
    "TOOT1307+3639",
)
FRII_SOURCES = (
    "3C33", "3C35", "3C98", "3C192", "3C219", "4C73.08", "3C285",
    "3C303", "3C321", "3C326", "3C433", "3C452", "PKS0034-01",
    "PKS0038+09", "PKS0043-42", "PKS0213-13", "PKS0349-27",
    "PKS0404+03", "PKS0806-10", "PKS0945+07", "PKS1559+02",
    "PKS2221-02", "PKS2356-61", "3C16", "3C46", "3C200", "3C228",
    "3C244.1", "3C274.1", "3C330", "3C427.1", "3C457", "6C0850+3747",
    "6C0857+3945", "6C1132+3439", "6C1200+3416", "7C0219+3423",
)


def electron_energy_integral(gmin, gmax, s, kinetic=True):
    """Integrate (gamma-1)*gamma**(-s), or its ultra-relativistic limit."""
    if not all(math.isfinite(x) for x in (gmin, gmax, s)):
        raise ValueError("finite electron parameters required")
    if not 1 <= gmin < gmax:
        raise ValueError("require 1 <= gmin < gmax")

    def power_integral(exponent):
        if abs(exponent) < 1e-12:
            return math.log(gmax / gmin)
        return (gmax ** exponent - gmin ** exponent) / exponent

    integral = power_integral(2 - s)
    if kinetic:
        integral -= power_integral(1 - s)
    return integral


def radio_factors(chi, s=2.2, eta=0.03):
    """Unaged j_nu ratios at fixed pressure, with tangled relativistic B.

    chi = P_nonradiating/P_e, not the observed external/equipartition ratio.
    The fixed-eta branch changes B and is not a full-loss recalculation.
    """
    if not all(math.isfinite(x) for x in (chi, s, eta)):
        raise ValueError("finite partition parameters required")
    if chi < 0 or eta < 0 or s <= 1:
        raise ValueError("invalid partition parameters")
    electron_fraction = (1 + eta) / (1 + eta + chi)
    return {
        "chi_pressure_ratio": chi,
        "fixed_B_luminosity_factor": 1 / (1 + chi),
        "fixed_eta_unaged_luminosity_factor": electron_fraction ** ((s + 5) / 4),
        "fixed_eta_B_factor": math.sqrt(electron_fraction),
    }


def production_parameters(root=ROOT):
    path = root / "scripts/science/g_lo_snapshot_radio.py"
    tree = ast.parse(path.read_text())
    names = ("GMIN", "GMAX", "S", "ETA", "EXPECTED_PRAISE2_COMMIT",
             "EXPECTED_PRAISE2_SOURCE_SHA256")
    constants = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    constants[target.id] = ast.literal_eval(node.value)
    if set(constants) != set(names):
        raise ValueError("production radio constants incomplete")
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name)
             and node.func.id == "build_praise2_call_kwargs"]
    if len(calls) != 1:
        raise ValueError("production PRAiSE call is ambiguous")
    keywords = {kw.arg: kw.value for kw in calls[0].keywords}
    for keyword, constant in (("gmin", "GMIN"), ("gmax", "GMAX"),
                              ("eta", "ETA"), ("s", "S")):
        node = keywords[keyword]
        if not isinstance(node, ast.Name) or node.id != constant:
            raise ValueError("production call no longer uses " + constant)
    if ast.literal_eval(keywords["losses"]) != (0, 4):
        raise ValueError("expected both lossless and full-loss branches")
    receipts = {}
    for case, folder in CASES.items():
        metadata = json.loads((root / RADIO.relative_to(ROOT) / folder
                               / "g_lo_snapshot_radio_metadata.json").read_text())
        source = metadata["praise2"]
        if metadata["case"] != case or metadata["status"] != "complete_corrected_praise2_snapshot_radio":
            raise ValueError("incomplete radio receipt for " + case)
        if (source["commit"] != constants["EXPECTED_PRAISE2_COMMIT"]
                or source["source_sha256"] != constants["EXPECTED_PRAISE2_SOURCE_SHA256"]):
            raise ValueError("production source identity mismatch for " + case)
        receipts[case] = source
    return {"driver_constants": constants, "case_receipts": receipts,
            "limitation": "Receipts pin PRAiSE source, but do not store gmin; the production driver passes it explicitly."}


def build_audit():
    production = production_parameters()
    p = production["driver_constants"]
    gamma_rows = []
    for gmin in (10.0, 100.0, p["GMIN"], 1000.0):
        row = {"gamma_min": gmin}
        for kinetic, label in ((True, "kinetic_energy"), (False, "ultrarelativistic")):
            row[label + "_luminosity_factor"] = (
                electron_energy_integral(p["GMIN"], p["GMAX"], p["S"], kinetic)
                / electron_energy_integral(gmin, p["GMAX"], p["S"], kinetic))
        gamma_rows.append(row)
    return {
        "kind": "analytic_sensitivity_not_a_PRAiSE_recalculation",
        "production": production,
        "gamma_min_sensitivity": gamma_rows,
        "particle_pressure_sensitivity": [radio_factors(x, p["S"], p["ETA"])
                                          for x in (0.0, 1.0, 3.4, 9.0)],
        "source_crossmatch": {
            "croston_2018_FRI": list(FRI_SOURCES),
            "ineson_2017_FRII": list(FRII_SOURCES),
            "matched_sources": sorted(set(FRI_SOURCES) & set(FRII_SOURCES)),
            "interpretation": "No FRI pressure-versus-independent-Ineson-power pairs; no power law fitted.",
        },
    }


if __name__ == "__main__":
    result = build_audit()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("gamma_min_sensitivity", "particle_pressure_sensitivity")}, indent=2))
