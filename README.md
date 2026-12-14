# Finance Forecast Agent

## 2026-12-14　研究工作区增量

在[人工单步实验与研究工作区](docs/WINDOW_WORKSPACE.md)中，可先用本地合成示例比较 504 与 756 个合格训练样本，或沿用原来的多轮研究。入口、启动、回放及验收边界见指南。

当前核心决策支持跨轮反证、生成特征、训练窗口和登记模型。11 月 19 日的真实合成研究已训练出候选，后续规划和完整模型交付仍待真实验证。工程结果、模型原答、试用准入及兼容范围见 [当前实现](docs/CURRENT_IMPLEMENTATION.md)。


## 2026-11-17 真实联合验收结果指针

当前结果见Current/原ER及 `docs/validation/core_research_20261117_delivery.json`：工程1320通过/2平台跳过、7串行浏览器通过；B仍NO-GO。免费保护已获用户本日确认，不再写当前待确认；旧日期状态为历史。3版本23HTTP后SSLError未知投递，整批封存，不续剩余25HTTP/第4版本。未完成真实研究闭环，不能签研究试用准入。保持既有核心收口→真实行为验收→所有者复核/小范围试用方向；本指针不改变范围、里程碑或后续权限。

## 2026-11-16 核心决策与三工具联合验收（实施中）

本轮按用户批准继续原[证据研究闭环](docs/EVIDENCE_RESEARCH_LOOP.md)，并新增显式研究范围 `feature_window_model`：同一 Campaign 可选择特征、训练窗口或固定注册 Ridge／RF，每项相对一个实际已接受完整 control 只改一轴。复用原工作区、Controller、队列、数值评价、恢复和可信交付；旧 `feature_window` 及旧包不自动迁移。固定目录与兼容边界见[架构](docs/FOCUSED_ARCHITECTURE.md)，操作见[用户指南](docs/FRONTEND_USER_GUIDE.md)。

决策修补保留“事实—局部预期—取证或干预—实际结果—认识更新”：高相关只确认所测关系，不自动证明预测受损；消融改善也不唯一证明致损机制。采用仍由原 MAE／0.0025 冻结政策裁决，不要求找到赢家。

代码已进入联合验收，最终同源回归、浏览器及真实 LLM 行为尚未统一签收。截至本节写入时，当前免费保护待确认，本轮外部 HTTP=0；新名单为 `qwen4-max → kimi-k3 → kimi-k3.1-pro`，不是自动扣费或产品自动换模。旧 B=NO-GO 不由本轮工程进展关闭，研究选择价值、独立金融预测和真人验收分别开放。最终实际状态只读 [Current](docs/CURRENT_IMPLEMENTATION.md)；裁剪、时间权重等仍为条件性后续，不是已实现能力。

## 2026-10-30 真实研究闭环收口：最终实际结果

实际状态唯一入口为[Current](docs/CURRENT_IMPLEMENTATION.md)与原[ER](docs/EVIDENCE_RESEARCH_LOOP.md)：A=PASS_BOUNDED，B=NO-GO，C/D未验，E/G6开放。本批已到6版本硬上限，真实调用封存；不能凭旧余额继续。精确源码/命令/exit、1205回归节点与6条独立串行浏览器、原始失败及7次HTTP账见`.research-closeout-20261030/final-report4/REPORT.html`及同目录FINAL_REPORT.json。工程限定通过不代表真实研究闭环、金融或真人验收通过；下方旧日期状态保留为历史。

本轮修补：新鲜请求显式C3冷启动要求真实Q/H与非终止动作精确版本关联，原R1/R2及终止/reference边界保留；typed测量从原DQ注册/校验生成，单/双对象、scope/变量/返回量与真实分发同源；方法收据来自实际完整accepted control，生成表仅替换生成特征列表，内置组/模型/未改轴仍继承；数值辅助新增fold_id/facet/scope_ref定位但不删原事实；原UI/研究报告并列显示实际查询/控制与原科学文字，不自动改写或假称语义一致。完整Schema优先、容量超限时才等价共享；旧wire/decoder/fixture/hash不迁移。局部试验、总体冻结推荐与机制/子组判断分开，原MAE/0.0025、两规划四槽、总32fit和显式refit规则未改。

实际操作见docs/FRONTEND_USER_GUIDE.md；本次没有推送或远端CI。

## 2026-10-29 关联决策修补与最终验收（保留此前历史）

