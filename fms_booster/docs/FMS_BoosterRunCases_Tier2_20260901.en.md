[日本語](FMS_BoosterRunCases_Tier2_20260901.md) | **English**

# FMS Booster Run Case Definitions — Tier 2 (Case E + RUN-V)

**Date:** 2026-09-01
**Prerequisite:** Tier 1 (cases A/B/C) passed all V1b criteria with the 2026-08-31 production run (① FMS vs mirror max 1.9×10⁻⁵%, ② convention gap −5.07 to −3.65%, ③ sensitivity gap max 0.343pp). This document defines two follow-up validations.
**Model:** the same `Scenario_Model_BELDemo` as Tier 1 (including the one-line [BELDEMO] Erase PV fix). **Tier 2 again requires zero code changes** — everything is on the input-data side. Because of the Erase PV fix, the cell execution order is free (only if you run the original unmodified module, keep the Tier 1 ascending-term order 60→50→40→30).
**Reference:** `FMS_BoosterRunCases_Tier1_20260805.md` (baseline settings; this document lists only the differences).

| Case | Content | Purpose |
|---|---|---|
| **E** | Add premium and expense cash flows (8 MPs × 6 scenarios) | Extend the benefit-only Tier 1 to a BEL with income and expenses; confirm the sensitivity structure is preserved under locked-in premiums |
| **V** | Volume run — replicate model points to 1k / 10k / 100k policies and measure run time | The Tier 1 "48 cells in 1 second" is dominated by fixed overhead. Measure linearity in policy count and a practice-scale wall-clock time (strengthens §9.2 argument 4 of the paper) |

---

## 1. Case E — premium and expense cash flows

### 1.1 Changes from Tier 1 (all data-side)

| Item | Tier 1 | Case E |
|---|---|---|
| TBL_MP.PREM | 0 | gross premium (monthly, table below) |
| TBL_MP.PAYCYC_CD | '1' | **'12' (monthly)** |
| TBL_ACQ / TBL_MNT / TBL_COMM | all 0 | non-zero (§1.3) |
| TBL_LAPSE and everything else | — | **unchanged** (lapse 0 + merged into the Lives rate; rates, benefits and discounting identical to Tier 1) |

Lapse stays merged into the Lives rates (TBL_LAPSE = 0), so the surrender path remains inactive (`Surr_Val = 0` on every S02 row) and the C01/C02 reserves do not affect the results.

### 1.2 Premiums (common to all scenarios — locked in at issue)

Level monthly net premiums are computed from the BASE-scenario expected rates (decrement = deaths + the 3 diseases only; lapse conservatively not credited), a pricing interest rate of 1.0% (an illustration at the level of the standard rate for regular-premium business), and the same monthly conventions as FMS (premiums at the start of month, claims mid-month). Gross = net / (1 − 0.25), rounded to whole yen:

| MP | M30 | M40 | M50 | M60 | F30 | F40 | F50 | F60 |
|---|---|---|---|---|---|---|---|---|
| Monthly gross premium (yen) | 409 | 572 | 839 | 1,310 | 249 | 347 | 498 | 741 |

The 25% expense loading sits inside the range of publicly disclosed premium breakdowns (about 21% for whole-life medical with whole-life payment; 23–41% for 10-year term life). Details in `fms_input_tier2e/premium_basis_tier2e.csv`.

### 1.3 Expenses (stylized, exercising all five expense paths of C03)

| Table | Setting | Meaning in C03 |
|---|---|---|
| TBL_ACQ | ACQ_POL = 1,000 yen, ACQ_PREM1..24 = 25% (column 25 = 0) | Acquisition: per-policy amount in month 1 + premium-proportional for the first 24 months |
| TBL_MNT | MNT_POL = 300 yen/year, MNT_PREM = 5%, MNT_claim = 1% | Maintenance: per-policy (monthly 1/12, start of month) + premium-proportional (start) + claim-proportional (mid-month) |
| TBL_COMM | COMM_RT1..25 = 5% | Commission: whole payment period (column 25 continues from month 25 on) |

PV(expenses + commission) / PV(premiums) = 16.7–25.4% (mirror pre-computation), consistent with the 25% loading.

### 1.4 Settings (differences from Tier 1 §4 only)

- Switch the DB file paths to `fms_input_tier2e/BELDemoE_{Input,Assump,Scn,MP}.db` (table names, PROD_CD, rate codes and CTR_POLNO are identical to Tier 1).
- Master_Name `BELDEMOE` recommended (avoids mixing up outputs). All other GParam/SParam as in Tier 1.
- The S03 output must include `PV_Income_B / PV_Outgo_B / PV_Outgo_M / Net_CF` (the standard S03 columns suffice).

### 1.5 Runs

| RUN | Cell_List | MPs | Purpose |
|---|---|---|---|
| **RUN-E00** | `BD_BASE_60` (Test_Opt='Y') | 1 | Smoke test. Check in S02: `Prem_Inc > 0`, `Commission > 0`, `Surr_Val = 0` |
| **RUN-EA1** | the 4 BASE products | 8 | V2b-①. **Please also return the S02 monthly cash flows** (for S-inv2) |
| **RUN-EB1–EB5** | UP50 / DN50 / ICS_T / ICS_C / ESR_M | 8 each | V2b-③ judged after all runs |
| **RUN-EC1** (optional) | all 24 cells in one run | 48 | Regression check, combined time |

