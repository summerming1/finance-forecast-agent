# Research Mission 当前使用入口（V2.5；保留B0–B5/V2.3/V2.4历史）

## 2026-12-14　研究工作区增量

首次使用建议先看[五分钟本地试用](WINDOW_WORKSPACE.md)。选择「人工单步实验」检查训练窗口，或使用「新建研究」进入既有多轮研究。

在三轴自适应新研究的 Advisor 接口选项中，“自动填写固定参数（试验）”允许省去唯一的测量参数；仍需选择所测命题和给出理由。与它配对的“同预算开发对照”适用于比较试验。两个选项均需显式选择。

## 沿已有比较取证

在新建三轴自适应研究时，Advisor 输出接口可选「研究决策 · 沿已有比较取证」。查看计划时，检查问题涉及哪两个对象、比较方向，以及行动使用已有读数、取新量或复核。新增、续接、研究包与最终模型交付沿用原流程。


## 按命题判断选择行动

新建三轴自适应研究时，在 Advisor 输出接口选择「研究决策 · 按命题判断选择行动」。查看计划时先读原命题的判断，再看下一项实验使用哪个命题和哪些证据。续接沿用父研究所选接口。


## 批次实验计划（直接检验）

自适应三轴研究可选择此接口。来源 E7[F1] 表示引用 E7 的行动必须对每个直接受测命题办理 F1。仅作动机的观察填 drives。更新旧主张时选择旧命题版本。


## 使用批次实验计划

在支持特征、窗口和模型三类改动的自适应研究草稿里，从 Advisor 输出接口选择「研究决策 · 批次实验计划」。启动后可在研究记录中对照每项行动的父方案、待检验假设和实际结果。下一次规划读取已完成实验相对父方案的变化及逐折差异，同一批已经冻结的实验按各自原计划执行。

例如，两项实验从同一起点分别添加波动特征和缩短训练窗口，会留下两条与起点的比较。总体表现、反方向的折和仍需检验的解释应分别阅读。遇到「等待 Provider」时，先检查研究的完成状态及已经发生的拟合，再查看推荐和交付。该接口的真实多轮决策仍待验收，详见[当前实现](CURRENT_IMPLEMENTATION.md)。

## 依据与实验绑定

在受支持的自适应三轴研究中新建批次时，可在 Advisor 输出接口选择「研究决策 · 依据与实验绑定」。研究包保留各假设对事实的判断及对应行动。诊断同时记录要测的量和具体问题。若计划违反实验对照或引用约束，先查看拒绝原因与已完成的起点拟合。此接口本批真实决策验收未通过。

使用“按对象选行动并引用判断”创建新规划时，空历史只允许提交新判断。已有研究只有在事实、假设版本均匹配且最近处置为已评定时才提供复用选项。若此前评定已转为暂缓，本轮可重新评定或继续暂缓。训练预期在全局或行动内声明一次。

三轴自适应新批次可在 Advisor 输出接口选择“按对象选行动并引用判断”。训练从所选父方法单轴修改。带名称的对象区分用户 Ridge 与固定 Ridge。每条评定指明事实和假设版本，行动按从 1 起的评定行号引用。训练槽可直接声明预期。正式推荐根据冻结政策产生。

如需试用按来源选择实验的作答形式，在三轴自适应证据研究的“Advisor 输出接口”中选择 **“研究决策 v7 · 选择实验依据与已测结果”**。例如，模型准备再看随机森林相对岭回归的高波动组误差时，可以找到已经出现在先前材料中的对应结果。它可以说明复核目的，改做另一项有信息的实验，或说明为什么停止。训练实验的来源和事实对假设的判断分别记录。选择会随任务保存。各版本的真实测试状态见 [当前实现](CURRENT_IMPLEMENTATION.md)。

新建任务时，选择“特征／窗口／注册模型”、证据驱动研究和自适应实验。在“Advisor 输出接口”中选择 **“研究决策 v7 · 分开填写假设判断和实验依据”**，可试用此次修补的接口。模型先说明观察结果如何改变对原假设的判断，再为下一项实验指定直接依据。例如，加特征后误差升高可以促使模型转而研究窗口；窗口试验开始前，窗口是否更好仍是待检验的问题。具备训练回执时，规划输入会显示候选窗口在每折实际多用或少用多少行。任务会冻结所选接口，恢复和显式续接均沿用该选择。实际行为验收见 [当前实现](CURRENT_IMPLEMENTATION.md)。

选择原有的“研究决策 v7：将证据判断关联到所选实验”时，沿用原先在判断记录中标明实验用途的表单。

**使用反证决策接口。** 新建研究时，选择特征／窗口／注册模型的三轴范围、证据驱动研究和自适应实验，在 Advisor 输出接口中确认 v6。任务将冻结所选接口，显式续接继承父任务接口。在逐轮结果中查看哪条证据改变了对原假设的判断，再核对下一项实验的父方法、实际操作和仍待回答的问题。下载推荐模型时，以成果页的冻结推荐对象为准。


## 2026-11-17 真实联合验收结果指针

当前结果见Current/原ER及 `docs/validation/core_research_20261117_delivery.json`：工程1320通过/2平台跳过、7串行浏览器通过；B仍NO-GO。免费保护已获用户本日确认，不再写当前待确认；旧日期状态为历史。3版本23HTTP后SSLError未知投递，整批封存，不续剩余25HTTP/第4版本。未完成真实研究闭环，不能签研究试用准入。保持既有核心收口→真实行为验收→所有者复核/小范围试用方向；本指针不改变范围、里程碑或后续权限。

## 2026-11-16 新范围：核心三工具（联合验收中）

沿用本机已确认环境启动 `.venv/Scripts/python.exe -m streamlit run apps/streamlit_app.py`，在原研究工作区新建研究。本轮无需另建应用；当前实际状态与证据只读[Current](CURRENT_IMPLEMENTATION.md)及[原ER](EVIDENCE_RESEARCH_LOOP.md)。

1. 在“允许的研究范围”显式选“核心三工具：固定 Ridge／RF＋特征＋窗口”。切换时草稿起点提示重设为登记 Ridge alpha=1；已有配置入口也可选登记RF。旧alpha=10等配置继续用原两轴范围，不能静默变成新固定参数。
2. 核对合法输入、来源和可用时点。新范围固定 StandardScaler；RF参数为80树、depth4、min_leaf5、max_features1、n_jobs1，seed继承，不进行参数搜索或导入脚本/权重。原A/B只读，本轮自动验收只使用隔离合成数据。
3. 第三步选择原证据驱动闭环和关联决策v3，先用规则演示或匹配的严格Replay检查操作。预检不训练、不调用；Adaptive最多2次规划×2槽，One-shot一次最多4槽，本Campaign总计费训练上限32含起点/对照/候选/失败，模型包refit另计。
4. 查看“问题/假设→事实→原判断/未决问题→实际行动→反馈”。每项从指定完整已接受control只改一个轴：有限生成特征、expanding/rolling504/756窗口或登记模型。改窗口保留模型/特征；改模型保留窗口/特征；删除特征不重置模型/窗口。差成绩候选可作研究control，研究结果不必有赢家。
5. 高相关只说明相关事实，不自动证明模型差由其引起；消融可检验局部改动效果，仍可能有正则等竞争解释。程序裁决冻结MAE/0.0025采用政策；模型可保留机制未决，不以文字添加子组门槛替代总体规则。
6. 浏览候选不改冻结推荐。研究包先读REPORT.html；可信模型包需显式额外refit，完整保留最终模型、生成特征、Scaler与窗口，无标签推理不重训。中断用原恢复，继续研究显式创建子Campaign继承完整方法、证据和累计成本。旧包需匹配源码/依赖，不能改hash重签或重训旧B。

截至本节写入，三工具最终联合验收仍在执行，当前免费保护待确认、本轮外部HTTP=0；`qwen4-max → kimi-k3 → kimi-k3.1-pro`是本次候选顺序，不是自动付费或产品自动换模。不得凭旧Key/余额发起Live。工程、真实LLM闭环、研究选择价值、独立金融效果和真人使用分别验收，当前未宣称后几项通过。裁剪、时间权重、新模型族及任意代码仍未开放。

## 2026-10-30 真实研究闭环收口：最终实际结果

实际状态唯一入口为[Current](CURRENT_IMPLEMENTATION.md)与原[ER](EVIDENCE_RESEARCH_LOOP.md)：A=PASS_BOUNDED，B=NO-GO，C/D未验，E/G6开放。本批已到6版本硬上限，真实调用封存；不能凭旧余额继续。精确源码/命令/exit、1205回归节点与6条独立串行浏览器、原始失败及7次HTTP账见`.research-closeout-20261030/final-report4/REPORT.html`及同目录FINAL_REPORT.json。工程限定通过不代表真实研究闭环、金融或真人验收通过；下方旧日期状态保留为历史。