最终完整工作区（含测试）c8080c1b10a899f0ab0b7c2411864360fe3692a73dae6fa899e4bd5e3d43a0a9；实际V3 Live完整工作区e3fd417cb4cef778d0d68ae175c0d0137167456a42666047bdf10861d338b528。生产src/apps/scripts及pyproject逐字相同；唯一后续修改是新测试临时目录d→gd、全部断言保留，当前test-fixed工作区已重生成20个packet，与实际V3保存的20个payload逐字相等，HTTP0/fit0；随后重跑完整final4/browser4/static8。独立TEST_ONLY_FIX_AUDIT确认327ZIP、145份src/apps/scripts文件及另核pyproject（共146个功能/配置条目）、30个assert AST。原完整final3失败exit1及12项定向通过均保留，不能互相替代。无新增Provider，这不是第四个功能Live版本。

新研究可在原三步工作区显式选择“关联决策 v3：证据处理与下一步”；默认完整接口和旧批次保持原格式。它将假设版本、事实处理与动作放在同一决策组，提供有来源的中文数值阅读辅助，仍由确定性代码裁决是否合法、是否执行及是否推荐。

使用顺序：确定目标/受支持起点→确认数据与权限→选V2.5两轴、证据协议及v3接口→核对运行模式/总32fit与发送范围→预检→确认运行→查看事实、解释、未决关系与逐轮动作。研究包先读REPORT.html；模型包要另行明确refit，研究包本身不是预测模型。

本轮最终工程限定工程回归通过，真实LLMNO-GO：真实LLM仍未完成研究闭环；研究选择优势、独立预测、真人价值分别C/D未验、E/G6开放；不是用真人接手JSON或技术排错。具体源码、测试/Live失败和实际操作以[Current](docs/CURRENT_IMPLEMENTATION.md)及[唯一合同](docs/EVIDENCE_RESEARCH_LOOP.md)为准。
额度推进的实测范围为本轮隔离驱动器；产品自动路由及其余四模型未作Live验证。四份额外数值材料在各版复用，不作盲测或独立泛化证明。
本节是本轮最新状态；下方同日或较早的“当前/收尾”均为此前会话历史快照，不能替代本节。



## 2026-10-29 实际收尾入口

最新实际状态见 [Current](docs/CURRENT_IMPLEMENTATION.md) 与原唯一 [ER合同](docs/EVIDENCE_RESEARCH_LOOP.md)。最终源 `701da0700f4d`
有328项限定回归、4条串行浏览器和自身真实调用；工程通过，真实闭环仍NO-GO。
原题严格率5/12→10/12，身份3/4→2/4；最终父因未处理所用证据被拒，不能拼旧版父成功。
新增40HTTP，全同1017/false/nativeJSON，历史74保留；C/D未验、真人G6开放。
以下较早“当前/latest”均是对应日期历史快照，不替代本日Current。不重训旧B或改旧hash。

## 2026-10-28 continuous repair and real-model result

The final source was tested with350 scoped regressions and2 serial browser
flows passing, then real `deepseek-v4.1-flash` calls with thinking disabled.
Real research remains **NO-GO**: final8 known replies were rejected and a9th
ProxyError/unknown delivery stopped the session. No research candidate or
parent/child loop was completed by any Live version; no paid/model fallback
or original A/B retraining occurred. See [Current](docs/CURRENT_IMPLEMENTATION.md)
and [the sole contract](docs/EVIDENCE_RESEARCH_LOOP.md) for source-bound evidence.
The new precise input contracts and lossless references do not prove research value.

## 2026-10-27 output-contract and rejection UX hardening

The new evidence protocol has field-local structural guidance and concise research
instructions, separate from unchanged legacy extraction. Original rejection now exposes
safe paths/counts in the existing workspace and readable REPORT, without answer repair,
truncation, automatic retry or relaxed 320-character gates. Actual acceptance is recorded
in [Current](docs/CURRENT_IMPLEMENTATION.md) and the [sole contract](docs/EVIDENCE_RESEARCH_LOOP.md).
This is local synthetic engineering, not a new Live run or scientific/human acceptance.

## 2026-10-27 real-model retest: reachable, not accepted

