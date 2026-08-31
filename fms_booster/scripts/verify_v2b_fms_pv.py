#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2b — Tier 2 ケース E(保険料・事業費込み)の FMS 突合 + 月次規約ミラー。

【受入基準(Tier 2 検討ドラフト §4)】
    V2b-①(パイプライン検証・主基準): FMS 出力の PV_Income_B / PV_Outgo_B /
        PV_Outgo_M を本スクリプトの月次ミラーと**成分別に** ±1% で突合
        (Net_CF は収支相殺で分母が痩せるため、成分別を合否基準とする)。
    V2b-③(感応度構造の保持): ΔBEL%(Net_CF の BASE 比)が FMS とミラーで
        全セル ±0.5pp 以内。保険料はロックインで全シナリオ共通のため、
        ΔBEL(絶対額)は Tier 1(給付のみ)と一致し、% は分母縮小で増幅される。
    S-inv2: PV_Income_M = PV_Income_E = PV_Outgo_E = 0(月払・月初収納、
        期末フローなし)。解約は Tier 1 と同じく Lives 合算(TBL_LAPSE=0)で
        Surr_Val = 0 のまま。

【ミラーの再現規約(IXP_Prot C02/C03/C04 に一致)】
    - 保険料: PAYCYC_CD='12' → 毎月初、prem_inc = PREM × b(th)(th ≤ 払込期間)
    - 手数料: prem_inc × COMM_RT(min(th,25))(th ≤ 払込期間)
    - 新契約費: 初月 b×ACQ_POL + 初 24 ヶ月 prem_inc×ACQ_PREM(th)
    - 維持費: b×MNT_POL/12 + prem_inc×MNT_PREM(期始)、claim×MNT_claim(期央)
    - 現価: 期始フローは v^0、期央フローは v^(1/2)、後退再帰(C04)
    - 入力はすべて fms_input_tier2e/ の SQLite から読む(FMS が読むものを検証)

【内部整合チェック(実行時に必ず判定)】
    給付のみの現価(事業費・保険料を除く)が Tier 1 の fms_expected_pv.csv の
    PV_MIRROR と一致すること(率・脱退・割引が Tier 1 と同一である証明)。

【使い方】
    事前モード: python3 verify_v2b_fms_pv.py
        → fms_expected_pv_tier2e.csv(成分別ミラー PV・感応度・ロード消化率)
    突合モード: python3 verify_v2b_fms_pv.py --fms-csv <S03 出力 CSV> [...]
        → verify_v2b_fms_pv.csv(V2b-①③・S-inv2 の判定付き突合表)
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# パス定義のみ作業リポジトリ版(ScaleBB/Research/scripts/bel_demo/)から
# fms_booster/ パッケージ配置に変更。ロジックは同一。
PKG_ROOT = Path(__file__).resolve().parents[1]
FMS_E_DIR = PKG_ROOT / "fms_input_tier2e"
FMS_T1_DIR = PKG_ROOT / "fms_input"
OUT_DIR = PKG_ROOT / "output"

TOL_V2B1 = 0.01      # V2b-①: 成分別 FMS vs ミラー ±1%
TOL_V2B3 = 0.5       # V2b-③: 感応度 ΔBEL%(BASE 比)の乖離 ±0.5pp
COMPONENTS = ["PV_Income_B", "PV_Outgo_B", "PV_Outgo_M"]


def load_inputs():
    with sqlite3.connect(FMS_E_DIR / "BELDemoE_Input.db") as con:
        rskrt = pd.read_sql("SELECT * FROM TBL_RSKRT", con).set_index(
            ["RSK_RT_CD", "GNDR_CD"])
        bnft = pd.read_sql("SELECT * FROM TBL_BNFT", con)
    with sqlite3.connect(FMS_E_DIR / "BELDemoE_MP.db") as con:
        mp = pd.read_sql("SELECT * FROM TBL_MP", con)
    with sqlite3.connect(FMS_E_DIR / "BELDemoE_Scn.db") as con:
        dc = pd.read_sql("SELECT PRD, DC_RT FROM TBL_DC_RT WHERE SCN_NO='1' "
                         "ORDER BY PRD", con)
    with sqlite3.connect(FMS_E_DIR / "BELDemoE_Assump.db") as con:
        acq = pd.read_sql("SELECT * FROM TBL_ACQ", con).iloc[0]
        mnt = pd.read_sql("SELECT * FROM TBL_MNT", con).iloc[0]
        comm = pd.read_sql("SELECT * FROM TBL_COMM", con).iloc[0]
        lapse = pd.read_sql("SELECT * FROM TBL_LAPSE", con)
    assert (lapse.filter(like="ASSM_RT").to_numpy() == 0).all(), \
        "ケース E は TBL_LAPSE=0 を前提(解約は Lives 合算)"
    v_mon = (1.0 + dc["DC_RT"].to_numpy()) ** (-1.0 / 12.0)
    exp = {"acq_pol": float(acq["ACQ_POL"]),
           "acq_prem": np.array([acq[f"ACQ_PREM{i}"] for i in range(1, 26)]),
           "mnt_pol": float(mnt["MNT_POL"]),
           "mnt_prem": float(mnt["MNT_PREM"]),
           "mnt_claim": float(mnt["MNT_claim"]),
           "comm": np.array([comm[f"COMM_RT{i}"] for i in range(1, 26)])}
    return rskrt, bnft, mp, v_mon, exp