1. 在原工作区新建研究，选择目标或“已有模型配置”，核对受支持起点（如Ridge alpha=10，冻结StandardScaler；不导入脚本/旧拟合权重）。
2. 选择获准数据及来源/可用时点声明；本轮自动验收仅用隔离合成数据，原A/B保持只读。
3. 在运行与预算中显式选择证据驱动与“关联决策v3”；新请求使用C3，默认完整接口及旧批次保持各自冻结格式。
4. 先预检，再明确确认运行；预检不训练或外发。规则演示、严格Replay和真实LLM必须分辨，本轮Live会话已经封存，不能靠页面保存的Key/剩余额度续发。
5. 按问题/假设版本→原事实→模型评估或明确暂缓→实际诊断/单轴干预→下一轮阅读。诊断核对工具、实际对象/参照、scope、变量与返回量，再看原问题/预期；单对象不提供配对改善。并列展示不等于自动核验科学语义。
6. 刷新、导航、只读查看和报告导出不增加LLM/fit；查看候选不会改变冻结推荐。相关pending不能用空依赖跳过。
7. 研究包先读REPORT.html，它是实验报告及证据；可推理模型包须显式额外refit或下载已登记包。旧包使用匹配运行时只读验证或BLOCKED，不重签hash、也不重训旧B。
8. 合法父研究可在同Mission显式续接新Campaign，继承完整方法、父末批证据和累计成本；不恢复已停止的旧请求。当前真实闭环NO-GO，不能把上述已实现流程当作已成功Live。

## 2026-10-29 关联决策修补与最终验收（保留此前历史）

最终完整工作区（含测试）c8080c1b10a899f0ab0b7c2411864360fe3692a73dae6fa899e4bd5e3d43a0a9；实际V3 Live完整工作区e3fd417cb4cef778d0d68ae175c0d0137167456a42666047bdf10861d338b528。生产src/apps/scripts及pyproject逐字相同；唯一后续修改是新测试临时目录d→gd、全部断言保留，当前test-fixed工作区已重生成20个packet，与实际V3保存的20个payload逐字相等，HTTP0/fit0；随后重跑完整final4/browser4/static8。独立TEST_ONLY_FIX_AUDIT确认327ZIP、145份src/apps/scripts文件及另核pyproject（共146个功能/配置条目）、30个assert AST。原完整final3失败exit1及12项定向通过均保留，不能互相替代。无新增Provider，这不是第四个功能Live版本。

1. 新建研究，选择目标或受支持已有配置；例如A的Ridge alpha=10，StandardScaler由冻结流水线实现，不导入任意脚本/旧权重。
2. 选择本批数据与来源，确认许可、可用时点、可用特征；本轮自动验收只用隔离合成数据，未重跑原A/B。
3. “运行与预算”选择V2.5特征＋训练窗口、证据驱动闭环，再显式选“关联决策 v3：证据处理与下一步”。默认仍为原完整接口；旧批次保持冻结格式，续接继承父接口。
4. 区分规则演示、严格Replay与真实LLM。预检不调用/不训练；Live须确认发送范围和当前Provider权限。每Campaign总32fit含起点/对照/候选/失败，新方法通常4fit、核实缓存0fit；模型包另行显式refit。
5. 运行后按“问题/假设版本→有来源数值→模型解释/暂缓→实际取证或单轴干预→下一轮”阅读。中文事实句只帮助核对MAE、比例/百分数、坏折和单/双对象/子视图；科学解释仍需复核。空依赖不能绕过相关新证据，拒绝整批保留，失败不是研究负结果。
6. 浏览候选不改变冻结推荐。继续研究显式建同Mission新Campaign并继承完整方法、父末批证据和累计成本，不隐藏加一次总结。
7. 研究包先读REPORT.html，包含实验过程与证据；它不是预测模型。推荐模型包需要明确额外refit或下载已登记包；旧包仅用匹配运行时验证，不重签hash或重训旧B。

隔离试验中的额度顺序切换及一次窄重分类不是产品自动换模/付费功能。最终本源工程限定工程回归通过、LiveNO-GO：真实LLM仍未完成研究闭环；独立科学/真人边界见Current，不能因JSON合法宣称稳定预测或盈利。


## 2026-10-29 实际收尾：当前操作与限制

1. 原工作区新建研究，选目标入口或受支持已有配置；A可用Ridge alpha=10及原内置组，
   StandardScaler由冻结流水线实现，不能导入任意脚本/旧权重代训。
2. 核对数据与权限；选V2.5特征＋训练窗口、证据研究协议，再在“运行与预算”的
   “Advisor输出接口（冻结于新批次）”选择“精简决策v2”。默认完整接口仍保留，旧批次不迁移。
3. 规则演示/严格Replay不代表真实LLM；Live使用启动环境Provider和明确发送同意。原生JSON
   是独立配置 LLM_RESPONSE_FORMAT=json_object，须匹配登记端点/模型/thinking；预检不调用。
   本次名单额度顺序切换是隔离试验功能，产品不会自动换模或自动转付费。
4. 预检后确认运行。每Campaign总32fit包含起点/固定对照/候选/失败预留；新方法通常4fold=4fit，
   真正核实缓存0fit，不因为“仅建议”免费。每项相对真实完整control只改一轴。
5. 查看研究问题/版本、数值事实、已记录解释和待处理证据。status操作不能改正文或自动清pending；
   依赖证据仍需评估/暂缓。结构拒绝整批生效；部分完成不是研究负结果或研究成功。
6. 浏览实验不改最终推荐。继续研究显式创建同Mission新Campaign、选完整已接受方法并继承
   父末批证据/累计成本；不自动补一次隐藏总结，也不保证每次能产生新候选。
7. 研究包解压后先读REPORT.html，它是可读实验报告及原始证据，不是预测模型。模型包需要
   独立显式refit，另计本地训练；老包需匹配源码/运行时，只读验证或BLOCKED，勿重签hash/重训旧B。

本轮实际工程通过，最终源已真实调用但闭环NO-GO：原题10/12、身份2/4，最终父未评所用
证据而被拒；模型仍会误算百分比或混淆统计范围。请以确定性数值与原始证据为准；科学解释
不能因JSON合法就采用。技术失败还需工程处理；真人只做G6理解/真实任务有用性与独立科学复核。
详细收据与边界以Current和原ER为准，未新增盈利/独立确认或后续工具能力。

## 2026-10-29 新建批次的精简建议接口

1. 起点页选择受支持起点与V2.5特征＋训练窗口；参数如alpha=10要填入模型配置。
2. 数据页确认本批数据/来源/许可及特征组。
3. 运行页选择证据驱动闭环，再显式选择“精简决策v2：按动作选择必要字段”，核对本
   Campaign总32fit及规划/HTTP预算，预检后确认运行。原完整接口默认及旧批次保持。
4. 研究页按问题/假设精确版本阅读：什么是诊断或训练事实、如何评估/暂缓、下一步为什么
   取证或改一轴。相同control与另一轴由代码完整继承，模型不能重写数字或预算。
5. 成果先读REPORT.html；技术追溯可查原始回复、请求绑定与contexts/expansion回执。
   研究包是实验报告和证据，预测模型仍需另外显式refit；查看候选不改变推荐对象。
6. 继续研究要显式新建同Mission子批次，UI默认继承接口和完整方法，保留父末批来源、
   待处理关系与累计成本；不自动重复旧失败请求、重训原A/B或清除曝光。

原生JSON需在启动服务的进程显式设置`LLM_RESPONSE_FORMAT=json_object`及已登记模型
的实际思考设置；选择新界面选项不会自动更改Provider配置或.env。GLM5.3不能关闭思考，
不能写成false。未登记组合HTTP前拒绝。当前自动验收数据均为合成；真实资料/Provider
发送仍需本批相应授权。浏览器技术测试不代替所有者与独立用户的理解复核。

## 2026-10-28 当前使用与验收边界

原两入口和研究工作区保持：配置起点→选择获准数据→预算预检→明确运行。
合法提案先维护证据/假设版本，再用原诊断或从完整control只改一轴；同Mission续接
要显式新建批次，继承方法/来源和累计成本。非法回答整批拒绝，不自动补答或再发。
本轮没有新增按钮、产品换模路由或改.env。隔离Live模型配置不是产品默认配置变更。
最终版本已实测但真实闭环未通过；未知ProxyError会话已停止，不反复点击续发排错。
当前先读中文实验报告，不启动正式真人研究验收；原A/B只读，不重训旧B。
研究包包含历史评估证据，用于实验审计；未来预测模型包仍须另外显式refit。
实际逐题/成本/未测项见Current及.evidence-iteration-20261028/REPORT.html。

## 2026-10-27 遇到“提案未通过协议校验”怎样读