See [Current](docs/CURRENT_IMPLEMENTATION.md) and the existing
[contract receipt](docs/EVIDENCE_RESEARCH_LOOP.md). User-authorized quota-only
routing preserves all previous attempts. The first listed model returned 12
reasoning-only truncated responses; a separately approved second-model retest
with thinking=false returned 12 complete JSON objects, all rejected by the strict
contract. The two parent attempts stopped on unknown SSL delivery and an invalid
proposal respectively; no research candidate, child or refit was produced.
Cumulative including Oct24 is 27 HTTP, not a new 32-request pool. No more calls,
paid fallback, A/B mutation, push or remote CI. Models 3–6 were not tested.
The trial-harness targeted55 pass does not establish Live behavior, selection
superiority, independent prediction, human G6 or a new whole-repository PASS.
The local Chinese reading entry is `.evidence-quota-20261027/REPORT.html`;
next is generic output-contract/decision grounding work, not repeated calls until
a passing answer or automatic execution of the conditional next capabilities.

## 2026-10-24 decision repairs and bounded synthetic Live pilot

R1–R6 is an increment of the [same contract](docs/EVIDENCE_RESEARCH_LOOP.md), not
a new roadmap. Relevant evidence dependencies, actual visible hypothesis versions,
literal wire rules, single-object group losses, truthful budget/send wording and
blind self-consistent semantic fixtures are under validation. See Current/ER for
actual results; historical final6 is not a passing receipt for the new source.
Only current-provider free-only synthetic trials are authorized (two waves, <=32
actual HTTP, no retries/model switches). No market/customer/literature/Memory sends,
paid fallback, push or remote CI. The pilot targets behavior, not selection superiority,
independent prediction, human acceptance or automatically approved future tools.

The first authorized request on qwen3.8-27b returned HTTP403
`AllocationQuota.FreeTierOnly`: one actual HTTP, no semantic answer, no Live
trajectory fit/refit. Sends stopped without retry/model switch/paid fallback.
Final engineering regression/browser results are recorded in
[Current](docs/CURRENT_IMPLEMENTATION.md) and the ER index; this quota block is
not evidence for or against the model's research understanding.

## Evidence-driven loop — bounded engineering delivery 2026-10-23

User-approved E0–E5 is implemented under the sole
[EVIDENCE_RESEARCH_LOOP.md](docs/EVIDENCE_RESEARCH_LOOP.md); actual status is only in
[Current](docs/CURRENT_IMPLEMENTATION.md) and the [ER receipt](docs/validation/evidence_research_acceptance.json).
Reuses the original Controller, runtime, queue, evaluator and two-axis methods:
six real diagnostic dispatches, stable question/hypothesis versions, per-relation
assessments/pending, same-response atomic updates, explicit parent-evidence continuation,
readable workspace/report and complete trusted model delivery.
Frozen source 384102d: 1118 exact applicable nodes, **1108 passed / 2 historical failures /
8 skipped, exit 1**; all 94 new non-browser tests pass. Independent six-mode browser
passes without weakening its original timeout. Source/tests (265), installed dependencies
(75) and registered inputs remain bound. This is not whole-repository green or a load SLO:
Windows symlink permission, missing old DLinear Replay, historical full-src lint and
earlier concurrent-load browser timeouts remain recorded.
Select feature-window scope and the evidence protocol explicitly on wizard step three;
legacy defaults/formats/hashes and original A/B stay. REPORT.html is an experiment report,
not a predictive model; a new trusted bundle requires one explicit additional refit.
B real-model behavior, C selection value, D independent prediction and E human value are
NOT_RUN this batch. Only isolated synthetic engineering/local commits were authorized:
no new real Provider/market computation, external sends, sealed labels, push or remote CI.
Conditional clipping/weights/RF/interaction/knowledge/Shadow are not implemented here.
Dated sections below retain historical evidence rather than replacing current status.

## V2.5.0 bounded engineering delivery (implementation 2026-10-19; docs synced 2026-10-20)

One Campaign can choose feature or training-window changes, one axis per experiment relative to an accepted complete control. Same-response research updates, actual selected training, recovery, original workspace and window-consistent model delivery are connected. The latest bounded repairs cover provider pipes, One-shot defaults, scope selection, refit disclosure and frozen-recommendation reporting. All 40 repair tests and 59 original V2.5 tests pass; the full applicable regression is **979 passed / 2 historical failures / 7 skipped (exit 1)**, not all green. Four Agent browser modes pass; the legacy workspace passed a same-gate rerun after an initial cold-start readiness failure, which remains recorded. Actual status is only in [CURRENT_IMPLEMENTATION.md](docs/CURRENT_IMPLEMENTATION.md); the sole contract and exact evidence are in [V2_5_METHOD_RESEARCH.md](docs/V2_5_METHOD_RESEARCH.md). No new live-Provider quality, market effect or human acceptance is established. The user subsequently authorized normal push of repair code `517b2cc` and evidence docs `5d3f576`; the remote branch was verified at `5d3f57687592b46693e687cc0611bd492adac065`. This is branch delivery, not a fully accepted product release. No release tag or GitHub Release was created in this batch, and remote CI has not been verified; local raw inputs/state/models/evidence directories were not uploaded.

