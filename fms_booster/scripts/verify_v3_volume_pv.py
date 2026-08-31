#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V3 — ボリューム Run(RUN-V)の突合。線形性による厳密期待値。

【原理】
    IXP の給付現価は JOIN_AMT に厳密に線形(C02: benefit = JOIN_AMT × BNFT_RT、
    他に金額依存項なし。保険料・事業費は 0)。よって各契約の期待 PV は
        期待 PV = Tier 1 ミラー単位 PV(同一セル・同性別、JOIN_AMT=100 万円)
                  × JOIN_AMT / 1,000,000
    で厳密に決まり、ボリューム Run の検証に新しい数値計算は不要。

【受入基準(Tier 2 ドラフト §10)】
    V3-①: 全契約で FMS Net_CF vs 期待 PV が ±0.01%(Tier 1 実測は 2×10⁻⁵% —
           余裕は CSV 出力の丸め対策)。
    V3-②: シナリオ別・全体の集計 PV が期待合計と ±0.001% で一致(報告値)。
    C-2 : 処理時間・コア数・件数を bel_demo_effort_log.md に記録(手動)。

【使い方】
    事前モード: python3 verify_v3_volume_pv.py --size 10000
        → fms_expected_volume_10000.csv(セル別・シナリオ別の期待集計)
    突合モード: python3 verify_v3_volume_pv.py --size 10000 --fms-csv <S03 出力>...
        → verify_v3_volume_pv_10000.csv(V3-①② 判定付き。セル別集計のみ保存)
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import pandas as pd

# パス定義のみ作業リポジトリ版(ScaleBB/Research/scripts/bel_demo/)から
# fms_booster/ パッケージ配置に変更。ロジックは同一。
PKG_ROOT = Path(__file__).resolve().parents[1]
FMS_DIR = PKG_ROOT / "fms_input"
VOL_DIR = PKG_ROOT / "fms_input_volume"
OUT_DIR = PKG_ROOT / "output"

TOL_POLICY = 1e-4      # V3-①: ±0.01%
TOL_AGG = 1e-5         # V3-②: ±0.001%


def load_expected(size: int) -> pd.DataFrame:
    """契約別期待 PV = Tier 1 単位 PV × JOIN_AMT/1e6(厳密線形)。"""
    unit = pd.read_csv(FMS_DIR / "fms_expected_pv.csv")
    unit["GNDR_NUM"] = unit["GNDR_CD"].map({"M": "1", "F": "2"})
    unit_pv = unit.set_index(["PROD_CD", "GNDR_NUM"])["PV_MIRROR"]

    with sqlite3.connect(VOL_DIR / f"BELDemoV_MP_{size}.db") as con:
        mp = pd.read_sql(
            "SELECT CTR_POLNO, PROD_CD, GNDR_CD, JOIN_AMT FROM TBL_MP", con)
    mp["PV_EXPECTED"] = (mp.set_index(["PROD_CD", "GNDR_CD"]).index.map(unit_pv)
                         * mp["JOIN_AMT"] / 1_000_000).to_numpy()
    assert not mp["PV_EXPECTED"].isna().any(), "単位 PV の対応漏れ"
    # CTR_POLNO = 'VP000001_{SCN}' 形式: 先頭 9 文字("VPxxxxxx_")以降がシナリオ
    mp["SCN_CD"] = mp["CTR_POLNO"].str[9:]
    return mp


def aggregate(df: pd.DataFrame, col: str) -> pd.DataFrame:
    g = (df.groupby(["SCN_CD", "PROD_CD"])
         .agg(N_POL=("CTR_POLNO", "size"), **{f"{col}_SUM": (col, "sum")})
         .reset_index())
    return g


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, required=True)
    ap.add_argument("--fms-csv", action="append", default=[],
                    help="FMS S03 出力(*_PV_ByPol.csv)。複数指定可")
    ap.add_argument("--pv-col", default="Net_CF")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    mp = load_expected(args.size)

    if not args.fms_csv:
        agg = aggregate(mp, "PV_EXPECTED")
        agg.to_csv(VOL_DIR / f"fms_expected_volume_{args.size}.csv", index=False)
        tot = mp.groupby("SCN_CD")["PV_EXPECTED"].sum()
        print(f"事前モード: 期待集計を生成({args.size:,} 件 × 6 シナリオ)")
        for scn, v in tot.items():
            print(f"  {scn}: 期待合計 PV {v:,.0f} 円")
        return 0

    fms = pd.concat([pd.read_csv(p) for p in args.fms_csv], ignore_index=True)
    fms = fms.rename(columns={args.pv_col: "PV_FMS"})[["CTR_POLNO", "PV_FMS"]]
    df = pd.merge(mp, fms, on="CTR_POLNO", how="left", validate="1:1")
    missing = int(df["PV_FMS"].isna().sum())
    d = df.dropna(subset=["PV_FMS"]).copy()
    d["REL_DIFF"] = d["PV_FMS"] / d["PV_EXPECTED"] - 1
    max_rel = d["REL_DIFF"].abs().max()
    ok1 = missing == 0 and max_rel <= TOL_POLICY

    agg = pd.merge(aggregate(d, "PV_EXPECTED"), aggregate(d, "PV_FMS")
                   .drop(columns="N_POL"), on=["SCN_CD", "PROD_CD"])
    agg["AGG_REL_DIFF"] = agg["PV_FMS_SUM"] / agg["PV_EXPECTED_SUM"] - 1
    ok2 = agg["AGG_REL_DIFF"].abs().max() <= TOL_AGG
    agg.to_csv(OUT_DIR / f"verify_v3_volume_pv_{args.size}.csv", index=False)

    print(f"突合モード: FMS 出力 {len(d):,}/{len(df):,} 契約(欠落 {missing:,})")
    print(f"V3-① 契約別 FMS vs 期待 PV: 最大乖離 {100 * max_rel:.5f}% "
          f"(基準 ±{100 * TOL_POLICY}%) → {'合格' if ok1 else '不合格'}")
    print(f"V3-② 集計(セル別): 最大乖離 {100 * agg['AGG_REL_DIFF'].abs().max():.6f}%"
          f"(基準 ±{100 * TOL_AGG}%) → {'合格' if ok2 else '不合格'}")
    print("総合判定:", "合格" if ok1 and ok2 else
          f"不合格(verify_v3_volume_pv_{args.size}.csv 参照)")
    return 0 if ok1 and ok2 else 1


if __name__ == "__main__":
    sys.exit(main())
