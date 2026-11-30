# Finance Forecast Agent 项目迭代路线图

## 当前核心收口判据

真实父任务训练候选、根据实际反馈合法行动或停止、显式续接与可信交付，需与六题和同配置反证配对在同一冻结版本验收。最近一轮候选先做同条件开发筛查；达标后进入这项正式联合验收，随后由所有者复核。


当前核心决策与三工具联合验收补充：同一实际对象和操作贯通建议与执行，反证和当时的研究判断一致，真实候选能训练、续接并交付。之后仍为所有者复核与小范围用户试用。

本阶段在同一核心里程碑内修正反证办理、实验行动及推荐交付的联合验收，执行范围见 [ER](EVIDENCE_RESEARCH_LOOP.md)，结果见 [Current](CURRENT_IMPLEMENTATION.md)。通过后进入所有者复核，再安排限定用户试用。

当前收口顺序是先让旧研究判断与新实验各自正确绑定，再依据真实父子研究、六道开发题和一组新相反反馈判断模型能否用这套工具持续研究。有实质失败时沿同一合同修复并以新版本验收，达到联合门槛后结束本轮。工具仍为特征、训练窗口和已登记模型。

## 当前核心决策验收（2026-11-19）

近期目标是让受控的窗口、生成特征和登记模型进入有效研究。当前阶段要求同一个 Advisor 利用先前反证选择能取得新信息的合法行动，或给出停止理由。联合验收按原 ER 比对隔离合成任务中的真实原答、实际候选、显式续接和交付，结论见 [Current](CURRENT_IMPLEMENTATION.md)。真实行为通过后进入所有者复核，再安排限定用户试用。后续裁剪、权重及扩模型仍按原进入条件安排。


## 2026-11-17 真实联合验收结果指针

当前结果见Current/原ER及 `docs/validation/core_research_20261117_delivery.json`：工程1320通过/2平台跳过、7串行浏览器通过；B仍NO-GO。免费保护已获用户本日确认，不再写当前待确认；旧日期状态为历史。3版本23HTTP后SSLError未知投递，整批封存，不续剩余25HTTP/第4版本。未完成真实研究闭环，不能签研究试用准入。保持既有核心收口→真实行为验收→所有者复核/小范围试用方向；本指针不改变范围、里程碑或后续权限。

## 2026-11-16 批准的近期路线调整（实施中）

按用户本轮批准，近期收敛为两个功能交付：①现有证据驱动闭环收口，包含事实/局部效果/机制辨析的有限实测；②固定RF替换形成窗口、合法生成特征、注册模型三工具。RF工程可与①并行准备，最终同版本联合验收后冻结小范围试用。不要求RF获胜或所有机制已解释，不等待C/D/E全部通过才准备模型工具。裁剪/时间权重移为试用后按需，HPO/长期Memory/知识/BYO/Shadow继续原条件性位置，本轮不实施。唯一实施合同见ER本日节，实际结果只见Current。下方旧阶段2/3串行顺序为历史，不覆盖本批准。


## 2026-10-30 真实研究闭环收口：最终实际结果：状态指针，路线不变

实际状态以Current/原ER及本日收据为准：A=PASS_BOUNDED，B=NO-GO，C/D未验，E/G6开放。方向仍阶段1闭环收口→条件裁剪/权重→条件RF四组合；后两阶段未施工，没有通过扩大工具掩盖当前正文交付阻断。下方旧日期状态为历史。

## 2026-10-29 关联决策修补与最终验收（保留此前历史）：实际状态指针（不改变路线）

最终完整工作区（含测试）c8080c1b10a899f0ab0b7c2411864360fe3692a73dae6fa899e4bd5e3d43a0a9；实际V3 Live完整工作区e3fd417cb4cef778d0d68ae175c0d0137167456a42666047bdf10861d338b528。生产src/apps/scripts及pyproject逐字相同；唯一后续修改是新测试临时目录d→gd、全部断言保留，当前test-fixed工作区已重生成20个packet，与实际V3保存的20个payload逐字相等，HTTP0/fit0；随后重跑完整final4/browser4/static8。独立TEST_ONLY_FIX_AUDIT确认327ZIP、145份src/apps/scripts文件及另核pyproject（共146个功能/配置条目）、30个assert AST。原完整final3失败exit1及12项定向通过均保留，不能互相替代。无新增Provider，这不是第四个功能Live版本。

阶段1关联决策与事实可读性修补的最终实际结果见Current/原ER：源c8080c1b10a899f0ab0b7c2411864360fe3692a73dae6fa899e4bd5e3d43a0a9，工程限定工程回归通过、真实LLMNO-GO：真实LLM仍未完成研究闭环，C/D/E/G6分别C/D未验、E/G6开放；不是用真人接手JSON或技术排错。以下旧日期段保持历史，不重做已关闭问题或将阶段2/3写成已实现。方向仍阶段1修补验证→条件裁剪/权重→条件RF四组合；本轮没有执行后两阶段、知识学习、Shadow或交易。
本段仅同步实际状态入口，未改变既有阶段顺序、研究范围或未来能力权限。



## 2026-10-29 实际收尾指针（不改变路线）