### 1.6 Acceptance criteria

| # | Criterion | Content | Pass/fail |
|---|---|---|---|
| **V2b-①** | Component-wise reconciliation (primary) | FMS `PV_Income_B` / `PV_Outgo_B` / `PV_Outgo_M` vs the monthly mirror (`scripts/verify_v2b_fms_pv.py`) within **±1% per component** for all 48 cells (expected ≲0.1%). Net_CF nets income against outgo and its denominator shrinks, so the components are the pass/fail basis | pass/fail |
| **V2b-③** | Sensitivity structure | ΔBEL% (Net_CF vs BASE) agrees between FMS and the mirror within ±0.5pp for all cells | pass/fail |
| **S-inv2** | Invariants | every S02 row `Surr_Val = 0`, `Prem_Inc > 0` (paying months); every S03 row `PV_Income_M = PV_Income_E = PV_Outgo_E = 0` | pass/fail |

For reference (mirror pre-computation): the BASE net BEL is −55,408 to −24,479 yen (PV of premiums exceeds PV of outgo — a gain at issue, the consequence of the loading and the discount-curve difference). The absolute ΔBEL between scenarios equals the Tier 1 benefit-only values × 1.01 (claim-handling cost), and the percentage sensitivities are amplified up to 2.17× by the smaller denominator.

---

## 2. RUN-V — run-time measurement with replicated policy counts

### 2.1 Design

- A cell selects its policies with `WHERE PROD_CD = Cell_CD` from TBL_MP and loops over them with `FMS.Dist.For` (B02/A01), so **the portfolio grows just by adding TBL_MP rows**. The rate/benefit/discount DBs are the unchanged Tier 1 `fms_input/BELDemo_*.db`.
- The cohort-diagonal rates are pre-baked per product, so **AGE stays fixed at the product's issue age**. Only CTR_POLNO (`VP{seq}_{SCN}`) and JOIN_AMT (0.5–3 million yen, 5 bands) vary per policy. The mix is reproducible via a seeded RNG (age 20/30/30/20%, M/F 55/45%).
- Benefits are exactly linear in JOIN_AMT, so the expected PV per policy = Tier 1 mirror unit PV × JOIN_AMT / 1,000,000 — the verification is exact and needs no new numerical computation.

### 2.2 Runs and settings

| RUN | DB_MP | Policies per scenario | TBL_MP rows | Note |
|---|---|---|---|---|
| **RUN-V1K** | `fms_input_volume/BELDemoV_MP_1000.db` | 1,000 | 6,000 | all 24 cells in one run |
| **RUN-V10K** | `BELDemoV_MP_10000.db` | 10,000 | 60,000 | ditto |
| **RUN-V100K** | `BELDemoV_MP_100000.db` (41 MB) | 100,000 | 600,000 | ditto; optional depending on your time budget |

- **Only the DB_MP path changes** (Input/Assump/Scn stay on the Tier 1 `fms_input/BELDemo_*.db`). Master_Name `BELDEMOV` recommended. Test_Opt='N'.
- **S02 must be OFF** (monthly output × policy count would blow up). S03 only (about 600k rows for RUN-V100K — please compress the CSV, or keep the output SQLite as is).
- Measurements (C-2): total time per run, first with **TotNo_Core = 1** for all three sizes (linearity in policy count). If capacity allows: ① per-scenario times for one size (Cell_List restricted to the 4 products of one scenario), ② a rerun with TotNo_Core > 1 (scaling of the per-MP distribution). Please record machine spec, core count and measurement date alongside.
- First-setup checks: DB_CACHE capacity at up to ~34k policies per cell (RUN-V100K), S03 bulk-write throughput, and whether the measured time includes DB read/write (record the breakdown if available).

### 2.3 Acceptance criteria

| # | Criterion | Content | Pass/fail |
|---|---|---|---|
| **V3-①** | Per-policy reconciliation | FMS `Net_CF` vs the linearity-based expected PV (`scripts/verify_v3_volume_pv.py`) within ±0.01% for every policy | pass/fail |
| **V3-②** | Aggregate reconciliation | per-cell and per-scenario totals within ±0.001% of the expected totals | reported |
| **C-2** | Timing | the three sizes → linearity in policy count. Append to `docs/bel_demo_effort_log.md` | record |

For reference (expected total BEL, pre-computed): RUN-V100K BASE 5.14 billion yen / ICS_C 6.58 billion yen.

---

## 3. Deliverables (summary)

1. Case E: the S03 output of each run (CTR_POLNO column + `PV_Income_B / PV_Outgo_B / PV_Outgo_M / Net_CF`, unrounded, at least 7 significant digits). For RUN-EA1 also the S02.
2. RUN-V: the S03 output per size (compressed is fine) and the run times + environment (CPU / memory / B-FMS version / cores / measurement date).
3. Confirmation of the model state: the only change is the Erase PV fix ([BELDEMO], 1 line).

### Reconciliation commands (we can also run these on our side)

```bash
cd fms_booster
python3 scripts/verify_v2b_fms_pv.py --fms-csv <S03 CSV of RUN_EA1> --fms-csv <RUN_EB1 …> ...
python3 scripts/verify_v3_volume_pv.py --size 100000 --fms-csv <S03 CSV of RUN_V100K>
```