def mirror_pv_e(mp_row: pd.Series, bnft: pd.DataFrame, rskrt: pd.DataFrame,
                v_mon: np.ndarray, exp: dict) -> dict[str, float]:
    """IXP_Prot C02/C03/C04 を 1 MP について成分別に鏡写しに再計算する。"""
    prod = bnft[bnft["PROD_CD"] == mp_row["PROD_CD"]]
    g = int(mp_row["GNDR_CD"])
    x0, term_y = int(mp_row["AGE"]), int(mp_row["INSTRM_YYCNT"])
    n_mon = term_y * 12
    pay_prd_m = int(mp_row["PAYPR_YYCNT"]) * 12
    cycle = 12 // int(mp_row["PAYCYC_CD"])          # '12' → 1(毎月)
    prem_unit = float(mp_row["PREM"])
    sa = float(mp_row["JOIN_AMT"])

    def annual_rates(rsk_rt_cd: str) -> np.ndarray:
        row = rskrt.loc[(rsk_rt_cd, g)]
        return np.array([row[f"RSK_RT{x0 + t}"] for t in range(term_y)])

    liv_cd = prod.loc[prod["CRIT_INFO_NO"] == 11, "Q_LX_CALC_CD"].iloc[0]
    q_liv_m = 1.0 - (1.0 - annual_rates(liv_cd)) ** (1.0 / 12.0)
    q1 = prod[prod["CRIT_INFO_NO"] == 1].set_index("SRNO")["Q_LX_CALC_CD"]
    bens = []
    for _, ben in prod[prod["CRIT_INFO_NO"] == 21].iterrows():
        q_yr = annual_rates(q1.loc[int(ben["CX_CALC_MTD"][1:])])
        bens.append((1.0 - (1.0 - q_yr) ** (1.0 / 12.0), float(ben["BNFT_RT"])))

    income_b = np.zeros(n_mon + 1)
    outgo_b = np.zeros(n_mon + 1)
    outgo_m = np.zeros(n_mon + 1)
    claims_m = np.zeros(n_mon + 1)      # 給付のみ(Tier 1 との整合チェック用)
    b = 1.0
    for th in range(1, n_mon + 1):
        t = (th - 1) // 12
        claim = sum(b * q_m[t] * sa * rt for q_m, rt in bens)
        pay_yn = 1.0 if th <= pay_prd_m and (th - 1) % cycle == 0 else 0.0
        prem_inc = prem_unit * pay_yn * b
        commission = prem_inc * exp["comm"][min(th, 25) - 1] \
            if th <= pay_prd_m else 0.0
        acq = (b * exp["acq_pol"] if th == 1 else 0.0) \
            + (prem_inc * exp["acq_prem"][th - 1] if th <= 24 else 0.0)
        mnt_b = b * exp["mnt_pol"] / 12.0 + prem_inc * exp["mnt_prem"]
        income_b[th] = prem_inc
        outgo_b[th] = commission + acq + mnt_b
        outgo_m[th] = claim + claim * exp["mnt_claim"]
        claims_m[th] = claim
        b *= 1.0 - q_liv_m[t]

    pv_inc_b = pv_out_b = pv_out_m = pv_claims = 0.0
    for prj_m in range(n_mon - 1, -1, -1):
        v = v_mon[prj_m]
        v_h = np.sqrt(v)
        pv_inc_b = pv_inc_b * v + income_b[prj_m + 1]
        pv_out_b = pv_out_b * v + outgo_b[prj_m + 1]
        pv_out_m = pv_out_m * v + outgo_m[prj_m + 1] * v_h
        pv_claims = pv_claims * v + claims_m[prj_m + 1] * v_h
    return {"PV_Income_B": pv_inc_b, "PV_Outgo_B": pv_out_b,
            "PV_Outgo_M": pv_out_m, "Net_CF": pv_out_b + pv_out_m - pv_inc_b,
            "PV_CLAIMS_ONLY": pv_claims}


def build_expected() -> pd.DataFrame:
    rskrt, bnft, mp, v_mon, exp = load_inputs()
    case_map = pd.read_csv(FMS_E_DIR / "fms_run_case_map.csv")
    rows = []
    for _, m in mp.iterrows():
        r = mirror_pv_e(m, bnft, rskrt, v_mon, exp)
        rows.append({"CTR_POLNO": m["CTR_POLNO"], "PREM_MONTHLY": m["PREM"],
                     **{f"{k}_MIRROR": v for k, v in r.items()}})
    df = pd.merge(case_map, pd.DataFrame(rows), on="CTR_POLNO")

    # 内部整合: 給付のみ現価 = Tier 1 ミラー PV(率・脱退・割引の同一性証明)
    t1 = pd.read_csv(FMS_T1_DIR / "fms_expected_pv.csv")[["CTR_POLNO", "PV_MIRROR"]]
    chk = pd.merge(df, t1, on="CTR_POLNO")
    rel = (chk["PV_CLAIMS_ONLY_MIRROR"] / chk["PV_MIRROR"] - 1).abs().max()
    assert rel < 1e-9, f"給付のみ現価が Tier 1 ミラーと不一致(最大相対差 {rel:.2e})"

    # ロード消化率: 事業費・手数料現価 / 保険料現価(付加保険料率 25% との対比)
    df["EXP_PV_RATIO_PCT"] = 100 * df["PV_Outgo_B_MIRROR"] / df["PV_Income_B_MIRROR"]
    return df