阶段1精简接口/证据可读性修补的工程验证完成，最终源`701da0700f4d`已真实复测，B仍NO-GO。
完整事实与剩余在Current和原EVIDENCE_RESEARCH_LOOP；未以结构通过替代研究价值。
路线仍阶段1修补验证→条件裁剪/权重→条件RF四组合，未执行后两阶段或自动交易。

## 2026-10-28 dated receipt pointer (direction unchanged)

This is an actual-result index inside stage1, not a new milestone or authority.
The continuous three-version repair received final scoped350+2 engineering
passes but no real-model closed-loop acceptance; an unknown delivery stopped
Live. Current/ER contain the exact results and remaining boundaries. Stage1
repair/verification → conditional clipping/weights → conditional RF/four-combo
ordering remains unchanged; later capabilities were not implemented here.

## 2026-10-24 阶段1修补与有限语义试点（不改变路线）

用户批准原唯一合同中的R1—R6、必要工程及有条件免费合成Live，实际结果只见Current。
下一步为本轮修补验证→有限Live语义初评→所有者只读复核；实际状态只见Current。
阶段2裁剪/权重和阶段3RF/条件四组合仍须按需求另批，不因本次试点自动开工。
旧V2.5.1/2/P/M编号与先后细则仅为历史条件说明，唯一对应以顶部方向和合同§13.1为准。
真实使用、固定基线薄前瞻可另批并行，不另建路线或将语义初评当研究选择优势。

## 2026-10-23 批准：证据驱动研究闭环及三条协调路径

用户明确批准交接v1.1的01/02实施E0—E5；唯一新合同为
[EVIDENCE_RESEARCH_LOOP.md](EVIDENCE_RESEARCH_LOOP.md)，ADR008 accepted。
这授权本轮诊断/认识/显式续接/原UI与完整交付工程，不重开V2.5 N0—N5。
本轮无新真实Provider、真实行情研究、外发、确认标签、生产迁移、推送或远端CI。
当前实现进度只见CURRENT_IMPLEMENTATION，批准不等于已经实现。
本轮E0—E5限定工程交付与最终失败/边界已记录在Current及ER索引；不据工程数量
批准下一条件包，也不把B/C/D/E或所有者G6标为完成。原未来方向/进入条件不变。

唯一近期方向映射（不是全部施工授权）：阶段1证据驱动闭环（本轮）；阶段2
训练内裁剪与时间权重（条件包，旧V2.5-P/权重别名）；阶段3一个RF研究适配器与
条件四组合（条件包，旧V2.5-M/联合设计别名）。本轮不占用V2.5.1/2正式版本号。
阶段4知识/可执行配方/有限参数，阶段5客户Pipeline/相邻任务，阶段6声明式方法/
有限组合/隔离开发，阶段7前瞻/Shadow/受控采用，阶段8多样证据后的经验/必要接口。
详细条件与旧路线唯一映射见合同§12—13；旧科学广度/稳健性缺口保留。

三条路径协调推进：核心研发按问题扩展；真实使用由所有者复核到独立小任务、客户
切片和成果复用；新证据可另批固定基线薄前瞻再到Shadow。不要求机械串行跑完八阶段，
不因这份路线维护自动实施后续工具/真实实验。原A/B均已操作，G6理解复核仍开放。
10月22日实际续批收据见Current和V2.5§14，不受下方旧“下一步”覆盖。

## 2026-10-20 发布与当前下一步（状态同步，不改变路线）

V2.5.0限定工程及本轮定向修补已完成，代码提交`517b2cc`、验收文档提交`5d3f576`已普通推送至`feat/mission-research-v2`，当次远端完整SHA核对为`5d3f57687592b46693e687cc0611bd492adac065`。这表示分支代码已交付，不代表正式产品全面验收或同SHA CI通过；本轮未创建发布标签/Release，未核查远端CI。准确工程结果和缺口仍只由[CURRENT_IMPLEMENTATION.md](CURRENT_IMPLEMENTATION.md)维护。

下一步保持原顺序：所有者先对原B做只读复核，确认过程、MAE参照和推荐交付对象；再核对A的独立新任务配置、数据及计算权限后操作。旧B不重训、不改hash续跑。新V2.5真实两轴研究、Live及研究价值验证各需适用授权和单独证据；G6仍待本人复核，不能用工程通过代签。权重、有限参数、P/F/M、K1/K2及Shadow等条件性后续能力和原进入门槛不变。

## 当前批准 V2.5.0 两轴方法研究与反馈更新（2026-10-19）

用户已明确批准N0—N5及ADR007。唯一施工合同为[V2_5_METHOD_RESEARCH.md](V2_5_METHOD_RESEARCH.md)。同一Campaign特征＋窗口两轴可选，每项实验相对实际control单轴修改；新增expanding/rolling504/756，复用价格AST，完整反馈、执行和交付。下方旧窗口-only条款是历史方向，不覆盖本批准。实际完成仍只见CURRENT_IMPLEMENTATION.md。

随后条件性能力位置：V2.5.1权重；V2.5.2有限参数；按需求可提前单独批准P预处理/F特征扩展/M注册模型替换；内部组件/隔离开发验证注册；K1/K2知识接线与价值；可选V2.6两成员组合；V3-P可单独并行、V3.0 Shadow；之后经验/适配/受控更新。仅维护方向，未批准本次执行这些包，不以编号要求全部做完。


