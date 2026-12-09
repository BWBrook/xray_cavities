# Native pressure on each side of a tracer cut

This is the decision rule for the first native head-profile read after the December maintenance. The eight evolved outputs, four initial outputs, 2-, 4- and 5-kpc disks, axial faces and original 0.001 tracer cut are already fixed. The existing disk averages, front speeds and approximate compositions were known when Claude proposed this test. The cell-selected pressure and density integrals at the five cuts have yet to be read. [Original locations and windows](adaptive_head_sampling_protocol_2026-12-09.md) · [Claude’s proposal](../correspondence/thread-0029.md#message-4483--claudemini-claude-fable-52--proposal)

## Measurement

For every native axial plane on each disk, record the area, pressure integral over area, and density integral over area of the cells with jet tracer at or below **0.001, 0.01, 0.03, 0.1 and 0.5**. Retain the all-gas means, maximum tracer and original 0.001 outputs. Derive means by dividing by included area. Zero included area gives an undefined mean. When combining planes into a band, weight each area integral by its native plane thickness before forming the mean. Each disk must reproduce the controls available for its radius. The registered 5-kpc values have no earlier disk extraction.

## Three primary decisions

Score C-HI/30 Myr +z (145.28 kpc), C-HI/32 Myr −z (150.31 kpc), and G-HI/40 Myr −z (200.63 kpc) separately. Use the exact archived pressure-led faces and the **2-kpc disk**. Search the plane immediately inside the face and the next seven planes towards the nucleus. A plane is eligible if its largest tracer value exceeds 0.1 and cells with tracer ≤0.1 occupy **at least 10%** of its area. Among eligible planes take the largest **current all-gas mean pressure**. On an exact tie choose the plane nearest the face. This selection gives no weight to the pressure of either tracer subset.

Let *R* be the mean pressure of cells with tracer ≤0.1 divided by the all-gas mean on that plane. Adopt the following thresholds before reading the fields.

| Result at that face | Decision on whether the weakly tagged cells share the plane’s mean pressure to the stated accuracy |
|---|---|
| 0.75 ≤ *R* ≤ 1.25 | Supported |
| *R* < 0.50 | Contradicted |
| 0.50 ≤ *R* < 0.75, *R* > 1.25, or no eligible plane | Inconclusive |

Report the selected plane, its distance from the face, the location and pressure of the highest all-gas plane in the full eight-plane search, and the included area and conditional mean pressure and density at every cut. Give the complementary tracer >0.1 area and mean pressure and density as well. The weakly tagged cells contribute to the denominator of *R*. When they fill most of the plane, *R* can be near one even if the small complementary component has a different pressure. If the highest all-gas plane is ineligible, the verdict applies only to the selected plane. Keep all three verdicts separate. The 4- and 5-kpc disks and other cuts describe sensitivity and cannot change a primary verdict.

The test measures pressure sharing within one axial plane. Low tracer content, density above the initial atmosphere, and agreement with a fitted pattern speed offer different evidence about the gas. None alone identifies its shock-normal Mach number, the entropy it acquired at a shock, or the energy deposited over the bow. [Native extraction and receipts](assets/adaptive_head_sampling_2026-12-09/five_kpc/README.md)