def sensitivity(df: pd.DataFrame, col: str) -> pd.DataFrame:
    wide = df.pivot_table(index="MP_ID", columns="SCN_CD", values=col)
    return 100 * (wide.div(wide["BASE"], axis=0) - 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fms-csv", action="append", default=[],
                    help="FMS S03 出力(*_PV_ByPol.csv)。複数指定可")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = build_expected()

    if not args.fms_csv:
        # --- 事前モード ----------------------------------------------------
        df.to_csv(FMS_E_DIR / "fms_expected_pv_tier2e.csv", index=False)
        print(f"事前モード: fms_expected_pv_tier2e.csv を生成({len(df)} セル)")
        print("  内部整合(給付のみ現価 = Tier 1 ミラー): 合格")
        r = df["EXP_PV_RATIO_PCT"]
        print(f"  事業費・手数料現価 / 保険料現価: {r.min():.1f}% 〜 {r.max():.1f}%"
              f"(付加保険料率 25% との対比)")
        s_net = sensitivity(df, "Net_CF_MIRROR")
        s_clm = sensitivity(df, "PV_CLAIMS_ONLY_MIRROR")
        base = df[df["SCN_CD"] == "BASE"]
        print(f"  BASE の Net BEL: {base['Net_CF_MIRROR'].min():,.0f} 〜 "
              f"{base['Net_CF_MIRROR'].max():,.0f} 円")
        print("  感応度 ΔBEL%(BASE 比、Net)最大増幅: "
              f"{(s_net.abs() / s_clm.abs()).replace([np.inf], np.nan).max().max():.2f} 倍"
              "(給付のみ比)")
        return 0

    # --- 突合モード --------------------------------------------------------
    fms = pd.concat([pd.read_csv(p) for p in args.fms_csv], ignore_index=True)
    keep = ["CTR_POLNO", "Net_CF", "PV_Income_M", "PV_Income_E", "PV_Outgo_E"] \
        + COMPONENTS
    fms = fms[[c for c in keep if c in fms.columns]].rename(
        columns={c: f"{c}_FMS" for c in keep if c != "CTR_POLNO"})
    if fms["CTR_POLNO"].duplicated().any():
        print("警告: FMS 出力に CTR_POLNO 重複あり")
    df = pd.merge(df, fms, on="CTR_POLNO", how="left")
    missing = df[f"{COMPONENTS[0]}_FMS"].isna()

    ok_all = not missing.any()
    for c in COMPONENTS:
        df[f"{c}_DIFF_PCT"] = 100 * (df[f"{c}_FMS"] / df[f"{c}_MIRROR"] - 1)
        df[f"{c}_PASS"] = df[f"{c}_DIFF_PCT"].abs() <= 100 * TOL_V2B1
        ok_all &= bool(df[f"{c}_PASS"].all())
        print(f"V2b-① {c}: 最大乖離 {df[f'{c}_DIFF_PCT'].abs().max():.4f}% "
              f"(基準 ±{100 * TOL_V2B1:.0f}%)、合格 {df[f'{c}_PASS'].sum()}"
              f"/{len(df)}")

    # S-inv2: 期中・期末フローの不在
    inv_cols = [c for c in ["PV_Income_M_FMS", "PV_Income_E_FMS", "PV_Outgo_E_FMS"]
                if c in df.columns]
    if inv_cols:
        inv_max = df[inv_cols].abs().max().max()
        inv_ok = inv_max < 1e-6
        ok_all &= inv_ok
        print(f"S-inv2 PV_Income_M/E・PV_Outgo_E = 0: 最大絶対値 {inv_max:.2e} "
              f"({'合格' if inv_ok else '不合格'})")

    s_f = sensitivity(df.dropna(subset=["Net_CF_FMS"]), "Net_CF_FMS")
    s_m = sensitivity(df, "Net_CF_MIRROR")
    sens_diff = (s_f - s_m).abs()
    if not s_f.empty:
        ok_all &= bool(sens_diff.max().max() <= TOL_V2B3)
        print(f"V2b-③ 感応度乖離(Net、FMS vs ミラー): 最大 "
              f"{sens_diff.max().max():.3f}pp(基準 ±{TOL_V2B3}pp)")

    df.to_csv(OUT_DIR / "verify_v2b_fms_pv.csv", index=False)
    print(f"突合モード: FMS 出力 {(~missing).sum()}/{len(df)} セル"
          f"(欠落 {missing.sum()})")
    print("総合判定:", "合格" if ok_all else "不合格(verify_v2b_fms_pv.csv 参照)")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