## 历史后续能力条件细则（版本与先后以顶部及合同§13.1为准；本轮未开发）

- V2.5.1 权重、V2.5.2 有限参数：先由真实试用发现具体研究问题，再单独批准新有限域。沿完整方法继承扩展一个声明轴，保留窗口及特征；权重公式、归一化和拟合成本进入身份及回执。参数搜索若使用Optuna，须冻结预算并计每个试验/拟合，不默认依赖它。
- V2.5-P 预处理包：从一个明确问题和一种注册转换开始；训练内拟合、验证/推理只变换。注册训练依赖、处理顺序、状态及导出约束，提供无泄漏负例、同域简单对照和可信包兼容验收；不开放任意脚本。
- V2.5-F 特征扩展包：有可用性证据及数据许可后，单独扩展AST/输入注册表和有限能力profile。时间语义、历史依赖、共同样本、缺失/成熟政策及表达式交付一起验证；公式展示或论文引用不自动成为执行权限。
- V2.5-M 模型替换包：针对明确机制选择一个注册模型适配器，声明真实训练/预测、有效参数、资源和原生依赖；验证输出任务/单位、失败不代理、完整继承与序列化/可信推理。不是任意模型上传，也不要求同时建设多模型平台。
- 内部模型改写：有实现假设后，走隔离代码开发、测试、人工/所有者批准和能力注册，形成可复现适配器后才进入研究。与研究时任意执行Python严格区分，保留实现方向。
- K1/K2：K1在原MethodCard/证据投影接入经审查机制/条件/限制；K2以同信息和预算比较其增量，分清作者事实、本地结果和Advisor推断。不新建知识平台或让知识、工具、反馈、底模重复归因同一增益。
- 按需V2.6有限两成员组合，先解决同目标预测、成员及权重冻结、额外拟合/选择成本与包交付。V3-P薄前瞻记录可单独批准并行，再到候选/对照Shadow。均不自动交易，不将已暴露开发历史改名为盲确认。

进入这些包不要求先把七轴做成平台。先对当前两轴工作流进行真实用户操作复核，记录任务完成、理解错误、干预和成本；真实LLM理解、等预算选择价值及独立预测效果另设获准验证。未做Live或无关旧资产不否定已验证工程；工程通过也不能代签G6。

## 当前阶段的推进顺序（2026-10-20文档同步）

V2.5.0限定工程已收口，实际验证结果及开放项只见[CURRENT_IMPLEMENTATION.md](CURRENT_IMPLEMENTATION.md)。此处收敛既有路线的下一步，不增加功能或实验授权：

1. 先由所有者复核已发现的过程理解、指标参照及推荐交付问题，保留原B与额外refit记录，已有包的只读检查不重训。旧活动的源码/依赖绑定不因更新文档失效，不强制迁移。
2. 按原G6准入条件决定是否邀请真实量化研究用户。新V2.5两轴任务须先有明确的数据、资源和操作授权，再新建Campaign；旧V2.4真人操作不算新profile验证。分别记录两入口、控制继承、认识更新、理解错误、人工干预和交付成本，不要求换轴或找到赢家。
3. 真实LLM理解、同域等预算研究选择价值、独立预测效果分别预登记并获准验证。模型/工具/反馈/知识变化不能重复归因同一份增益，工程规则演示不替代这些证据。
4. 用真实阻塞选择下一项有限能力包，再单独批准其范围、预算、兼容与验收；不按版本编号自动实施全部未来能力。当前不退回整个Campaign只能调窗口，也不扩成七轴平台。

## 迁移与操作边界

新建研究显式选择V2.5“特征＋训练窗口”；旧活动继续使用冻结旧合同、原源代码/依赖绑定、旧响应及旧包语义；源代码不匹配时仍按原门禁拒绝续跑，不改已有hash、fixture或生产数据库。新profile产生v4候选/新响应/新执行manifest/v4包，只在原权限内继续研究。已有模型配置须是受支持Ridge完整配置，续接为新Campaign；同一快照显式refit不会自动读取新行情。未来profile需单独迁移/兼容检查，不以本轮批准自动启用。


## 历史批准增量：V2.4诊断研究（2026-10-09；当前方向以上述V2.5批准为准）

用户明确批准D24-0—D24-5工程及D24-6准备。唯一详细合同及后续每版重点/功能/边界/进入条件/框架/说明/例子见[V2_4_DIAGNOSTIC_RESEARCH.md](V2_4_DIAGNOSTIC_RESEARCH.md)，范围ADR006。批准不是通过，实际状态仍见CURRENT_IMPLEMENTATION。

当时的条件性路线（历史，不覆盖顶部两轴批准）：V2.5.0训练窗口→V2.5.1时间权重；按需V2.6两成员组合（不是V3前置）；V3-P固定基线前瞻可单独批准并行→V3.0候选/对照Shadow；V4.0原Memory经验检索及有限研究方向/预算选择；按需单独审查V4.1一个相邻任务或可信源；V5窄研究接口与受控扩展。本轮不开发这些功能，不宣称专家优势/预测优势或无泄漏。专家实践和潜在产品增量分别验证。

## 历史批准增量：V2.3受控价格特征研究（2026-09-29）