A financial machine-learning research workbench with two compatible paths:

1. **Focused product line** — currently SPY daily next-session return research: frozen real data, controlled baselines, structured hypotheses, real model execution, deterministic evaluation and bounded stopping.
2. **Professional paper/reproduction line** — MethodCard evidence, ReproductionPlan, native claims, source/data contracts, common benchmarks, lineage and scientific acceptance gates.

The near-term product goal is **not** “support every financial paper or model”. It is to reliably automate a bounded research task and make every hypothesis, implementation, result and limitation auditable.

## Legacy V2.5 compatible path and historical handoff

The current approved three-tool scope is defined in the 2026-11-16 section above. The following preserves the compatible `feature_window` contract and its historical handoff.

Current feature line: **V2.5.0 controlled feature + training-window research** on the existing SPY daily next-session return task. Select `feature_window` explicitly in the original workspace; supported windows are expanding or the last 504/756 eligible mature training rows. Research candidates keep the starting Ridge/StandardScaler configuration fixed, inherit the complete accepted control and change only one declared axis. Generated features remain capped at two including inherited features; two planning decisions / four slots, MAE and the 0.0025 development screening policy remain unchanged. Existing profiles keep their own contracts.

N0–N5 bounded engineering is complete. The next step is the owner's recheck of the issues found during actual use, followed by the existing G6 admission decision. G6 has been attempted with issues; it is neither an unattempted test nor a pass. New-profile real-data, real-Provider, research-value and independent prediction studies require their applicable explicit authorization and separate evidence. Conditional weights/HPO/P/F/M/knowledge/Shadow packages are not automatically enabled. See the [approved roadmap](docs/PROJECT_ROADMAP.md) and [operation guide](docs/FRONTEND_USER_GUIDE.md).

Current Mission-oriented work branch:

```text
feat/mission-research-v2
```

Current status is defined only by [CURRENT_IMPLEMENTATION.md](docs/CURRENT_IMPLEMENTATION.md). V2.2-R closes reopened contracts; module presence is not complete product acceptance.

### Historical V2.4 status snapshots

The dated results below remain historical, including their then-current push and G6 state; they do not override the V2.5 status above.

2026-10-14 update: P1–P5 bounded fixes are complete. Final-source regression: **867 passed, 2 historical environment/asset failures, 6 skipped** (exit 1); all 132 V2.4 tests passed. Four actual Chromium paths and two owner-authorized real-SPY technical workflows passed. See the V2.4 log for exact commands, exceptions and G0–G6 receipts. Target-user admission remains **NO-GO pending the host's own G6 rehearsal**; only deterministic workflow trials are in scope, not Live-model or financial validation. No push/remote CI. The following 2026-10-13 results remain historical.

Historical feature line at 2026-10-13: **V2.4 controlled diagnostic research** (SPY daily, price-only DSL, development evidence). See [the V2.4 contract and dated test log](docs/V2_4_DIAGNOSTIC_RESEARCH.md). The S0–S4 package adds exact receipt/package auditing, bounded comparison provenance, frozen research judgment and clearer result roles. Final-source regression: **846 passed, 2 historical environment/asset failures, 6 skipped** (exit 1; not all green), including 111 passing V2.4 tests. The staged four-test browser matrix and final-source V2.4 browser rerun passed. Live model quality, actual users and independent financial evidence remain separate gates. That iteration was local only: no push or same-SHA remote CI.

## Historical approved increment: reliable literature-grounded research

Default entry will accept a supported research goal without an existing model;
a second entry accepts controlled data, a supported model configuration or one
reviewed numeric feature. Both use the existing research engine. Literature
informs falsifiable hypotheses, controls, limitations and subsequent decisions;
it is neither a startup prerequisite nor a dynamically trusted model supplier.

