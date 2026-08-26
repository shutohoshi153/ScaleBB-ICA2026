# 参考文献 (References)

<!-- 引用検証の完了記録（2026-08-05）
     README「未対応」1 の原典確認を実施し、*[TO BE VERIFIED]* マーカーをすべて解消した。
     対応内容:
       - Alai et al. (2015) / Arnold & Sherris (2013): 書誌・主張内容とも確認済、マーカー除去のみ。
       - Bergeron-Boucher et al. (2017) → Kjærgaard et al. (2019) に差し替え（§2.2 本文も修正）。
       - AAA: 年金債務測定の文脈であることを §1.1 本文と本エントリの両方に明記。
       - CMI: 最新版 CMI_2025 / Working Paper 211（2026 年 3 月公表）で確定。
       - イールドカーブ作成ツール: 正式名称・URL・版を確定。openpyxl で実ファイルを検査し、
         基準日が「2026年3月末」であること、観測年限が 1–10/15/20/30 年の 13 点で
         あることを確認済み（§8.1 の記述と一致）。ツールは基準日ごとに差し替えられるが
         掲載ページの URL は共通のため、「2026年 3 月 23 日公表」という説明だけを取り下げた。
       - Vital Statistics / e-Stat: 利用規約 URL を明記（商用利用可・出典表示必須）。
         アクセス日は 2026 年 3 月で確定（著者確認済・記載済）。
       - GBD: 特定ラウンドに依存しない論旨のため、IHME プロジェクトへの一般参照に変更。
       - OECD (2023): 書誌自体は実在確認済みだが、§1.1 が帰属させていた具体的主張を
         原典で特定できなかったため、§1.1 を帰属なしの一般論に書き直し、本エントリを削除した。
         将来 PDF 本文で該当箇所（章・節）を特定できれば、帰属付きで復活させる価値がある:
         OECD (2023), Mortality and the Provision of Retirement Income, OECD Publishing, Paris,
         DOI 10.1787/a10a6c09-en. -->

Alai, D. H., Arnold, S., and Sherris, M. (2015). Modelling cause-of-death mortality and the impact of cause-elimination. *Annals of Actuarial Science*, 9(1), 167–186. DOI 10.1017/S174849951400027X.

American Academy of Actuaries, Pension Committee (2023). *Selecting and Documenting Mortality Assumptions for Measuring Pension Obligations*. Practice note, revised January 2023.(§1.1 で引用。本実務ノートは年金債務測定を対象とするものであり、第三分野保険を対象としない点は本文に明記した。)

Arnold, S., and Sherris, M. (2013). Forecasting mortality trends allowing for cause-of-death mortality dependence. *North American Actuarial Journal*, 17(4), 273–282.

Cairns, A. J. G., Blake, D., and Dowd, K. (2006). A two-factor model for stochastic mortality with parameter uncertainty: Theory and calibration. *Journal of Risk and Insurance*, 73(4), 687–718.

Clayton, D., and Schifflers, E. (1987). Models for temporal variation in cancer rates. I: Age–period and age–cohort models; II: Age–period–cohort models. *Statistics in Medicine*, 6(4), 449–467 and 469–481.

Continuous Mortality Investigation (2026). *CMI Mortality Projections Model: CMI_2025*. CMI Working Paper 211, Institute and Faculty of Actuaries, March 2026.(イングランド・ウェールズの 2025 年 12 月 31 日までの人口死亡データでキャリブレーション。)

Currie, I. D., Durban, M., and Eilers, P. H. C. (2004). Smoothing and forecasting mortality rates. *Statistical Modelling*, 4(4), 279–298.

European Parliament and Council (2009). Directive 2009/138/EC on the taking-up and pursuit of the business of Insurance and Reinsurance (Solvency II).

金融庁 (2025). 保険業法施行規則第八十六条及び第八十七条等の規定に基づき保険金等の支払能力に相当する額及び通常の予測を超える危険に相当する額の計算方法等を定める件(令和 7 年金融庁告示第 74 号、2025 年 7 月 23 日公布)。https://www.fsa.go.jp/news/r7/hoken/20250723/20250723.html