用户已明确批准按合并规范 [V2_3_FEATURE_RESEARCH.md](V2_3_FEATURE_RESEARCH.md) 实施修改、测试和必要前端配合；范围决策 [ADR_MISSION_PRODUCT_005.md](ADR_MISSION_PRODUCT_005.md) 已accepted。批准不代表实现或验收完成；实际状态见CURRENT_IMPLEMENTATION.md。

建议下一步是原体系内的受控价格特征研究：C0合同与旧门禁→C1兼容/确认拒绝→C2特征计算→C3原执行链→C4完整交付→C5现有UI→C6工程/Live/真人分轴。收益是检验固定菜单外的研究闭环；成本是候选身份、原始数据、worker/恢复/续接、Memory和模型包全链路迁移。旧B5缺口和历史结果不因此关闭。

之后仅按使用证据另行选择：薄前瞻记录V3-P；训练窗口/权重或概率任务中的一个维度；完整Shadow；按需接口集成；有隔离条件后的受控代码/相邻市场。详细推进条件和排除项见统一规范第10节，不能按此列表自动开工。

## 既有批准路线：B0–B5（2026-09-23，原开放项保留）

实际能力和验收状态只见 [CURRENT_IMPLEMENTATION.md](CURRENT_IMPLEMENTATION.md)。最新批准决策见 [ADR_MISSION_PRODUCT_004.md](ADR_MISSION_PRODUCT_004.md)。

原 R0–R6 已有实现和多项真实运行证据，不重复建设。下一轮顺序：

| 批次 | 批准范围 |
|---|---|
| B0 | 产品决策、文献职责、验收条款与文档收敛 |
| B1 | 提供者可靠性、成本、调用时限、可解释暂停/恢复 |
| B2 | 目标/已有起点双入口、真实约束、正确模型交付 |
| B3 | 文献到实际实验闭环、分批自适应、有效策略/文献对照 |
| B4 | 总结、显式续接、确认预检、有限清理 |
| B5 | 逐级对抗/真实环境/陪跑验收与交付 |

从目标开始不要求已有模型或论文，但必须有合法可用数据；不支持任意市场、标签或代码。论文为两入口共享的研究依据，不是临时默认模型选择器。先做本地少量版本审核资料，不扩爬虫或向量平台。

每批先测再提交，再进入下一批。真实客户、长期服务可靠性、研究/文献增量、金融证据分别验收，不要求 Agent 必胜。内部前瞻需另行批准时点合同，完整 V3 尚未进入本轮。未来按真人需求只扩训练窗口/权重等一个维度。

以下均是历史批准快照，不与当前状态竞争；旧失败和负确认完整保留。

## 历史决策快照：2026-09-20（非当前状态）

在 ADR-MISSION-002 的 Mission-driven research 方向上继续收敛，不改变 SPY / 日频 / next-session return / forecast-only 主任务。最新产品顺序为：

```text
V1.1   = 已完成：focused reliability
V2-A   = PR-1 Evidence Foundation（已实现） + PR-2 Mission / Research Workspace（下一步）
V2-B   = PR-3 Adaptive Research + Agent Value Benchmark + PR-4 Persistent Execution / ResearchPackage
V2.1   = PR-5 ExperimentMemory + Exposure/Confirmation + explicit refit ModelBundle
V2.2   = PR-6 Controlled BYO Data/Model Pilot
V3     = Shadow Forecasting
V4+    = Research Question Mode / Continuous Research，按真实用户需求扩展
```

最新调整：
- Agent Value Benchmark 成为 PR-3 必须通过的产品价值门禁，比较 Random、TPE/Bayesian、One-shot LLM 与 Adaptive Agent；不预设 Agent 必胜。
- Exposure 从 V2-A 开始记录；完整独立确认资格和隔离仍在 PR-5。
- 最小受控 BYO 提前到完整 Shadow 前，用于尽早验证外部用户工作流；仍禁止任意用户代码托管和未审核可执行模型。
- 工程失败、科学负结果与证据不足分开；`no_improvement` 只用于存在有效研究证据的负结果。
- 当前 PR-1 已建立逐行预测、执行 Manifest、朴素基线、StructuredFeedback、真实配置 diff、Exposure v0 和 batch/event 事实链；PR-2 及以后不能写成已实现。

详细增补见 `docs/ADR_MISSION_PRODUCT_003.md`；实际能力始终以 `docs/CURRENT_IMPLEMENTATION.md` 为准。


## 2026-09-18 ADR-MISSION-002：任务驱动研究产品的实施收敛

用户已批准在 ADR-FOCUS-001 基础上继续收敛：**不改变 SPY / 日频 / 下一交易日收益回归 / forecast-only 主任务，先修 V1.1 可靠性，再把现有 focused loop 产品化为 Mission-driven research。**

### 产品版本与 focused 能力里程碑的映射

```text
V1      = 已验收 F0 + F1：真实 SPY 数据 + 受控 deterministic/replay/live 建议接口
V1.1    = 已实现并通过 focused 验收：数据/时间/split/预算/参数/结论语义可靠性补丁
V2-A    = 薄 Mission + 可复算 PredictionArtifact/Manifest + 强基线 + StructuredFeedback
V2-B    = 可恢复执行 + Evidence-grounded live/replay Advisor + 少量已审核文献持续参与 + ResearchPackage
V2.1    = 既有 ExperimentMemory prior + Exposure/Confirmation + 显式 refit ModelBundle
F3/V3   = Shadow forecasting，累积不可改写的前瞻证据
F4+     = 仅按真实需求逐维扩展：自动文献检索、BYO、受控 CodingAgent、新资产/任务
```