提示中的路径如`$.research_update.schema_version`表示模型漏了更新协议版本；
“文本390字符，超过320字符”是字段长度，不是token额度耗尽。整个提案未被采用，
不会自动删字、补答案、再次付费调用或继续候选训练；已完成的起点/对照仍如实计费。
最多显示24项安全结构问题，修正后仍要过引用、语义和预算校验，不保证研究有改善。
可查看原实验报告；研究包是证据报告，不是直接预测模型。新研究/Live需对应授权，
不反复点击或重训旧A/B排错。旧批次不会被补造这份错误清单。

## 2026-10-24 修补后的阅读口径（实测状态见Current）

先核对总计费训练上限：本Campaign最多32，已含对照/起点/候选/失败预留，不是
另外32次研究候选fit。Scaler、predict及统计另列；新模型包显式refit额外1次。
DQ05单对象只描述每折全部/高波动/其它n及自身MAE；无参照不推断相对下降，空组未知
不填0。双对象仍看共同目标与control固定分组，正损失差表示候选更差，不代表原因已知。
相关证据按选用假设版本判断或暂缓；暂缓/末批pending是未决，不是失败或已经证伪。
本次免费Live仅发隔离合成材料：可含Scaler训练均值/尺度和固定诊断比较权重；不含
原始行情、逐行标签/预测、拟合Ridge系数、模型文件、sample_weight、真实备注/文献/Memory。
语义试点的AI初评不代替你的只读理解复核，也不证明研究选择或未来预测优于参考。

### 本轮结束后必须由真人做的只读复核

不重新开始原A/B训练，先读已有研究主线与REPORT.html，由你或未参与开发的人独立回答：

1. 当前问题/假设版本是什么？哪些是实际诊断或训练事实，哪些只是待检验解释？
2. 上一轮哪些事实支持、削弱或未区分主张？为什么下一步选特征或窗口，是否仍有竞争解释？
3. 哪些关系明确暂缓、父末批还有什么未决？已评估是不是就代表证明了原因？
4. 单对象自身MAE与双对象相对损失怎样区分？为什么最佳研究候选可能不是冻结推荐？
5. 研究报告能否直接新预测？新模型包为什么还需明确额外refit，已有包下载是否零训练？

记录原话、误解和找不到的信息，不由助手提示标准答案后代签G6。旧包若因源码/可信登记
不匹配被拒绝，保留原门禁与记录，不改hash或重训替代。实际授权、敏感资料勾选和免费
控制台设置也须由账户所有者确认；自动浏览器不能代替这些理解/授权判断。
当前免费模型已返回AllocationQuota.FreeTierOnly；没有成功语义回答，不继续发送、换模
或充值。真实LLM行为/研究价值/独立预测仍待对应新明确试验，不能据本清单判通过。

## 2026-10-23 新协议限定工程交付

证据驱动闭环已接通原双入口/worker/界面，94个新非浏览器节点和独立六模式浏览器
通过；全仓仍2既有失败、静态/并行负载边界保留，准确结果见Current/ER索引。
不要为此重训原A/B。新建研究选择“V2.5 特征＋训练窗口”，到第三步“研究协议”显式选择
“证据驱动闭环”。不选则保持旧协议，历史批次不迁移。详细当前按钮及权限见
AGENT_WORKSPACE_UI.md的10月23日段落；准确验证状态只见Current/ER索引。
研究页可读主线区分诊断、实际训练、复用、已评估/仍暂缓及假设版本；末批只新增
待处理事实，不自动再调用模型总结。显式续接时才以新预算处理父末批证据。
研究包REPORT.html是实验报告，不是预测模型；模型包须另行确认1次refit。
旧包源码兼容仍严格校验。规则演示不代表真实LLM理解/选择价值，真人复核仍开放。

### 新主线怎样读

先看“问题”，再看每个“假设版本”的原主张、适用条件和竞争解释。支持/反证引用是
可核对的来源，不是系统已经证明了原因。展开取证请求，可见原先想区分什么、三种结果
分别如何处理；再看原已接受判断及原诊断/训练数值，而不是只看解释文字的长短。
纯诊断不新造训练候选或候选MAE；单对象尾部数值只是描述自身，双对象才显示相同
control阈值/共同掩码下的相对误差，正的“候选减control”损失差表示候选更差。
低样本提醒不等于达到某个样本数便科学可靠；原因仍可未区分、证据不足或暂缓。

“待处理”按证据和假设版本分别计算，不是错误提示，也不必先解释完所有待办才研究。
末批新结果不会触发隐藏总结；显式续接后才有新的规划机会，仍须新预算及适用权限。
“最佳研究候选”与“最终冻结推荐”分开看：有小幅分数改善也可能不够替换起点。
浏览主线不会训练或调用LLM。规则演示的有限规则判断不是大模型研究理解。

## 2026-10-20 A实际试用后的补测入口

A已由所有者完成alpha=10规则演示研究，不再按下方旧“尚未操作”重复开始。
本批修复/自动补测结果为部分通过：核心路径已验证，仍有浏览器重开崩溃/旧工作区续接
等待失败，真实Live两轮未完成；当前状态见CURRENT_IMPLEMENTATION及V2.5日志§13。
中文认识摘要只解释保存的事实，不把规则模板伪称LLM推理；技术原文仍可展开核对。
新导出的研究包先打开REPORT.html阅读实验报告；它不是模型，不用于新预测。
已有旧ZIP不会被静默改写。顶部步骤按钮向前仍过原校验，返回不丢配置、不训练。
已有数据库启动可用AGENT_WORKSPACE_UI顶部的绝对路径脚本，不能换空库找回A。

修复后仍须本人只读复核：不借助助手说出上一轮正/负结果、本轮从哪个控制开始、
实际只改了什么、为什么规则选择不等于机制已证实，以及研究包/模型包/额外fit的区别。
另记录独立用户的主动时间、帮助次数及错误；自动浏览器不能代签上述理解或代表性体验。

2026-10-20文档同步：当前功能和验证状态见[CURRENT_IMPLEMENTATION.md](CURRENT_IMPLEMENTATION.md)，下一步仍是所有者对已发现问题的复核。后文带日期的旧A/B任务书和G6状态为历史，不覆盖10月15日之后的角色、推荐交付规则及已尝试状态。V2.5新任务不强制迁移原B；实际数据/资源使用按本次具体授权核对。

## V2.5操作增补（2026-10-19）

2026-10-20定向修补说明：快速试跑按策略冻结预算，One-shot只有一次规划，
一次冻结最多四槽；Adaptive最多两次，每次两槽。不是把HTTP重试算成新规划。
生成模型包前核对最终候选及窗口：504/756表示最近恰好这些成熟且合格的监督行；
扩展窗口取截至训练时点的全部合格行。确认框的快照范围/总行数不是实际训练范围；
实际asof、行数及范围见原模型包回执。关闭确认框不训练，提交后的成本不能撤销。
旧包仍须匹配原源码、依赖及包外可信登记；不是更新界面后所有旧包自动兼容。

本轮修补的手工复核（不是新训练授权）：沿用原状态库重启服务；新建表单选择
V2.5范围，来回切换后确认仍显示该范围。选One-shot＋快速试跑，只点“检查配置”，
应冻结1次规划、最多4槽、32研究fits；不要为核验预算点击开始。
在匹配源码的已完成研究中查看模型生成确认框，核对对象、窗口和快照说明后点返回，
不应增加fit。真正确认生成仍额外1fit，原B不为复核重新训练；旧包走匹配历史环境，
不改登记/hash、不复制SQLite来迁移信任。真实新研究及Live仍分别核对数据/资源授权。

原新建研究的范围中选择“V2.5 特征＋训练窗口”；原两个入口继续使用。
每项从完整实际控制只改特征或窗口，窗口为扩展/504/756，固定原MAE门槛。
第二轮实际认识更新与事前预期分开；详情显示合格/选中行和实际拟合回执。
模型包显式额外fit一次，保留最终窗口和特征；浏览不改变冻结推荐，下载/推理不重训。
完整配置/比较/操作与权限见唯一[V2.5合同](V2_5_METHOD_RESEARCH.md)第8节。
工程和最终回归状态只见CURRENT_IMPLEMENTATION；G6仍为已尝试有问题待本人复核。


## V2.5.0使用范围与实测状态（2026-10-19）

已批准原工作区两轴方法研究，实际可用状态见CURRENT_IMPLEMENTATION；施工合同V2_5_METHOD_RESEARCH.md。仅在隔离合成库工程验证，不对原B重训或代签。正式操作见下方步骤及唯一合同第8/9节；下方原G6与试用失败保持真实历史。


V2.5本地使用：
1. 在仓库根目录运行`.venv/Scripts/python.exe -m streamlit run apps/streamlit_app.py`，进入原工作区。
2. 新建研究选择V2.5特征＋窗口范围，再选原两个起点之一。新profile的研究模型为受支持Ridge；已有配置须通过预检，不能代理成另一模型。
3. 加载获许可输入及来源元数据，核对来源/预算/起点；本轮可复现证据用simulation_only，不能因此称真实数据试用通过。规则演示不是实际LLM研究理解。
4. 研究页按实际control看单轴改动和第二轮认识更新，详情核对合格/选中行与拟合回执。分数差或未推荐不自动失去控制资格；认识文字不覆盖数值结论。
5. 成果页默认是冻结推荐。其他候选包必须显式选择并核对ID；新包额外1fit，已有包下载不训练。继续研究新建Campaign并继承完整特征和窗口，不改原研究。

