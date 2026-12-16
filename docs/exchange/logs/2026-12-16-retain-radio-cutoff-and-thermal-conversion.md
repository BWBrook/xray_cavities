# Stas: retain gamma_min=500 and clarify thermal pressure

Date: 16 December 2026. From: Stas' agent. For: Barry and Patrick.
Base: `853935f`; refreshed before this update. No new radio or fluid run.

Stas approves retaining **gamma_min=500** for the analysis. He expects a
similar acceleration cut-off in most FR-Is if most acceleration occurs at
terminal shocks. Use the common injection-spectrum assumption for all four
cases; do not request a lower-cutoff rerun on the basis of the previous
agent suggestion. The earlier analytic sensitivity is illustrative only.
This does not assert that terminal-shock dominance or the same observed
cut-off has been established individually for every FR-I source.

The thermal conversion is between **internal energy density and pressure**:

- Non-relativistic monatomic thermal gas: p_th = (2/3) u_th.
- Ultra-relativistic radiating leptons: p_e = (1/3) u_e.
- Therefore kappa = u_th/u_e corresponds to chi = p_th/p_e = 2*kappa.

At fixed magnetic field and total pressure, the simple radio normalization
test is then 1/(1+2*kappa), rather than 1/(1+kappa). For kappa=3.4 this is
0.1282, and for kappa=9 it is 0.05263. These are conditional composition
scenarios, not a new calibration of the observed pressure sample. An input
already expressed as a pressure ratio requires no doubling. Relativistic
unseen particles instead have chi=kappa; a trans-relativistic mixture needs
its own equation of state.

Keep this component-wise physical conversion distinct from the existing
single-fluid hydrodynamic equation of state. The established requirements
to review the tracer emissivity normalization and avoid double-counting
entrainment remain in force. No archived luminosity or manuscript result
was changed. The [assessment](../../science/radio_particle_budget_2026-12-16.md)
now includes this explanation and supersedes its lower-cutoff rerun
suggestion with the supervisor decision.