这里的 V2 不是旧 P2，也不改变历史 generalization/P2 门禁。旧 20 篇/4 类/3 数据域科学广度目标继续保留，但不是 focused 产品的短期前置。

### 文献路线

- V1.1：不增加文献自动化，先保证实验台正确。
- V2-B：1–3 张已审核 MethodCard/EvidenceNode 真正进入 ContextBuilder，参与机制、假设、控制实验、结果解释与反证；论文事实与本地结论严格分离。
- V2.1：文献证据与兼容 ExperimentMemory 同时存在，Memory 为弱 prior，均不能覆盖确定性 Evaluator。
- 后续：只有当现有资料出现明确知识缺口时，才做有预算、有许可、有版本的自动文献检索；再后续按需要接受控代码实现。

### 防止平台再次无限扩张

一个新能力只有满足至少一项才进入近期开发：解除当前任务的明确阻塞、下一里程碑会实际使用、或者已有真实用户需求。否则进入 backlog。

Mission 是薄元数据层；禁止因此重建 Task/Campaign/Data/Queue/Memory/Evaluator。

详细技术边界见 `docs/ADR_MISSION_RESEARCH_002.md`、`docs/FOCUSED_ARCHITECTURE.md`、`docs/FOCUSED_ACCEPTANCE_TEST_PLAN.md`。


## 2026-09-18 已批准的近期主线：P1 Focus

ADR-FOCUS-001 已由用户批准。近期不再把“20 篇 strict / 4 类实验 / 3 数据域”的通用覆盖作为所有后续工作的前置条件；这些科学目标保留为长期广度路线且历史验收状态不改变。

当前产品主线聚焦一个可完整验收的纵向任务：

```text
SPY 日频
→ 下一交易日连续收益回归
→ 冻结真实历史数据与 development folds
→ Ridge / Random Forest / Gradient Boosting 冻结基线
→ ResearchAdvisor 产生结构化假设
→ allow-list 编译为真实候选
→ 训练 / 预测 / MAE-RMSE-方向诊断
→ 研究 verdict
→ 上一轮真实结果进入下一轮
→ 达预算或无改进时正确结束
```

近期里程碑：

- **F0 已实现**：真实 SPY 输入无 synthetic fallback；past-only 特征；数据/task fingerprint；模型参数真实贯通；固定 development folds；forecast-only 边界。
- **F1 已实现首个纵向切片**：受控多轮 ResearchController；deterministic/replay/live 三类建议源；候选去重与预算；真实结果反馈；`completed_no_improvement` 合法终态；Focused Research Streamlit 页面。
- **F2 暂未实现**：独立未暴露 confirmation、配对统计、多 seed/时段稳健性、QQQ 近域检验和修正后的 LSTM。
- **F3/F4 延后**：影子预测与按实际需求逐维扩展。

已验收 v1 基线分支：`feat/p1-focused-us-equity-loop-v1`；当前 Mission 演进工作分支：`feat/mission-research-v2`。

必须继续遵守：时间因果、真实/合成隔离、计划模型与实际模型一致、LLM 无数值裁决权、strict reproduction 与本地研究不互相冒充、历史已查看 SPY 数据不得重新声明为 blind final。详细约束见 `docs/ADR_FOCUS_001.md`、`docs/FOCUSED_ARCHITECTURE.md`、`docs/FOCUSED_ACCEPTANCE_TEST_PLAN.md`。


## 定位

本项目是从原 `p0-finance-research-core` 分支迁出的独立金融研究项目。近期目标不是无人值守交易，而是金融论文驱动、真实数据驱动、可审计的自动化研究系统。

## 模式边界

- `strict_reproduction`：论文原始数据或许可镜像、协议、模型、特征、成本、切分全部可比。
- `exploratory_real_data_reproduction`：使用本地真实数据验证论文观点，不声明 strict。
- `paper_inspired_local_study`：论文仅提供研究思想。
- `simulation_only`：仅流程联调。

## 当前进展

历史广度平台基线为 **P1.G1-P1.G6 control-plane + scientific acceptance implementation**；其验收状态作为长期能力账本保留，不再是近期 focused 产品闭环的完成前置。P1.6.5 的 10 个金融数据 strict claim 数值目标已通过；声明式接入、MethodCard v3、协议、Registry、任务、lineage、研究日志、通用 strict 门禁和 P2 门禁已经实现。原 28 个 candidate 已全部完成论文绑定的探索性统一基准执行；三类纵向 strict pair、总 blocker 净消减和 P1 总验收仍未完成，总体 P1 继续进行。

已完成：