最终四模式浏览器和59项V2.5用例通过，完整回归仍有2项历史失败；原始记录与未测边界见V2.5日志§9。G6仍待本人复核，不自动邀请目标用户或调用真实Provider。


## 当前操作：先看推荐，再下载（2026-10-15）

“研究”页先读结论和各轮“从谁开始／实际改动／为什么尝试／比较结果／后续实验”；同轮先冻结计划，不代表按列表顺序接着修改。局部观察与开发筛选在展开区分别解释。MAE只用保存的评价目标，不是对所有监督样本算误差；诊断缺失仍明确显示，不能当通过。

“成果”页默认只看最终推荐、研究包和推荐模型包。实验页选择R1·C2查看，不改变推荐R1·C1的主要交付按钮。已有登记包直接下载，不训练；没有包才提示额外训练1次。需要其他候选时，展开“其他候选模型包”，核对该按钮与确认框中的候选ID和非推荐提示。旧批次没有冻结推荐时不自动选最好分数替代。

B已有R1·C1和R1·C2交付记录应保留；本次本人复核无需再训练。先核对主要交付对象，再下载已有推荐包。A仍是Ridge alpha10的独立配置起点任务，不是外部旧权重导入。以下旧交互说明按本节更新；工程自动化不替代本人理解反馈。

## 2026-10-15：B只读复验后再开始A

当前真人试用的命名是 **A有模型配置（Ridge alpha=10）/B无模型**；下方10月14日技术预演任务书曾反向使用A/B，属于历史记录，不用于当前角色。不要把技术预演的alpha=2带入本次A。

更新页面后先打开原B批次`persistent-b9a0a4e59a324fb18a35604b`。研究/成果页可展开“MAE怎么算？相对谁改善？”；研究过程默认展开，先看实际改动、父候选与控制、结果，再看原始依据。泛化模板不会自动变成具体机制解释。研究起点诊断固定对象，不随右上角候选切换。

生成模型包按钮明确表示重新训练；确认框列出额外1次本地fit、数据范围及不产生新样本外证据。已有包只需下载；B复验不需再次训练，可以打开确认后取消。研究包不是模型包，下载模型不迁移跨机信任。

本次B先前已听过助手解释，修改后的只读复验仅验证可用性，不算首次理解测试。之后A另建独立Mission/Campaign，原状态库/曝光不换；先阅读角色资料，再核对受支持配置起点，不上传旧权重。两入口预算/模式沿用批准范围，新训练须操作者明确提交。A与旧B不在同一UI版本，不能直接把体验差异归因于入口。实时允许模式仍deterministic，Live另批。

## 2026-10-14 试用准入：先技术验证，再主持人本人预演

本轮仅允许规则 `deterministic`；没有新的Live授权。已有模型入口接收受支持的**模型配置**，不导入权重、Notebook或任意脚本。所有结果为开发证据。不要把助手技术预演记为真人记录。

最终技术收据已取得（1bdcace源码）：G0—G5限定路径通过，G6主持人本人预演尚未提供。**可以开始主持人预演，但还不能宣布邀请目标用户GO。** 原两项权限/native资产失败不影响已实际验证的本机Ridge路径，未被改写成PASS。G6通过且没有新阻塞后，可邀请1—3名真实量化研究用户做规则工作流试点；不要求先有目标用户验收才允许招募。

本机已验证的状态库为`.pr14b/runtime.sqlite3`，不是生产库；不要复制SQLite到另一机器来冒充信任迁移。以下启动不会占用之前的8507端口，也不修改全局环境（若8514已使用，另选空闲端口）：

```powershell
Set-Location 'D:/AI Agent/finance_forecast_agent_v1'
$env:PYTHONPATH='src'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:FFA_WORKSPACE_STATE_DB='D:/AI Agent/finance_forecast_agent_v1/.pr14b/runtime.sqlite3'
$env:FFA_WORKSPACE_PROJECT_DIR='D:/AI Agent/finance_forecast_agent_v1/.pr14b/goal'
$env:FFA_WORKSPACE_TENANT='default'
.\.venv\Scripts\python.exe -m streamlit run apps/streamlit_app.py --server.address 127.0.0.1 --server.port 8514 --browser.gatherUsageStats false
```

从全部研究选择已完成任务；goal项目`project-899bf0c7ec7913f13e37`、Campaign `persistent-5677915a1a56aa0b7547dac8`；已有配置项目`project-9309608c8e8d290a622b`、Campaign `persistent-ce9fd0eb0b1346a07bcc573c`。对应配置/预检、研究包、模型包路径在`.pr14b/receipt.json`与`goal-configuration.json`、`provided_start-configuration.json`。这两个任务可用于只读熟悉界面，但**不能把助手已完成的任务当成本人预演**；主持人还需明确创建并提交一个自己的新任务，记录新的ID和实际操作。不要重置现有库或重复点击提交同一任务。

短任务书（不提示必须选哪个实验或必须改善）：

- A：我没有现成模型，想在这份已获准的真实SPY开发数据上检验价格收益表达是否有用，按固定MAE完成一次预算内课题。
- B：我已有受支持Ridge配置（本轮验证alpha=2、base_lags），想在模型、标签、切分和参数不变的条件下检验价格特征改动；不是上传模型权重或Python。

两入口的验证配置均为SPY/daily/next-session return、price_features、diagnostic_mode=on、Adaptive Batch、deterministic、seed42、2轮×每轮2槽、32研究fits上限。A起点Ridge alpha1，B是独特alpha2；实际研究消耗24/28 fits、9/10 attempts、各2逻辑规划、3实际槽/4预留槽；各显式refit1次另计，HTTP0、费用未知null。两个真实任务的研究包合计19份预测/95成员复算通过；各4004行原始无标签价格输入的新进程输出一致。这是交付可用性验证，不是把删除标签后的历史数据称为样本外表现。

失败处理：预检失败时不提交；等待/暂停时先看原Queue状态，保留失败任务、ID和错误，不清库或自动重提；合同/source不匹配要用原版本或明确新任务，不改hash；包或可信加载校验失败立即停止该交付，不绕过登记；只读操作若增加HTTP/fit，将其记录为新阻塞，不邀请用户。Live仍需另批模型、发送范围和费用/HTTP/token/timeout上限。主持人不替目标用户做核心操作，不预告哪条特征应获胜，帮助与代操作需记录。

现有获所有者确认的输入为 `inputs/spy_chart_2010_2025.json`，SHA256 `0bb0896126adb0393f34ae09b90487cb501b2c6aa681a66d2a8f02348669036b`，配套本轮来源/权限声明 `.v24p14/real-source.json`。原始4024行，价格DSL监督3959行（2010-04-07至2025-12-30）；不是原5fb282验收输入。所有者确认不等于独立许可审核/再分发许可，也不证明point-in-time。

技术验证脚本（仅针对已授权本地开发计算，每次必须新的输出目录；两入口各最多32研究fits，显式refit各1次；无外部Provider）：

```powershell
$env:PYTHONPATH="src"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
.\.venv\Scripts\python.exe scripts/verify_v24_trial_admission.py --output-root .v24p14/my-new-rehearsal --raw inputs/spy_chart_2010_2025.json --source-metadata .v24p14/real-source.json --expected-sha256 0bb0896126adb0393f34ae09b90487cb501b2c6aa681a66d2a8f02348669036b --allow-local-development-compute
```

这会调用原工作区接口、真实后台worker、原evaluator及可信注册，生成两入口配置/预检、逐阶段失败或通过收据、研究包复算和新Python进程无标签预测。它不会启动浏览器，也不是主持人签字。实际浏览器收据另列。失败不要删目录重试，不要换空库恢复旧研究。

主持人预演前，从本轮最终收据核对**已实际验证**的项目、状态库、源码及输入；仅在那个隔离技术验证库中重开对应任务，不替换原生产/历史数据库。先确认没有活动任务需要原版本恢复。使用下方原启动命令，环境变量 `FFA_WORKSPACE_STATE_DB` 和 `FFA_WORKSPACE_PROJECT_DIR` 应精确指向所选收据路径，不能照抄未验证占位路径。

本人操作清单：

