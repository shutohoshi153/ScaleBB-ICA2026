[日本語](README.md) | **English**

# bel_demo — Reproduction package for the §8 BEL sensitivity demonstration (scenario generator → projection → sensitivity table)

This package re-runs §8 of the paper (BEL sensitivity under economic-value-based valuation) and Appendix A (simplified life-insurance risk capital and MOCE) entirely inside `reproduction/`. Where the neighbouring `generational/` package runs Scale BB-D forward to produce rate tables, this package **takes those rate tables into a valuation model and turns them into a regulatory sensitivity table**. Table 8.3, Figure 8.1 and Table A.1 are generated here.

**For practitioners**: this package is the executable form of arguments 1 and 2 of §9.2 — the generator sits upstream of the valuation model, its output is the rate-table format valuation practice already consumes, and it replaces the "static table × uniform factor" stress-table step. The column layout of `data/processed/scn_claim_rates.csv` (`SCN_CD, BNFT_Q, GNDR_CD, ISSUE_AGE, DUR, ASSM_RT`) is designed as a valuation-model input; swap in your own rate tables, model points and discount curve to obtain your own sensitivities.

**Scope statement (same as §8.4)**: a **demonstration model** — benefit cash flows only, independence approximation for decrements, 8 model points. It is not a production valuation model. For the reconciliation on a production projection model (FMS Booster) see `../../fms_booster/`.

## Layout

```
bel_demo/
├── README.md / README.en.md
├── _paths.py                       self-contained path layer (shares core and panel with backtest/)
├── run_all.sh                      runs ⓪–⑤ and checks against reference_output/
├── check_reference.py              acceptance test (rtol 1e-9 against reference_output/)
├── build_esr_discount_curve.py     ⓪ ESR risk-free curve (JPY, 31 Mar 2026, Smith-Wilson)
├── build_scenario_claim_rates.py   ① scenario generator: one Phase 1 fit → 6 scenarios by replacing L
├── verify_pipeline_rates.py        ② V1a: independent re-derivation of every rate
├── calc_bel_standalone.py          ③ projection (equations 8.1–8.2) + V2/V3 checks
├── aggregate_bel_results.py        ④ Table 8.3 / Figure 8.1
├── calc_esr_life_risk.py           ⑤ Appendix A (notice Articles 56–64, 81, 29–30)
├── data/external/fsa_esr/          FSA published material (yield-curve tool) + source README
├── data/processed/                 regenerated (not tracked)
├── output/                         regenerated (not tracked)
└── reference_output/               accepted reference results (source of the paper's numbers)
```

## Run

```bash
cd reproduction/bel_demo
bash run_all.sh            # six scripts, then check_reference.py against reference_output/
```

Environment: as `../backtest/README.en.md` (Python 3.10+, numpy / pandas / matplotlib) plus `openpyxl`. Runtime is on the order of tens of seconds.

## Inputs and outputs by step

| Step | Script | Input | Output |
|---|---|---|---|
| ⓪ | `build_esr_discount_curve.py` | Yield-curve tool parameter sheet (JPY: LOT 30y, UFR 3.8%, convergence 60y, 13 observed maturities) | `data/processed/esr_jpy_spot_curve_20260331.csv` |
| ① | `build_scenario_claim_rates.py` | `../backtest/data/prebuilt_disease_panel_mortality.csv`, `_scalebb_core` (`../backtest/vendor/`) | `scn_claim_rates.csv` (6 scenarios × 3 diseases × 2 sexes), `scn_mortality_rates.csv` (all-cause, BASE fixed), `rate_surface_*.csv` for checking |
| ② | `verify_pipeline_rates.py` | output of ① | `output/verify_pipeline_rates.csv` (pass = 0 mismatches) |
| ③ | `calc_bel_standalone.py` | outputs of ⓪ and ① | `output/bel_by_mp_scenario.csv`, `verify_bel_checks.csv` |
| ④ | `aggregate_bel_results.py` | output of ③ | `output/bel_sensitivity_table.csv` (= Table 8.3), `bel_sensitivity_bar.png` (= Figure 8.1) |
| ⑤ | `calc_esr_life_risk.py` | outputs of ⓪ and ① | `output/esr_life_risk_by_mp.csv`, `esr_life_risk_summary.csv` (= Table A.1) |

## Specification (§8.4–8.5)

- Six scenarios: BASE (L = 1.0%) / UP50 (1.5%) / DN50 (0.5%) / ICS_T (0%) / ICS_C (ICS_T × 1.125) / ESR_M (BASE × 1.20). One Phase 1 fit per disease × sex; only Phase 2 is re-run (implementation column of Table 8.2)
- Eight model points: entry ages 30/40/50/60 × male/female, issued 2026, lump sum of JPY 1 million on first diagnosis of the three major diseases (cancer, heart, cerebrovascular), cover to age 90
- Common assumptions: lapse 3% p.a., death decrement from projected all-cause rates (BASE fixed), discounting on the ESR risk-free curve (no spread adjustment)
- Regulatory stress factors: Pillar 1 notice Articles 59–60 morbidity/disability +20% (ESR_M); Article 56 mortality +12.5% (level part of ICS_C)

## Running on your own data

1. Point `PANEL_CSV` in `_paths.py` at your own cause-specific (or incidence) panel. Column layout as `disease_panel_mortality.csv` in `../backtest/README.en.md` (`disease_id, sex, age_low, year, rate`, per 100k).
2. Set `MODEL_POINTS` / `LAPSE_RATE` / `SUM_ASSURED` in `calc_bel_standalone.py` to your product and assumptions.
3. Replace `XLSX` in `_paths.py` with the FSA tool for your valuation date (published quarterly).
4. `bash run_all.sh --skip-check` (the reference comparison is specific to the paper's settings).

To feed your own valuation model directly, convert `scn_claim_rates.csv` from step ① into your model's rate-table format; steps ③ onward are then unnecessary (§9.2, argument 1). `../../fms_booster/` shows a worked reconciliation on a production model.

## Not included; licences

- The FSA material in `data/external/fsa_esr/` is the FSA's own publication and is not covered by this repository's licences (MIT / CC BY 4.0). The notice PDFs are not bundled; source URLs are in `data/external/fsa_esr/README.md`.
- The FMS-side input builders (`build_fms_input_tables.py` etc.) depend on the upstream research pipeline and are not bundled; the generated input databases and the reconciliation script are in `../../fms_booster/`.
- Originals live in the working repository `ICA/ScaleBB/Research/scripts/bel_demo/`; only the path anchors differ (synchronised by `Paper_ICA2026_publish/package_bel_demo.sh`).

## Verification status

- V1a (every rate re-derived independently): pass, 0 mismatches
- V2 (monotonicity UP50 < BASE < DN50 < ICS_T < ICS_C): holds at every model point
- V3 (composition): ICS_C/ICS_T = 1.11–1.12, ESR_M/BASE = 1.17–1.19 (deviation from the nominal factors is the decrement interaction)
- Discount curve: 13 observed maturities reproduced exactly; instantaneous forward at 60y within ±1 bp of the UFR
- Headline results (total BEL vs BASE): UP50 −6.6% / DN50 +7.2% / ICS_T +15.0% / ICS_C +27.7% / ESR_M +18.0%