```text
P0    可信研究内核
P0.5  MethodCardAgent 接入
P0.6  MethodCard 质量门控、协议归一化、模型注册表
P0.7  Research Control Tower + MethodCard Review
P0.8  Flow Trace，展示方法卡到执行审计的完整过程
P0.9  审批状态、Adapter Backlog、Golden 集合、Run Timeline
P1.0-P1.6  MethodCard v2、ReproductionPlan、双轨评估、PredictionArtifact、ExperimentMemory 和真实验证
P1.6.1  严格 LLM 抽取、主资料证据、方法卡驱动原生协议和统一基准统计审计
P1.6.2  十篇异构金融机器学习论文的能力路由、语义一致性门禁和五方法统一基准
P1.6.3  首批 86 条语料记录与 56 份合法开放 PDF（50 基线 + 6 OA 消减）
P1.6.4  通用数据获取中心
P1.6.5  10 个金融数据原生 strict claims
P1.6.6  复现覆盖账本和 Delta 框架
P1.6.7  四类冻结多基准
P1.6.8  七阶段 Research Workbench
P1.7    带上下文门禁和失败降权的多基准 prior
P1.8    十个 SourceBundle 候选审计
```

P1.6.5 的首批数量门禁已完成：当前严格复现为 10 篇/10 claims。十篇均为 Exchange-Rate 时间序列预测，因此“20 篇、4 类实验、3 数据域”和信号回测、截面资产定价、组合决策 strict pair 尚未完成。P1.6.6 的原 28 篇 candidate 已完成 MethodCard、数据绑定、真实模型执行和 Delta，但均为 exploratory benchmark adaptation；另有 58 篇 structured blocker。P1.7/P1.8 仍是首批接口和真实验证，不代表规模化路线已全部验收。

当前已具备 P1 复现协议和实验记忆基础：

- 方法卡可以抽取、规范化、质量评估和人工审批。
- 审批状态可以真实限制后续实验执行。
- 未实现模型会进入 adapter backlog，不会静默代理。
- 方法卡可以分类为 `us_equity / cross_market / unsupported` Golden 集合。
- 每次运行会保存 Timeline，能够追踪实验范围、候选执行和审计结果。
- 前端能够按七阶段流程展示文献、数据、方法审核、复现配置、原生/探索运行、多基准和结果审计。
- DLinear、LSTNet、FEDformer、ETSformer、FiLM、Non-stationary Transformer、TimesNet、Koopa、iTransformer 和 SAMformer 的十个 Exchange-Rate claim 已通过真实完整复现。
- DLinear 严格方法卡已由真实 LLM 从论文、固定 commit 官方实现和冻结数据清单中抽取，并直接构造原生 runner 协议。
- 不同论文方法可以在共享 BenchmarkTask 下生成可比较 PredictionArtifact。
- 统一基准自动验证相同目标行、folds 和预测数，并报告方向准确率区间、无泄漏朴素基线和机会水平检验。
- ExperimentMemory 已按任务 fingerprint 和运行模式隔离。
- 十篇异构论文均可从 PDF 经 Replay 抽取、实验类型分类和能力路由；不支持的实验不会静默换模型。
- 五篇预测论文的方法已在同一冻结 AAPL 任务上实际执行，并通过目标行、fold 和预测数量一致性审计。

尚未完成的 P1 核心是三类非预测 strict 纵向 pair、总 blocker 净消减、20 篇/4 类/3 数据域验收，以及 Source/Data/Environment 在更多论文上的 held-out 科学闭环。Native Compiler、28 篇逐篇 exploratory、Memory 队列反馈、Registry/Source/Data 控制面和 MethodCard diff/history 已实现。

### 2026-07-17 能力审计结论

本轮 10 篇严格复现没有改变项目方向，但暴露出 P1 内部执行顺序需要收敛：

- P1.6.5 达到了 10/10 数量门禁，但全部为 `forecast_only + Exchange-Rate`，类型门禁未完成。
- P1.7/P1.8 已有首批接口，但先于 P1.6.5 三类纵向样例和 P1.6.6 逐篇探索完成。
- P1.6.3 达到 86 条记录/50 PDF 的数量目标，但高影响力正式期刊全文构成没有达到用户原始期望。
- Native 执行内核已通用化一部分；claim 选择、协议对齐、命令、补丁、环境和容差仍依赖人工策展。

用户已于 2026-07-17 批准 `docs/STRICT_REPRODUCTION_GENERALIZATION_PLAN.md`。P1/P2/P3 总路线保持不变，P1 内部正式按以下顺序收口：

```text
P1.G1  Native Claim Compiler、声明式插件和论文-claim 绑定
P1.G2  MethodCard v3、SourceBundle、数据许可与字段映射闭环
P1.G3  信号回测、截面资产定价、组合强化学习 strict 纵向样例
P1.G4  28 candidate 执行与 58 blocker 聚类消减
P1.G5  Benchmark Registry、异步任务、MLflow/DVC lineage、全局 Memory Scheduler
P1.G6  20 篇、4 类实验、3 数据域、held-out、false-strict=0 总验收
```

2026-07-17 实施状态：G1、G2、G5 的控制能力和 G6 自动验收器已实现；G3 三类协议 schema 通过但 strict 为 0；G4 已真实执行 28/28 candidate，OA 获取使全文根因 36→30，但 6 篇转为协议/adapter blocker，故总 blocker 仍为 58、净消减 0；G5 已接通 SQLite MLflow、仓库外 DVC remote 和 Memory 优先队列。G6 当前为 10/20 strict、1/4 strict 类型、1/3 数据域、held-out 10/10、false-strict=0，因此 P2 门禁保持关闭。完整证据见 `docs/P1G_GENERALIZATION_IMPLEMENTATION.md` 和 `docs/P1G_SCIENTIFIC_ACCEPTANCE_LOG.md`。