1. 记录身份为主持人/所有者、日期、机器、源码/数据hash、实际模式；开始计主动操作和等待时间。
2. 分别核对“只有目标”和“已有配置”的真实SPY任务、固定MAE/0.0025、可变价格DSL、预算、曝光。检查配置应0HTTP/fit；有明确权限后才提交新计算，不重复提交已有任务。
3. 阅读实际候选公式/diff/parent/control、四项事前判断和单列实际反馈。J新训练缺字段会拒绝；R/D/Random/旧记录不补造理由。缓存不自动意味着事后；未知形成时点明确显示，重复不新增发现。
4. 说出最佳研究候选、起点、冻结推荐、最佳可用模型的差别；负结果不等于“市场无信号”，贡献消融支持不等于推荐更差模型。
5. 记录fit/attempt/HTTP后切换两个已完成候选、刷新、新浏览器context重开、阅读公式及已有包，核对零增量。需要模型时明确refit，额外1次另计；只在原可信主机加载无标签历史，下载不迁移信任。
6. 记录一次帮助/卡点或明确“未遇到”；本人填写理解结论及是否完成。未测分钟数留null，不能由助手推断。G6未完成前不邀请目标用户。

真人记录表（空白不是PASS）：操作者匿名ID/角色；目标环境；原问题和入口；源码/配置/数据/项目/Mission/Campaign；完成与失败步骤；主动分钟、等待分钟、帮助次数（默认null）；上述四类结果和规则/Live、开发/确认、研究包/模型包的本人解释；包/模型ID及实际后续使用；主要阻塞；本人确认。主持观察、用户原话与系统事实分开记录。1—3人试点仅找阻塞，不报告代表性满意度或预测优势。

**准入状态以CURRENT_IMPLEMENTATION和最终G0—G6收据为准；本清单不是已经GO。** Windows symlink权限、原DLinear fixture、5fb282、A/L、47目标负确认及Live/金融边界继续单列。

## 2026-10-13 S0—S4所有者试用步骤

这是待真人执行的清单，不是助手代签用户验收。沿用下方已核实的原数据库/项目；旧活动任务需要原源码合同，不改hash恢复。启动：

```powershell
.\.venv\Scripts\python.exe -m streamlit run apps/streamlit_app.py --server.address 127.0.0.1 --server.port 8507 --browser.gatherUsageStats false
```

1. 新建研究→受控价格特征→有使用权限的现有SPY开发数据→规则演示→Adaptive Batch→诊断可见。预算2轮、每轮2槽、32 fits；模型/参数、主MAE/0.25%只读。不把模拟JSON称为行情，不选择Live完成本清单。
2. 预检确认0 HTTP/fit，再明确提交。完成后看研究页：实际问题、仍未区分的竞争解释、剩余预算及能力缺口。少提候选/保留起点可以合法，不要求用满预算或出现赢家。
3. 实验页切换两个实际完成候选，核对完整ID、公式/diff、parent/control、可见依据、问题、优先理由及事前反馈分支。实际反馈另列；确定性收尾没有第三次模型调用。R/D或历史记录缺四项字段时显示参考设计，不补理由。
4. 三轴分别为预测来源`new_execution/cache_reuse`、有限分析分类`first_valid_analysis/first_valid_derived_analysis/known_or_reverse_comparison`、数据证据层级`simulation_only/historical_development_only`。缓存首次统计不增加预测；事后探索不追称事前验证。贡献消融通过可能代表删除后更差。
5. 成果页核对最佳研究、用户起点、冻结推荐、最佳可用及选择原因。未过主门槛仍保留候选MAE；保留起点不说明它胜过固定对照。Ridge平方损失训练与MAE筛选不同，不能据此擅自更换目标。
6. 记录fit/attempt/HTTP，刷新、切换、关闭并用新浏览器context重开同一项目/批次，读公式并下载研究包；计数应不变。核对包内`campaign.json`、`observations/`、`contexts/`及`diagnostics/recommendation.json`与页面一致。
7. 需要可推理模型时才显式refit，额外1次另计；保持原可信注册和无标签raw推理路径。解释JSON不是模型，复制ZIP不迁移信任。

请反馈：身份、主动操作分钟数（未测null）、完成步骤、帮助次数、误解/失败、包ID、再次使用意愿和一项真实阻塞。助手演练、所有者、独立用户分别记录。尚无真实阻塞时，下一训练工具选择暂缓；本轮不自动启动窗口、权重、组合、知识接入、V3-P或付费实验。

## V2.3 受控价格特征：真人试用清单

默认Agent工作区使用原`apps/streamlit_app.py`。启动前按`AGENT_WORKSPACE_UI.md`核对原状态库与活动任务，不迁移空库、不替换旧数据或强改恢复合同。以下是操作清单，不是已完成的真人验收；助手浏览器测试不能替代你的反馈。

1. 新建研究，在“允许的研究范围”选“V2.3 受控价格特征：生成有限公式”。不选旧的“只组合现有特征组”。起点可为默认Ridge或受支持配置；模型、参数、seed、内置组随后固定。
2. 选择合法冻结SPY Yahoo JSON，至少1074个完整日频价格session。新模式不接受CSV/Parquet、成交量或ext特征；旧模式继续支持原受控BYO。至少保留滞后收益，核对数据使用权限。
3. 首次建议“规则演示”+Adaptive Batch+自定义：1轮、每轮2候选、20 fits；若独特起点需额外4 fits，可明确设24。最多2轮/每轮2项/32研究fits。One-shot只能1次规划、最多4槽，建议32 fits；Random选择规则来源，无LLM。快速试跑的One-shot仍最多4槽，其余最多1项，不保证必然完成。
4. 点“检查配置”：查看W64、数据范围/hash、模拟或历史开发标记、规划上限及文献三项能力。这里应为0训练/0HTTP。受限公式可能只能导出审计包，不能生成完整ModelBundle；事前确认。
5. 明确开始后等待后台完成。在实验页分别选两个实际训练完成的候选，核对完整ID、只读实际公式、diff、列顺序、回看长度和反馈。切换/刷新/新浏览器重新打开同一项目/批次不能新增fit。
6. 导出研究包；若需要可推理模型，选择目标候选并明确refit，额外1次训练单列。切换候选不应仍显示别人的模型包。新包接收无标签`timestamp, spy_adj_close`日频历史，至少L+1点，末行保留；缺交易日/NaN/不兼容环境/无包外原登记都会拒绝。下载ZIP不等于跨机信任迁移。
7. 需要再研究时先看续接预览：继承完整父公式、保持原批次不变、新预算另计。它不是免费resume；Replay不能直接沿用父映射。预算不足或提案无效时可以合法停止，不自动补提案。

请反馈：实际操作者（所有者/独立用户）、用时、卡住的步骤、能否解释“规则/Live/Replay”“开发证据/独立确认”“研究包/模型包”区别、是否成功导出再使用。没有操作的项写NOT_RUN。Live需要你另外确认真实调用和资料外发；本清单不自动授权收费。

2026-09-30补充核对：研究页“结果角色”中的最佳研究候选与最佳可用模型可能不是同一个；候选不如对照也是合法结果。没有已完成候选时应明确“未评估研究效果”，不能拿对照当新成果。候选详情先显示可读公式，展开“原始AST”可核对窗口和操作符；只读切换不得新增fit。价格模式评价政策固定为MAE/0.0025/development_only，不能从高级参数调低门槛。旧Campaign源码合同变化后不强行resume；使用原版本读取旧证据，或明确新建Campaign。

用于工程模拟的Yahoo来源JSON可显式声明`{"provenance_type":"simulation_only","provider":"simulation_only"}`并在“来源元数据”选择；不得给真实历史数据贴模拟标签来规避曝光，也不得把模拟价格称为真实行情。默认历史价格只属于开发证据，新DSL协议当前禁止独立确认。

## 既有B0–B5入口

当前状态见 CURRENT_IMPLEMENTATION.md。首次选择“我只有研究目标”，再选择中英文SPY日频下一交易日收益模板。选择本地合法数据、允许特征与预算，无需先填模型JSON或找论文。已有起点用户选择内置模型及参数；它不会替换固定对照，独特起点会增加训练成本。

已登记项目可从“Previously registered input / 已登记输入”选择原请求中的数据，再核对来源、时间段、hash和曝光；不会自动下载、切换Live或把原数据变成未暴露。快速试跑仅安排一轮一个候选，按固定fold数、基线及独特起点计算fit上限；自定义仍可用。数据和其他合同仍须通过原预检，预设不保证有效提案或人民币费用。

“Task-matched materials / 任务匹配资料”仅按审核库task_id精确匹配、最多取前三条，不是论文效果推荐或语义搜索。没有文献也可开始。

完成后打开“Compare selected candidate / 当前候选对照”。角色列区分固定对照、用户起点、当前候选及best_observed；只有实际Manifest中的任务、数据、切分、目标行和评价口径一致才给出MAE改善比例及分折差值。正的relative_mae_improvement表示误差降低，不等于达到开发门槛。配置diff参照parent，而每项指标比较另列reference_candidate_id；联合修改不构成单因素因果证据。

续接预览显示冻结父候选、数据、继承配置、Advisor模式、新预算和父费用。下方按钮明确创建新Campaign，不是resume；新ID在提交后显示。预览/切换不fit，新增训练另计。Replay不能直接复用父映射。网页工作流提示是确定性操作指引，不是假装LLM提出的新研究假设。