Implementation is gated B0–B5 under [ADR 004](docs/ADR_MISSION_PRODUCT_004.md).
See [current implementation](docs/CURRENT_IMPLEMENTATION.md) for actual status,
and the [unchanged R0–R6 receipts](docs/validation/V22R_R0_R6_REPORT_20260923.md)
for existing real runs and limitations. No new financial-performance claim,
automatic trading, unrestricted code or V3 is authorized.

Start with these documents:

- `AGENTS.md` — mandatory contract for Codex/coding agents.
- `docs/PROJECT_ROADMAP.md` — approved product/research direction.
- `docs/CURRENT_IMPLEMENTATION.md` — actual current functionality and verified boundaries.
- `docs/V2_5_METHOD_RESEARCH.md` — sole current V2.5 contract, batch log and acceptance evidence.
- `docs/ADR_MISSION_PRODUCT_007.md` — accepted two-axis scope and compatibility decision.
- `docs/ADR_MISSION_RESEARCH_002.md` — why Mission is thin and how literature participates in research.
- `docs/FOCUSED_ARCHITECTURE.md` — target architecture and object authority.
- `docs/FOCUSED_ACCEPTANCE_TEST_PLAN.md` — milestone acceptance contract.
- `docs/CODEX_FOCUSED_HANDOFF.md` — implementation sequence for later Codex sessions.
- `docs/P1_FOCUS_F0_F1.md` — historical focused baseline, V1.1 fixes and test evidence.

## Focused Mission workflow (V2.5 extends the existing V2.2 chain)

```text
supported SPY Research Mission
 -> frozen data/time/evaluation/capability/budget contract
 -> naive + Ridge/RF/GBDT baselines
 -> reviewed evidence + compatible Memory weak prior
 -> deterministic/replay/live Advisor interface
 -> allow-listed hypothesis compilation
 -> complete control inheritance / one declared feature or window change (V2.5 profile)
 -> persistent attempts / recovery
 -> actual fit/predict + PredictionArtifact + Manifest
 -> deterministic Feedback -> next action / stop (same-response research update in V2.5 Adaptive)
 -> ResearchPackage
 -> explicit refit ModelBundle
 -> optional controlled same-task CSV/Parquet + reviewed built-in Adapter
```

Current historical SPY data is development-only and already exposed. The focused path is forecast-only and does not claim tradable PnL.


## Quick start

```bash
pip install -e ".[dev,ui,tracking,data,pdf,native]"
PYTHONPATH=src python scripts/generate_replay_fixtures.py
PYTHONPATH=src python scripts/generate_methodcard_fixtures.py
PYTHONPATH=src python scripts/extract_method_cards.py --papers-dir projects/finance_agent/papers/text --out-dir projects/finance_agent/method_cards --write-paper-specs
PYTHONPATH=src python scripts/run_finance_agent.py
PYTHONPATH=src python scripts/run_p1_validation.py
PYTHONPATH=src python -m pytest tests -q
```

## P1 scale workflow

The project now supports:

```text
Literature corpus -> Data acquisition + DatasetContract -> MethodCard v3 evidence graph
-> Review -> ReproductionPlan + Native Claim Compiler
-> async native/exploratory run or Benchmark Registry -> lineage + Memory prior
```

No LLM key is required for tests. `scripts/generate_methodcard_fixtures.py` creates deterministic MethodCard fixtures from the built-in paper catalog. `scripts/extract_method_cards.py` then replays those fixtures and lands MethodCard JSON under `projects/finance_agent/method_cards/`.

The first scale batch has 86 audited records, 50 open PDFs and four frozen benchmark tasks. Ten financial Exchange-Rate paper claims now pass native strict-reproduction gates. The native catalog contains 15 pinned official claims: 12 financial and three ETTm1 energy cross-domain checks. Strict coverage is computed only from local reports that pass source, data, governance, observation-count and metric-tolerance gates. This reaches the numeric target, not the still-open signal-backtest, cross-sectional-pricing and portfolio-RL type-diversity target. See [`docs/P16_SCALE_REPRODUCTION.md`](docs/P16_SCALE_REPRODUCTION.md) and [`docs/FRONTEND_USER_GUIDE.md`](docs/FRONTEND_USER_GUIDE.md).

