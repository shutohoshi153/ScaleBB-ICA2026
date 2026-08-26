<!-- 前付け（著者・Abstract・Keywords）。表題ページ自体は pandoc の -M title / -M date が生成するため、本ファイルでは表題を繰り返さない。 -->

# Authors

Shuto Hoshi, Milliman

<!-- 著者名・所属は確定済（2026-08-05）。現時点で単著。
     共著者を加える場合は、ここへの並記・責任著者の明示・本文の単数形表記（the author）の
     見直し・公開リポジトリの CITATION.cff の更新をまとめて行うこと。
     なお提出テンプレートが連絡先（メールアドレス等）を求める場合は追記すること。 -->

# Abstract

The impact of the COVID-19 pandemic on morbidity rates extends beyond short-term effects, with long-term health consequences potentially varying by age at infection. However, traditional morbidity assumptions presume homogeneous age cohorts and cannot track the long-term, generation-specific impacts of events such as pandemics.

This study proposes an approach that reflects such long-term impacts while maintaining compatibility with existing systems. Scale BB, a mortality improvement framework, integrates "period effects" (impacts affecting a specific calendar year broadly, such as influenza outbreaks) and "cohort effects" (long-term influences on specific birth cohorts, such as smoking habits or advances in medical technology). Both morbidity and mortality rates are demographic indicators subject to period effects (healthcare reforms, epidemics) and cohort effects (lifestyle habits, access to medical technology). Based on this theoretical similarity, we extend Scale BB methodology from all-cause to cause-specific mortality (Scale BB-D), the first such extension within the improvement-scale family. Cause-specific mortality serves as a proxy for validating the methodology for incidence rates in medical insurance, and as the assumption itself for death benefits contingent on specific diseases. By adding adjustment coefficients to conventional static tables that blend historical experience with long-term improvement rates, the framework separates improvement trends, period shocks and cohort effects by cause of death within existing actuarial systems.

We validate Scale BB-D by a three-cutoff backtest on the Vital Statistics of Japan (1950–2024, 8 disease groups), a period that includes the pandemic shock. As a point forecast, it is worse in MAPE than the best simple baseline in all 24 disease × sex cells; measured by direction of change, however, its directional accuracy for the six main diseases reaches 77.7–95.0%, far above the baselines. The framework thus does not sharpen short-term point forecasts, but reliably captures the direction of long-term trends through a pandemic shock. As a supplementary check of practical usefulness, we show that this validated direction lets the improvement-rate output generate level, trend and catastrophe scenarios consistently, as required under economic-value-based valuation (ICS, IFRS 17, ESR); a BEL sensitivity demonstration shows a marked age gradient in the trend shock (+31–32% at entry age 30 versus +10–11% at entry age 60) that static tables with uniform factors cannot express. The value of Scale BB-D thus lies not in point prediction but in direction-validated trend scenarios; we provide disease-specific calibration and implementation guidelines.

<!-- Abstract replaced 2026-08-17 with CoAuthor_Share_20260711/01_paper/abstract_draft_v3_en.md (383 words; "Pandemic Risk Modeling" framing, economic-value-based valuation as supplementary check). Title changed the same day to: Capturing Long-Term Disease Trends through a Pandemic Shock: A Cause-Specific Extension of Scale BB Validated by Directional Accuracy -->

Keywords: pandemic shock; cause-specific mortality; mortality improvement scale; Scale BB; Age-Period-Cohort model; backtest; directional accuracy; trend scenarios; economic-value-based valuation

---