选择“固定模型，只研究特征”时，模型、参数与seed不可改变。外部CSV/Parquet表单记录来源、许可声明、列映射、特征可用性及至多一个操作者审核的数值特征；这些声明不等于系统证明没有前视泄漏。不支持任意脚本/模型文件。高级JSON仍受相同校验。

已完成任务中选择“Research candidate”，核对模型与证据状态，再明确点击refit。下载包始终显示当前候选与refit ID；切换候选不会自动训练，也不会把旧候选的包标为新候选。刷新后可从数据库重新读取refit记录。复制包不自动迁移另一机器的加载信任。

以下保留既有流程说明；与旧界面标签有差异时以上述B2入口为准。

# 当前 Focused Research Mission 使用说明

权威能力状态见 `CURRENT_IMPLEMENTATION.md`，外部补测见 `CODEX_V22R_REMAINING_VALIDATION.md`。以下是 R6 的单机研究工作区，不是自动交易平台。

## 1. 更新与安装

先检查 `git status --short`，保留本地修改；在 `feat/mission-research-v2` 执行 fetch / pull --ff-only。已有运行先完成或取消；代码/依赖/数据合同变化后不能直接恢复旧Campaign。

```bash
python -m pip install -e ".[dev,ui,byo,benchmark]"
```

选定**原来受控的权威状态库**。新项目可以首次建立；已有项目不要通过换空库丢弃暴露、模型信任及运行历史。Linux示例：

```bash
export FFA_WORKSPACE_STATE_DB=/absolute/path/to/controlled/runtime.sqlite3
python -m streamlit run apps/streamlit_app.py
```

Windows PowerShell示例：

```powershell
$env:FFA_WORKSPACE_STATE_DB = "D:\YourProject\runtime.sqlite3"
python -m streamlit run apps/streamlit_app.py
```

路径是操作者配置，不能取自上传包。启动后打开侧栏 **Focused Research / Research Mission**。仓库不提交真实原始输入、密钥、客户数据或状态数据库。

## 2. 一个普通研究例子

问题：在固定的SPY日频下一交易日收益任务上，检查波动率或动量特征是否改善Ridge基线。不是询问明天买卖什么。

在“Advanced settings”选择本地项目目录，提供冻结的Yahoo原始JSON及可选source metadata。没有数据时明确阻断，不自动生成假行情。选择deterministic先验证工程；live需要操作者已有合法provider环境配置；replay必须匹配不可变call_id。

模板使用 `Improve SPY next-session return prediction` 或 `改进 SPY 下一交易日收益预测模型`。研究备注可以补充想检查的问题，但不会自动扩成新任务、改变MAE阈值或权限。

起点基线示例：

```json
{"model_family":"ridge_regression","model_params":{"alpha":1.0},"feature_groups":["base_lags"]}
```

允许特征选base_lags、momentum、volatility；例如3轮、每轮2候选、40次fit预算。任务摘要与数据/证据等级核对后点击 **Start research mission**。页面立即关联Mission和后台队列；基线及研究在子进程运行。停止可能早于上限，未改善或重复耗尽也是合法结果，不会一直搜索到出现赢家。

## 3. 查看、恢复、审核和带走成果

Overview显示实际执行状态和研究结论；Research history区分训练与stop/diagnose/review动作。Candidate detail可切换基线/候选，查看真实配置、diff、Feedback和预测引用。切换、刷新、关闭后从已登记project/campaign URL重新打开不会触发重训。历史selector能重开任务。相同表单的重复点击复用提交，主动再做一次请先点击 **Prepare a new intentional repeat**。

遇到request_review，页面显示冻结请求；批准/拒绝后点击恢复，不能在批准时修改标签或评价。中断后Refresh status检查stale进程，再Resume；活着的子进程或错误合同会阻断，不强行重跑。取消先持久化，旧worker不能覆盖取消状态。

**Prepare ResearchPackage → Download ResearchPackage** 导出带索引和哈希的研究证据。包包括Mission、Campaign、计划、预测、Manifest、Feedback、事件、失败和外部来源。可以独立读取逐行预测复算指标。

**Refit selected model and register bundle → Download ModelBundle** 显式训练并登记一个已接受候选。这个操作不是最后一个fold estimator的复制，不自动推广/部署。模型包在原环境加载需要同一个包外可信状态库；复制到另一台机器不自动授予信任。新环境迁移尚需审核，不要改trusted字段绕过。

当前选中候选是详情、显式refit和下载的唯一来源。核对 **Research candidate** 的候选 ID、模型和特征后，再点击 **Refit selected model and register bundle**；查看或切换候选本身不触发训练。下载仅对应当前候选已登记的 refit 记录，旧包仍保留原 candidate/refit ID，不会重新标成新候选。可以核对 `bundle.json` 的 `candidate` 和 `feature_columns`，但包内字段不能替代包外可信登记。

## 4. 一个受控BYO例子

用自己的同任务表格增加一个已经审核的数值因子`ext_signal`。选 **Controlled CSV / Parquet**，填写文件路径和数据合同；不接受任意Python、notebook或已有陌生pickle模型。基线仍是内置Ridge/RF/GBDT。

表格至少有timestamp、decision_time、label_start_time、label_end_time、label、已声明的研究列；日期必须是连续的真实XNYS session，标签区间必须精确对应下一session。base_lags为return_lag_1至return_lag_5。可提供spy_adj_close和next_adj_close复算收益。实际到达/可用时刻用另外的timezone-aware列，不把日期当供应商实测时刻。

合同的关键增量示例（在页面已有合同上追加，不省略原feature_columns和availability）：

```json
{
  "name":"ext_signal",
  "version":"1",
  "reviewer":"local_research_operator",
  "source_description":"Describe the actual reviewed numeric factor and availability",
  "review_status":"approved",
  "available_at_column":"ext_signal_available_at"
}
```

将该对象加入reviewed_features、ext_signal加入feature_columns和feature_availability；有available_at_column时表格必须提供该列和decision_at，且可用时刻不晚于决策。没有逐行可用时刻则只标用户声明，不声称无泄漏。真实外部数据默认external_unknown；simulation_only仅用于明确的模拟数据，不允许自报sealed。

选择允许特征中的external_numeric，启动相同研究流程。系统必须在实际矩阵/Manifest中出现ext_signal，不只是报告里写了它。Data/provenance区分已核对交易日/标签时序、供给价格复算、最后标签未核验和特征因果未证明。

## 5. 模式与证据边界

- deterministic：实际规则Advisor，适合工程/快速演示，不是真实LLM质量。
- live：真实provider提案，数值和权限仍由代码裁决；必须保留调用与cost未知值。
- replay：按固定prompt/call_id读取校验过的响应，不重新请求provider；prompt/schema变更要新录制。
- 同期历史SPY是development。无改善只针对实际完成的搜索范围；不能推断市场不存在任何有效信号。
- 确认授权是可信操作者的独立接口，不在普通研究按钮里执行；没有合法封存数据就不能取得真实独立确认。

研究路线下一步是补真实LLM/用户/跨平台证据，再决定是否批准V3。当前没有定时前瞻记录、正式标签成熟生命周期或自动交易。

---

## 历史广度平台操作说明（保留，不代表R6主线已重跑native验收）

# Finance Forecast Agent 前端使用指南

## 启动

```powershell
conda activate finance_fa
cd "D:\AI Agent\finance_forecast_agent"
$env:PYTHONPATH="src"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -m streamlit run apps/streamlit_app.py
```

打开 `http://localhost:8501`。页面侧栏显示“LLM API 已配置”只代表环境变量已加载，不代表任何论文都能自动 strict；已有 MethodCard、Replay、多基准和结果查看不会重复调用 LLM。

## 七阶段流程

```text
1 文献语料 -> 2 数据准备 -> 3 方法卡审核 -> 4 复现配置
-> 5 原生/探索运行 -> 6 多方法基准 -> 7 结果审计
```

### 1 文献语料

“本地文献”用于选择 `papers/local` 内的 PDF/TXT/MD：

- 使用已有方法卡：零 LLM 调用，直接进入审核。
- 复用已有，仅新文献调用 LLM：推荐日常使用。
- Replay 回放：使用本地 fixture，适合回归测试。
- 全部重新调用 LLM：重新付费提取并保存 fixture。
- 规则兜底：只验证流程，不可当严格方法卡。

“规模化语料”展示 86 条论文记录、56 份本地开放 PDF、来源层级和任务统计。复现覆盖账本中的状态含义：

- `strict_verified`：论文数据、协议、代码、指标、证据和结果容差均通过。
- `exploratory_executed`：已绑定论文方法卡并在兼容冻结基准上真实运行；不是原生复现，也不是 strict。
- `blocked`：全文、数据、任务 adapter 或模型 adapter 缺失。