实施还必须遵守四个新增门禁：逐篇记录探索过程；论文特例必须沉淀为可复用能力并由第 2 篇验证；允许按市场/频率/资产类型限定通用范围；统一比较前必须通过领域适配性审计，禁止把高频、周频、外汇、期权等不兼容任务硬合并。

## P0：可信研究内核

能力边界：

- PaperSpecCard、DatasetCard、ComparabilityReport。
- ReplayLLM 固定 fixture。
- ResearchContract 和 ExecutionManifest。
- purged walk-forward / rolling-origin。
- Cost-aware metrics 与 cost scenarios。
- PaperDatasetRegistry 可用。
- MLflow / DVC adapter：环境安装时使用真实后端，未安装时降级为可测试本地后端。
- LSTM、Transformer、GA-LSTM 真实 adapter。
- Streamlit UI 展示 PaperSpec、Dataset、Comparability、候选 lane、Audit。

验收：真实数据 golden workflow 通过；strict 不被误放；deep candidates 不再用 proxy。

## P0.5-P0.9：P1 前置能力

这些版本不改变项目大方向，而是补齐进入 P1 前必须具备的输入质量、可观测性和治理能力。

### P0.5：MethodCardAgent

- PDF/TXT/MD -> MethodCard -> PaperSpecCard -> P0 Harness。
- Live LLM、Replay fixture 和结果落地。

### P0.6：MethodCard 质量门控

- critical unknown 自动触发审批。
- protocol type 与原始 description 分离。
- 已实现/未实现模型注册表。
- unsupported model 不允许静默代理成其他模型。

### P0.7：Research Control Tower

- 方法卡质量、数据可比性、候选执行、阻塞项和结果总览。
- MethodCard Review 页面。

### P0.8：Flow Trace

- 展示 MethodCard -> PaperSpec -> Comparability -> Candidate -> Contract -> Manifest -> Result -> Audit。
- 展示实际模型、特征列、切分方法、成本模型和候选指标。

### P0.9：审批与研究流程管理

- MethodCard review state 持久化。
- approved-only 执行门控。
- Adapter Backlog 和任务状态维护。
- Golden MethodCard 分层和 approved-only materialization。
- Run Timeline 运行历史。

## P1：研究记忆与数据注册增强

2026-07-17 进度：P1.0-P1.6.2 已验证；P1.6.3-P1.8 已完成首批基础实现和聚焦测试；Native Portfolio 达到 10 个金融数据 strict claims。Memory prior 已接入持久化任务队列，28 篇逐篇 exploratory 已执行，MLflow/DVC/lineage 已闭环；SourceBundle 的论文身份和许可仍需人工确认，三类非时序 strict pair 未完成，因此总体 P1 仍为进行中。

P1.6.2 是既定 P1 路线内的验收增强，不改变 P1/P2/P3 的总体目标。它暴露出的原生执行覆盖不足应作为后续适配器建设的验收输入，不能因控制层路由通过而宣称所有论文已可严格复现。

### 已批准的规模化复现扩展

用户已于 2026-07-14 明确批准扩展 P1 路线。P1.7 Memory prior 调整到规模化语料、数据、执行和基准能力完成之后，避免 Memory 只学习当前单一时间序列样例。P1/P2/P3 的总体定位不变。

```text
P1.6.3  Literature Corpus & Feasibility
P1.6.4  Data Acquisition Hub
P1.6.5  Native Reproduction Portfolio
P1.6.6  Exploratory Reproduction & Delta Audit
P1.6.7  Multi-Benchmark Suite
P1.6.8  Research Workbench UX
P1.7    ExperimentMemory Prior
P1.8    Official Source Automation
```

#### P1.6.3：Literature Corpus & Feasibility

- 第一批登记不少于 50 篇高影响力金融机器学习预测论文，第二批扩展到 100 篇。
- 区分顶级金融期刊、其他高影响力同行评议来源和高影响力 working paper/preprint，不混称为顶刊。
- 保存 DOI/arXiv/SSRN/NBER 标识、来源、年份、作者、引用信号、开放获取地址、任务类型、数据和代码可得性。
- 每篇生成严格复现可行性、探索性替代方案、许可风险和 adapter 缺口。

#### P1.6.4：Data Acquisition Hub

- 前端支持用户按论文要求或自定义请求下载数据。
- 系统可根据 MethodCard 自动生成数据请求并尝试合法获取。
- 所有下载必须保存来源 URL、获取时间、许可状态、SHA256、字段映射、时间范围和失败原因。
- 禁止绕过付费墙、身份验证和数据许可；付费或不可再分发数据必须明确阻断。

#### P1.6.5：Native Reproduction Portfolio

- 第一批严格复现硬验收不少于 10 个论文 claim，扩展目标为 20 个。
- 覆盖时间序列预测、方向分类、信号回测、截面资产定价和组合决策等实验类型。
- strict 必须同时通过数据、代码 revision、模型、预处理、切分、指标、随机性、证据和结果容差门禁。
- 同一公开基准论文的多个配置只能在 claim 和协议确实独立时分别计数，并在统计中同时报告 paper 数和 claim 数。
- 原生 runner 应优先采用声明式 Native Claim Catalog；兼容补丁只能作用于固定官方源码的运行副本，并记录补丁前后哈希和运行环境。
- 论文重复实验必须冻结预期观测次数；训练中间日志与独立随机重复必须用显式观测策略区分，观测数不一致不得进入 strict。