金融庁 (2026). 前掲告示の一部を改正する件(令和 8 年金融庁告示第 6 号、2026 年 3 月 23 日公布・2026 年 3 月 31 日適用)。https://www.fsa.go.jp/news/r7/hoken/20260323/20260323.html — 改正は誤字・体裁の形式修正のみであり、本論文 §7–§8 が引用する条文に影響しない。

金融庁 (2026). 経済価値ベースのソルベンシー規制に関する Q&A(令和 8 年 3 月版。初版 2025 年 7 月 23 日、2026 年 3 月 23 日改訂)。https://www.fsa.go.jp/policy/economic_value-based_solvency/11.pdf — §2.3(第 12 条 Q7・Q8・Q6⑥: 現在推計への将来トレンドの反映と、それに付随する客観性・感応度分析の要件)、§3.3(第 12 条 Q4・第 72 条 Q3: 一時的要因により発生したデータの除外。COVID-19 が例示されている)、§7.2・§8.1(第 56 条 Q1・第 60 条 Q1: 所定の生命保険ストレスの適用方法。第 59 条 Q1: 罹患・障害リスクの商品区分。第 105 条 Q1: 円の UFR 3.8% とそこに織り込まれる期待インフレ率 2.0%)、§9(第 12 条 Q6・Q11 および期中報告に関する Q&A: 専門家判断の文書化、現在推計と実績の比較、データ締め日の許容)で引用。

金融庁 (2026). 経済価値ベースのソルベンシー規制におけるイールド・カーブ作成ツール(2026 年 3 月 31 日基準日版。ワークブックの基準日表記は「2026年3月末」)。ツールは金融庁の経済価値ベースのソルベンシー規制ポータルからリンクされる掲載ページで配布され、基準日ごとに差し替えられる: https://www.fsa.go.jp/policy/economic_value-based_solvency/20260323/20260323.html — §8.1 で用いた割引率カーブのパラメータの出典。

Holford, T. R. (1983). The estimation of age, period and cohort effects for vital rates. *Biometrics*, 39(2), 311–324.

Hoshi, S. (2026). *Scale BB-D — supplementary material and reproduction package*. GitHub リポジトリ。https://github.com/shutohoshi153/scale-bb-d — 本論文全体で引用する再現パッケージ(§4.5)。ソースコードは MIT License、図は CC BY 4.0。

Institute for Health Metrics and Evaluation (IHME). *Global Burden of Disease (GBD) Study*. University of Washington. https://www.healthdata.org/research-analysis/gbd — §2.2 で GBD プロジェクトへの一般参照として引用。同所の論旨は特定の GBD ラウンドに依存しない。

International Accounting Standards Board (2017). *IFRS 17 Insurance Contracts*. IASB, effective 2023.

International Association of Insurance Supervisors (2024). *Insurance Capital Standard (ICS)*. IAIS, adopted December 2024.

Kjærgaard, S., Ergemen, Y. E., Kallestrup-Lamb, M., Oeppen, J., and Lindahl-Jacobsen, R. (2019). Forecasting causes of death by using compositional data analysis: The case of cancer deaths. *Journal of the Royal Statistical Society Series C: Applied Statistics*, 68(5), 1351–1370. DOI 10.1111/rssc.12357.

Lee, R. D., and Carter, L. R. (1992). Modeling and forecasting U.S. mortality. *Journal of the American Statistical Association*, 87(419), 659–671.

厚生労働省. 人口動態統計、5-15 表(死因年次推移分類 × 性 × 年齢階級別にみた死亡数・死亡率(人口 10 万対))。e-Stat ポータル(https://www.e-stat.go.jp/)経由で取得、2026 年 3 月アクセス。利用規約: https://www.e-stat.go.jp/terms-of-use(出典を明記すれば商用目的を含め自由に利用・複製・改変可能。編集・加工した場合は、その旨と責任主体の明記が必要)。

Renshaw, A. E., and Haberman, S. (2006). A cohort-based extension to the Lee–Carter model for mortality reduction factors. *Insurance: Mathematics and Economics*, 38(3), 556–570.

Society of Actuaries (2012). *Mortality Improvement Scale BB Report*. SOA.

Society of Actuaries (2014). *Mortality Improvement Scale MP-2014 Report*. SOA.

Wilmoth, J. R. (1995). Are mortality projections always more pessimistic when disaggregated by cause of death? *Mathematical Population Studies*, 5(4), 293–319.