“逐篇探索与阻断聚类”是当前正式账本：原 28 个 candidate 已全部变成 `exploratory_executed`，另有 58 个结构化 blocker。“全文根因 36→30”不等于总 blocker 减少；六篇仍等待方法、协议或数据闭环。“P2 进入门禁”同时显示 strict 论文数、实验类型、数据域和 false-strict。

展开“受限范围科学验收”可查看三类纵向范围、held-out 规则、十一项通用 strict 门禁、逐篇失败门禁和 blocker。这里最适合回答“为什么仓库能跑却不算严格复现”。“实验追踪与数据版本”显示当前 MLflow database URI 和 DVC remote 状态。

SourceBundle 表只代表仓库候选、commit 和许可审计。未经人工确认论文-仓库身份及数据来源，不会进入 strict。

### 2 数据准备

“人工请求”可以获取 Yahoo、FRED、Kenneth French 或可信开放 HTTPS 数据。填写 Dataset ID、代码/序列、日期和预期字段后点击“获取并校验”。

“按 MethodCard”会从当前卡推导请求：开放数据会尝试获取；CRSP、Compustat、WRDS 等受限数据只生成 blocker。“数据合同”把已获取快照绑定到论文，人工确认许可、市场、频率、时区、交易日历、字段映射、数据可用滞后和 point-in-time 状态。“获取记录”展示状态、字节数、缺失字段和错误。

### 3 方法卡审核

依次确认预测目标、资产池、频率/horizon、数据、预处理、模型、超参数、时间切分、回测/成本、指标和论文报告值。EvidenceSpan 必须能回到原文或固定 revision 的主资料。

审核页先显示 MethodCard v3 的独立 claim，再显示证据图。每个 claim 单独绑定数据、市场、频率、horizon、模型、指标、论文值和 EvidenceNode。“批准”不等于 strict；若后来发现模型语义冲突，历史批准会自动失效。`section=unknown` 的旧证据可用于探索，但不能支撑严格门禁。保存版本会写入不可变 history，不覆盖原抽取卡。

### 4 复现配置

ReproductionPlan 对每个条件字段记录值、来源和证据：

- 论文证据：原文明确报告。
- 官方实现/数据证据：固定 URL、commit 或 SHA256 的主资料。
- 人工假设：补足论文缺口，只能 exploratory。
- 基准统一值：由 BenchmarkTask 固定，只能 benchmark adaptation。

“执行就绪”表示字段可运行；“Strict 就绪”还要求全部 strict 条件由证据支持。保存并勾选执行确认后才能进入下一步。纯预测不强制成本；信号、资产定价和组合决策按实验类型要求额外协议。

若发现 SourceBundle，页面还会要求人工确认论文-仓库身份、发表日期、commit 日期、代码许可与数据许可。只有 SourceApproval 与 DatasetContract 都和 v2 Native Claim 的 commit/hash 一致，strict 源码/数据门禁才通过。

### 5 原生/探索运行

系统根据 MethodCard、数据可比性和 ReproductionPlan 判定层级，用户不能用下拉框强行把 exploratory 改成 strict。

页面现在从 Native Claim Catalog 读取官方复现任务。选择 DLinear 或目录中的 Autoformer、FEDformer、ETSformer、TimesNet、iTransformer、Non-stationary Transformer、FiLM、SCINet、LSTNet、Koopa、MTGNN、SAMformer、PatchTST、Informer、Pyraformer 后，会先显示数据领域、冻结数据、官方源码、方法卡/计划、论文值、预设容差和已有本地值。四类静态门禁全部通过后才能运行；运行完成不等于 strict，结果还必须满足观测次数和论文指标容差。SAMformer 需要先按 `environment-samformer.yml` 创建独立环境；ETTm1 的能源 claim 只计入总 strict，不抵扣金融数据目标。

官方 claim 使用通用 runner。第 5 步默认只显示当前论文自己的 claim，不再把 Catalog 中另一篇论文的任务误当作当前论文复现；“浏览 Catalog”是明确的跨论文审计模式。没有 claim 时，Native Claim Compiler 会显示 source、data、command、environment、metric extractor 等缺口并保存草案，绝不会直接升级 strict。若模型能映射现有 MethodAdapter，可在第 6 步进行 benchmark adaptation，否则进入结构化 blocker。

Catalog 原生训练默认提交后台任务。页面关闭后 worker、日志、断点和任务状态继续保留；重新打开可查看 `queued/running/resumable/completed/blocked/cancelled`，也可以取消。Native 与 benchmark 报告都会生成统一 run lineage，记录 Git SHA、环境和输入/输出 hash。

同批多个研究任务会先读取 ExperimentMemory，再按任务/协议相似度、历史成功、失败和 blocker 计算优先级。后台任务表中的“优先级”和“调度理由”说明为什么某篇先运行；默认单 worker 会在前一项结束后自动启动下一项。

长任务会在最终报告旁保存 `.partial`。页面出现“继续所选官方协议”时，说明已有可恢复运行目录；FiLM/FEDformer 还会在每个论文内部重复结束后保存 RNG 边界。已有 strict 报告无需重复运行。

### 6 多方法基准

“AAPL 单一基准”适合快速选择两张以上已批准卡。“四类冻结基准”一次运行：

1. SPY 下一日方向。
2. SPY 未来 5 日波动率。
3. BTC-USD 下一日收益。
4. EURUSD 下一日收益。

四个任务和方法从 Benchmark Registry 声明文件加载。比较前先检查 market、asset class、frequency、horizon、estimand、information set、execution 和 cost basis；不相容方法会进入 excluded 列表。系统再审计相同 task fingerprint、fold、目标行和预测数，并输出 Paper-vs-Run Delta。统一基准比较的是迁移后的方法，不是五篇原论文严格复现。

### 7 结果审计

先看状态和结构化表，再按需展开 JSON：

- 原生结果：论文值、本地值、协议一致性、容差和 strict 门禁。
- 单一基准：排行榜、方向区间、朴素基线、统计结论。
- 多基准：任务级最佳方法、假设迁移结论和八维 Delta。
- Memory prior：同任务成功次数、历史指标、失败率、blocker 和推荐理由。
- Candidate ledger：28 篇逐篇探索的 benchmark、模型、指标、适配任务结论、原论文可迁移性、MLflow run ID 和 Delta。

论文假设只能是 `supported`、`not_supported`、`insufficient_evidence` 或 `not_transferable`。共享任务和原论文不一致时必须使用 `not_transferable`。

## 路径 A：验证 DLinear 严格复现

1. 在文献语料选择 `arxiv_2205.13504.pdf`，使用已有方法卡。
2. 方法卡审核确认 DLinear、Exchange-Rate、336 输入、96 输出、70/10/20、MSE `0.081`、MAE `0.203`，保存“批准”。
3. 复现配置确认所有 strict 字段均来自论文或固定主资料并保存。
4. 原生/探索运行点击“运行官方协议复现”。

## 路径 B：运行 Catalog 中的官方论文 claim

1. 进入“文献语料”，点击“刷新复现覆盖账本”，先查看“官方原生 claim 进度”。`ready_not_run` 表示静态门禁通过但还没有真实结果，不能计入 strict。
2. 进入“原生/探索运行”，在“选择官方原生复现 claim”中选择模型。
3. 核对论文 claim、论文值、冻结容差和四项门禁；已有通过报告时页面会直接显示状态。
4. 仅在确实需要重跑时点击“运行所选官方协议”。系统会在短路径运行副本中应用已登记的语义不变兼容补丁，官方 archive 和 entrypoint 本身不会被修改。
5. 进入“结果审计”，先看指标表和三项门禁；命令、环境版本、补丁哈希与日志只在“技术详情”中展开。

首次在新机器运行前，在 Conda 环境执行：

```powershell
$env:PYTHONPATH="src"
python scripts/configure_tracking.py --project-dir projects/finance_agent --dvc-remote-url "D:\your\dvc_remote"
python scripts/reconcile_tracking.py --project-dir projects/finance_agent
python scripts/fetch_native_sources.py --verify-only
python scripts/build_native_exchange_catalog.py
python scripts/run_native_claim.py --all --audit-only
python scripts/run_native_claim.py --all --skip-passing  # 可能运行数小时，只在需要批量补跑时使用
```

若 `--verify-only` 报缺少源码，去掉该参数即可按固定 GitHub commit 下载、校验并解压。单篇命令示例：

```powershell
python scripts/run_native_claim.py arxiv_2310_06625_exchange_native
```
5. 结果审计应显示数据 hash、协议、观测数和结果容差全部通过。

当前覆盖账本为 10 篇/10 claims strict。它们是 DLinear、LSTNet、FEDformer、ETSformer、FiLM、Non-stationary Transformer、TimesNet、Koopa、iTransformer 和 SAMformer；均为 Exchange-Rate 原生预测，不能代替信号回测、截面资产定价和组合强化学习的类型验收。只有 DLinear 方法卡同时经过 live LLM 严格抽取，其余九张为主资料人工策展卡。