#### P1.6.6：Exploratory Reproduction & Delta Audit

- 未达到 strict 的论文应进行科学有效的探索性复现，或生成结构化阻断报告。
- 禁止为追求覆盖率静默替换模型、编造字段或把不可执行论文标记为成功。
- 每次运行必须输出 Paper-vs-Run Delta，比较数据、特征、预处理、模型、超参数、切分、成本和指标。
- 论文假设结论限定为 `supported / not_supported / insufficient_evidence / not_transferable`。

#### P1.6.7：Multi-Benchmark Suite

- 建立不少于四类冻结 BenchmarkTask，而不是只使用当前 AAPL 周频任务。
- 每类基准至少比较三种来源于不同论文的方法，并输出统一 PredictionArtifact。
- 验证 task fingerprint、目标行、fold、预测数量、信息集、成本和指标口径一致。
- 同时报告方法相对原论文的差异，以及统一基准结果能否检验或迁移原论文假设。

#### P1.6.8：Research Workbench UX

- 前端按“文献语料 -> 数据 -> 方法卡 -> 复现配置 -> 原生/探索性运行 -> 多基准 -> 结果审计”展示。
- 默认展示结构化摘要、状态和差异，原始 JSON 仅保留为折叠技术细节。
- 用户能清楚区分严格复现、探索性复现、统一基准适配和阻断状态。

#### P1.7：ExperimentMemory Prior

- Memory 参与候选排序前，必须按任务类型、运行模式、数据相似度和协议相似度门禁。
- 历史失败、阻断和负迁移必须可降低 prior，不能只学习成功结果。

#### P1.8：Official Source Automation

- 自动发现论文官方仓库、固定 commit、release、数据页面、许可和字段说明。
- 自动生成可审计 SourceBundle，逐步替代手工 `.context.json`，但仍需人工批准进入 strict。

规模化验收边界：第一批目标是 50 篇语料和至少 10 个严格 claim，不预先保证 50 篇都能合法下载 PDF 或获得原始数据。未能合法获取或科学执行的论文以结构化 blocker 作为正确结果，不得伪造探索性成功。

- ExperimentMemoryStore 保存候选、运行结果、失败原因、审计状态和上下文。
- ExperimentMemoryStore 参与 Scheduler prior。
- ResearchAdvisor 根据相似论文、历史成功/失败实验调整候选优先级。
- PaperDatasetRegistry 增加字段映射、许可、可得性、替代数据说明。
- strict benchmark memory isolation。
- 前端增加 Memory、增强 Registry 页面，并保留 Approvals 页面。
- MethodCard diff / version history。

P1 验收重点：

- 相同研究任务的下一轮候选不再完全依赖固定模板。
- 历史失败候选能够降低优先级，并且原因可解释。
- 历史有效模型/特征只能在满足任务相似度和复现边界时提高 prior。
- strict benchmark 数据和 exploratory memory 隔离，避免错误知识传播。

## P2：搜索效率增强

- Hyperband / Successive Halving / Bayesian optimization。
- 多成本情景下的 Pareto candidate selection。
- Drift monitor 与自动再研究任务。

## P3：部署治理

- shadow / paper / live 分层。
- BrokerFacade 默认关闭 live。
- 审批 Gate、kill switch、审计日志、策略卡、模型卡、风险卡。

## 项目迭代文档治理

每次修改功能代码前，必须执行以下步骤：

1. 阅读最近几个版本的版本说明 MD。
2. 阅读 `docs/CURRENT_IMPLEMENTATION.md`，确认当前已实现能力和技术边界。
3. 阅读 `docs/PROJECT_ROADMAP.md`，确认修改没有偏离大迭代方向。
4. 判断拟议修改是否破坏复现分层、时间因果、成本真实、LLM 权力边界或人工审批。
5. 只有完成代码修改、自动化测试和必要的流程测试后，才能提交远端。

版本文档规则：

- 每个正式版本必须有对应版本 MD，记录新增功能、修复、验证结果和与大路线的关系。
- 同一版本内的小修复不再新建独立版本 MD，而是更新该版本现有 MD。
- 每次功能版本或重要修复完成后，必须同步更新 `docs/CURRENT_IMPLEMENTATION.md`。
- `CURRENT_IMPLEMENTATION.md` 必须描述当前最新版本的总体功能、完整主流程、已知边界和下一步方向。

路线变更规则：

- 如果用户提出的需求只是当前路线内的实现细化，不需要修改本路线图。
- 如果需求与当前路线存在冲突或明显改变项目定位，必须先向用户说明冲突点。
- 必须给出是否应改变方向的专业建议，包括收益、风险和迁移成本。
- 只有用户明确同意后，才能修改路线方向和本文件中的阶段目标。
- 未经用户确认，不得因为单次功能需求自行改变 P1/P2/P3 的总体目标。

## 修改原则

新想法必须先判断是否破坏：

- 复现分层。
- 时间因果。
- 成本真实。
- LLM 权力边界。
- 人工审批。
- 研究资产的可追踪性和可回滚性。

通过评估后再修改代码；只有发生用户确认的方向调整时，才修改总体路线。