Current maturity is best described as same-domain, multi-model controlled reproduction with a declarative onboarding control plane. Native Claim Compiler, per-paper specs, MethodCard v3, source/data contracts, task-specific protocols, Benchmark Registry, background tasks, lineage and Memory scheduling are implemented. They correctly generate a draft or blocker; they do not fabricate source, data or reported metrics. The current P2 gate remains closed at 10 strict papers, one strict experiment type and one strict data domain. See [`docs/P1G_GENERALIZATION_IMPLEMENTATION.md`](docs/P1G_GENERALIZATION_IMPLEMENTATION.md) and the approved plan in [`docs/STRICT_REPRODUCTION_GENERALIZATION_PLAN.md`](docs/STRICT_REPRODUCTION_GENERALIZATION_PLAN.md).

```bash
PYTHONPATH=src python scripts/fetch_native_sources.py --verify-only
PYTHONPATH=src python scripts/build_native_exchange_catalog.py
PYTHONPATH=src python scripts/run_native_claim.py --all --audit-only
PYTHONPATH=src python scripts/run_native_claim.py --all --skip-passing
PYTHONPATH=src python scripts/build_method_card_v3.py
PYTHONPATH=src python scripts/build_benchmark_registry.py
PYTHONPATH=src python scripts/triage_reproduction_portfolio.py
PYTHONPATH=src python scripts/assess_p2_readiness.py
```

Use `requirements-native-lock.txt` for the main PyTorch native tasks. SAMformer runs in the isolated TensorFlow environment created with `conda env create -f environment-samformer.yml`.

## Environment

See [`INSTALL.md`](INSTALL.md). The project runs without LLM keys. In no-key mode it uses approved ReplayLLM fixtures under `projects/finance_agent/llm_fixtures/`.

## Market data

Default demo data is Plotly's packaged real US-equity panel, which is real but not paper-original. For local testing you can also download public market data:

```bash
PYTHONPATH=src python scripts/download_market_data.py --provider plotly --out projects/finance_agent/data/plotly_us_equity.csv
PYTHONPATH=src python scripts/download_market_data.py --provider stooq --tickers AAPL MSFT SPY QQQ --start 2015-01-01 --end 2026-01-01 --out projects/finance_agent/data/stooq_us_equity.csv
PYTHONPATH=src python scripts/download_market_data.py --provider yfinance --tickers AAPL MSFT SPY QQQ --start 2015-01-01 --end 2026-01-01 --out projects/finance_agent/data/yfinance_us_equity.csv
```

`plotly` works offline. `stooq` and `yfinance` require network access.

## UI

```bash
pip install -e ".[ui]"
PYTHONPATH=src python -m streamlit run apps/streamlit_app.py
```

## Reproduction tiers

The system distinguishes:

- `strict_reproduction`: paper-original or licensed mirror data + matching protocol.
- `exploratory_real_data_reproduction`: real local substitute data, not strict.
- `paper_inspired_local_study`: paper idea applied to a different local task.
- `simulation_only`: synthetic or offline flow validation.

The packaged Plotly panel is real market data, but not the original dataset of the papers, so the system should classify those runs as exploratory real-data reproduction rather than strict paper reproduction.

### Current research workspace
The default home links to the shared goal/provided-start Research Mission. Completed studies expose an evidence-limited summary and explicit candidate-bound continuation; interruption uses Resume instead. The advanced legacy paper workbench remains at `?lab=1`. See docs/CURRENT_IMPLEMENTATION.md for current evidence and docs/FRONTEND_USER_GUIDE.md for bounds.

### B0–B5 engineering delivery and next validation

Default goal-only or controlled supplied-start research shares one engine, with version-reviewed literature, explicit continuation and candidate-bound exports. Actual status: [CURRENT_IMPLEMENTATION.md](docs/CURRENT_IMPLEMENTATION.md). Remaining Live, literature-value and real-user gates: [Codex unified handoff](docs/CODEX_V22R_REMAINING_VALIDATION.md). Engineering test success does not replace these gates; the historical negative confirmation and failed value matrix remain visible.

Original frozen-SPY CI inputs can expire. A replacement artifact must contain the identical authorized bytes, checked by `scripts/verify_frozen_spy_acceptance.py`; never auto-download newer adjusted prices just to make a test pass.

## V2.4 diagnostic research

Approved scope and current receipts: [V2_4_DIAGNOSTIC_RESEARCH.md](docs/V2_4_DIAGNOSTIC_RESEARCH.md). Price research optionally derives zero-fit diagnostics, freezes finite experiment observations and separately records the final recommendation. Existing Streamlit workspace, queue and trusted ModelBundle remain the entry points. Engineering simulations are not Provider, real-user or independent financial evidence. This increment defaults to local-only commits; future training windows/weights, ensembles and Shadow remain conditional.