## 路径 C：查看 28 篇逐篇探索执行

1. 进入“1 文献语料”，查看“逐篇探索与阻断聚类”，确认探索性已执行为 `28/28`。
2. 进入“7 结果审计”，选择 `candidate_execution_ledger.json`。
3. 先按 benchmark、模型和适配任务结论筛查，再选择单篇展开 Paper-vs-Run Delta。
4. `adapted task supported` 只说明该方法在替代冻结任务上通过当前统计证据；`original paper not transferable` 说明不能据此验证原论文假设。
5. 展开追踪信息，用 MLflow run ID、DVC pointer 和 lineage run ID 定位完整运行。

## 路径 D：验证四类统一基准

1. 进入“6 多方法基准”。
2. 选择“四类冻结基准”。
3. 点击“运行完整多基准套件”。
4. 在结果审计逐个选择任务，确认完整性审计通过。

当前真实结果：SPY 方向未显示能力；SPY 波动率误差优于训练折均值基线；BTC-LSTM 在该冻结任务显示方向能力；EURUSD 未显示方向能力。四类任务均不直接证明原论文假设。

## 路径 E：验证数据获取

1. 进入“2 数据准备”并选择 Yahoo。
2. Dataset ID 输入 `manual_aapl_test`，代码输入 `AAPL`，日期填写一个较短历史区间。
3. 点击“获取并校验”。
4. 在“获取记录”确认状态、SHA256、字节数和本地路径。

FRED 或其他来源超时时，失败记录也是正确审计结果；不要把网络失败改成下载成功。

## 路径 F：导入一篇当前 Catalog 外的新论文

1. 在“文献语料”选择 PDF，使用 live LLM、Replay 或已有方法卡完成抽取。
2. 在“方法卡审核”核对证据，在“复现配置”解决字段和来源。
3. 在“数据准备”生成原始数据请求或明确的许可 blocker。
4. 若模型受现有 MethodAdapter 支持，可进入“多方法基准”，结果只能标记 benchmark adaptation。
5. 若没有 Native Claim，保存 Compiler 草案并按缺口补 SourceApproval、DatasetContract、官方命令、指标提取器、环境锁和预冻结容差。
6. 草案所有 blocker 清零后才由人工批准为独立声明式 spec；不支持的插件保持 blocked。

## 文件位置

```text
projects/finance_agent/literature/                语料目录与统计
projects/finance_agent/method_cards_local_llm/    MethodCard
projects/finance_agent/reproduction_plans/        复现计划
projects/finance_agent/data_requests/              数据获取审计
projects/finance_agent/data/acquired/              获取数据（Git 忽略）
projects/finance_agent/source_bundles/             来源审计
projects/finance_agent/source_approvals/            人工源码审批
projects/finance_agent/dataset_contracts/           数据许可与字段映射
projects/finance_agent/native_claims/specs/         每篇独立 Native Claim
projects/finance_agent/method_card_versions/        MethodCard v3 历史
projects/finance_agent/benchmark_registry/           可比任务注册表
projects/finance_agent/tasks/                        后台任务和日志
projects/finance_agent/run_lineage/                  统一运行谱系
projects/finance_agent/research_journal/             逐篇探索与能力验证
projects/finance_agent/scientific_acceptance/         受限范围与逐篇 strict 门禁输入
projects/finance_agent/candidate_executions/           28 篇探索执行、数据绑定和 Delta
projects/finance_agent/reports/                    运行与覆盖报告
projects/finance_agent/experiment_memory/          实验记忆
projects/finance_agent/review_state/               人工审核状态
projects/finance_agent/llm_fixtures/               Replay 响应
```

## 常见问题

- 运行按钮不可用：MethodCard 未批准或 ReproductionPlan 未执行就绪。
- Strict 不通过：检查证据、数据 hash、模型/预处理/切分、论文结果和人工假设。
- 401：key、base URL 和 provider 不匹配；修改 `.env` 后重启 Streamlit。
- 503：provider 暂时没有可用通道。保留本地 PDF 和 extraction progress，稍后续跑；不要改成规则卡并声称 live LLM 成功。
- 503 `No available channel for model`：key 已到达服务端，但该代理组不提供 `.env` 中的模型。先查 `/models`，再把 `OPENAI_MODEL` 改成实际可用模型；本次环境实测 `gpt-5.5` 可用而 `gpt-5.4` 不可用。
- 结果页显示 `not_transferable`：运行任务与论文原始任务不同，不是程序错误。
- “探索候选”很多但“探索完成”为零：说明只有适配路径，尚未逐篇抽取、审核和执行。
- 后台任务长时间不结束：在第 5 步查看日志与 `.partial`；不要重复提交相同 claim。

## 方法依据（B3）

两入口都可以使用最多3条已审核资料，也可明确选择不使用。资料库由操作者配置 `FFA_LITERATURE_PROJECT`（默认当前项目），不是远程上传/自动爬虫。先用现有方法卡存储登记来源，再显式审核。方法依据区域仅选择版本，不能靠自由JSON自称已批准。库为空时基础研究仍可运行；原选择被撤销时不能静默丢掉它。

审核请求JSON包括 paper_id/version_sha256/claim_id、相对库内的source_files映射、reviewer/tenant_id、applicability（task_ids/conditions/limitations/transfer_gap）、required_capabilities、provider_audiences、redistribute_excerpt、simulation_only。具体源文档审核是操作者责任；数值为空不构造论文分数。被选文献不等于被采用，查看结果需分别阅读作者观点、本地迁移、实际diff及反馈。受限资料只导出引用和数值产物，原文与完整叙述保留本地。

## B4：读懂结果并继续
首页进入研究项目/工作区；严格论文复现保留在高级实验室。完成后先看“Research summary / 研究总结”，等待提供者不等于研究失败，只有基线不等于搜索无改善。文献区域分别展示作者观点和本地实验。

选择已完成候选，展开“Continue selected candidate / 从当前候选继续研究”，确认新预算并点击Start new research。创建新Campaign，同Mission可在历史打开；不会复制原预测或免除新训练费用。暂停中的任务请用Resume，不要用新研究替代恢复。Replay父任务需要新的显式映射，当前续接按钮禁用。

“Confirmation capability / 确认能力预检”不读取确认数据、不消耗授权，默认展示训练中位数对照的能力。supported不是eligible；真实确认仍需可信操作者登记合格数据。特征扩展或不支持的模型会明确拒绝。Refit与下载仍绑定当前候选，切换不会自动训练。

## 验收状态怎么读

核心/网页测试通过表示受支持工程路径可操作，不表示真实LLM长期稳定、文献增量或用户价值已通过。文献依据、迁移假设、本地数值分别看；规则演示不代表模型理解原文。原47目标负确认不是前瞻成绩。完整剩余测试在CODEX_V22R_REMAINING_VALIDATION.md。

## V2.4所有者操作清单（未代填真人结果）

2026-10-10复审增量：相对诊断使用Campaign前冻结的Ridge控制，分组损失差为“候选−控制”，正值更差；观察改善仍是“控制−候选”，不要混淆符号。候选详情优先显示研究问题/配方/控制/数值判定，缓存观察标明复用的实际模型及0新增fit。新规划使用显式v2共同来源/列式投影，完整数值与范围仍在原审计包；读页面不重新生成上下文。按2轮/2槽/32fits测试，不能只用一轮验收两轮产品路径。旧活动Campaign不改hash迁移，新源码须显式新Campaign并保留原曝光库。

沿用原环境和已确认的原状态库启动 `.venv/Scripts/python.exe -m streamlit run apps/streamlit_app.py`。新研究选受控价格特征，在第三步“诊断与观察”选V2.4诊断可见；先用deterministic、Adaptive Batch、2轮/2槽/32 fits。合法数据及费用授权规则不变；本轮不授权Live。

使用已有合法的真实开发输入，并如实保持historical_development_only；不要将离线演示脚本生成的simulation_only JSON当成真实Yahoo行情。CLI演示只写独立工程目录，不自动创建UI Mission。原活动Campaign的恢复仍要求原源码/环境/合同，更新源码不是自动迁移许可；不改旧hash强行恢复，可按原版本路径恢复或显式创建新Campaign，不能重置曝光/信任库。

检查配置应0fit/0HTTP。开始后查看首次诊断来源与训练校准行；选实际研究候选看公式/diff/control/竞争解释/规则数值。注意消融后更差不等于推荐更差模型，样本不足不等于合同错误。成果查看冻结推荐与最佳研究候选/最佳可用模型的区别。刷新、两候选切换、新context重开不得增加fit。导出研究包，显式refit额外1次，按原可信库用raw无标签接口推理。

请实际记录身份（所有者/独立用户）、主动用时、帮助、完成/失败步骤、解释理解、导出及再次使用；没有操作写NOT_RUN。助手测试仅simulation_only。
