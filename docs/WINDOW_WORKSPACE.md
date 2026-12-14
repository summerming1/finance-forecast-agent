# 从一个受控实验读懂研究工作区

本功能使用原来的 Streamlit 工作区、Mission、单一后台队列、评估器和研究包。适用于在同一套 SPY 次日复权收益预测中核对训练窗口的作用。原有多轮研究入口和协议保留。所有下述数值来自合成数据，不能用来判断真实行情或预期收益。

## 本地启动与样例

在仓库根目录使用 Python 3.12 的隔离环境，先安装开发与 UI 依赖。以下示例为 Windows PowerShell。已配置过项目的人可以继续使用已有环境。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,ui,byo,benchmark]"
$env:PYTHONPATH="src;scripts;apps"
.\.venv\Scripts\python.exe -c "import sys,pathlib,json; sys.path[:0]=['src','tests','scripts']; from test_focused_pr5_delivery import _write_chart; p=pathlib.Path('window-example'); p.mkdir(); _write_chart(p/'simulation.json',1200); (p/'source.json').write_text(json.dumps(dict(provenance_type='simulation_only'))); print(p.resolve())"
$env:FFA_WORKSPACE_STATE_DB="$PWD\window-example\workspace.sqlite3"
$env:FFA_WORKSPACE_PROJECT_DIR="$PWD\window-example\project"
.\.venv\Scripts\python.exe -m streamlit run apps/streamlit_app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

macOS 或 Linux 使用 `.venv/bin/python`，用 `export PYTHONPATH=src:scripts:apps`，两个目录环境变量用 `export NAME="$PWD/window-example/..."`。样例生成命令创建独立目录，已有时直接复用两份文件，无需覆盖。将本地项目和状态库放在同一稳定源码版本下，切换源码前等待任务完成。原实验的恢复合同会拒绝不同的实现身份。不要提交数据、日志、下载包或账户配置。

## 五分钟试用

1. 打开浏览器中的「研究库」，选择「人工单步实验」。填写上一步的项目路径与本地 `simulation.json`、`source.json` 两个绝对路径。选择 504，确认来源，再打开预览。也可以取消，此时拟合次数为 0。
2. 观察四折的合格行数与实际选用数，核实同一 Ridge、α=1、seed 42、滞后收益特征、4 × 63 个测试样本。预览后更改为 756 必须重新核对。确认才开始。不能选多个动作，也不能附加模型、特征或额外预算。
3. 观察「逐折 MAE」。点击柱组或用 Tab 与 Enter 选第三折，再切换数据表。误差越低越好。整体相对改善等于（起点误差减本次误差）除以起点误差，起点为零时比例未知。逐折差值则为本次减参照，正值表示变差。某折未保存指标时留空。
4. 在同一项目用「新建实验」再跑另一个窗口。实验记录只能打开已有批次。每一项相对自己批次的起点，跨批次没有自动合并排名。点击「查看判断依据」区分配置父版本、评分参照与冻结的开发筛选参照。最小 MAE、已完成、通过主筛选与独立确认分别记录。
5. 进入「成果交付」导出研究包，打开其中的 REPORT.html。核对批次 ID、选择来源、实际训练范围、各折及选择原因。切换回第一条记录再导出，检查 ID 随之变更。受限资料保持受限。人工实验不提供模型重新拟合和自动续接。
6. 从「新建研究」走原有流程可进行多轮研究。通过「研究历程」查看轮次与依据，「实验关系」定位父子来源，「实验对比」查看实际配置与分数，「成果交付」按原权限获取已验收制品。「运行队列」和「成果库」复用当前工作区的记录。人工选窗口与研究顾问自主选择分别标示。

### 为什么改善了仍会保留起点

示例的 Ridge 起点 MAE 约为 0.00803317。504 约为 0.00806139，误差增加约 0.35%。756 约为 0.00798526，误差减少约 0.60%，但第三折变差约 0.00001524。最佳固定对照约为 0.00788478，756 仍然落后。原冻结规则要求相对最佳固定对照或合格起点中的较优者至少改善 0.25%，并且优于起点。因此两次都保留起点。实际数值以本机运行结果为准。

## 工程与验收

- 控制器接收明确的 `manual_experiment` 对象，示例为 `{"v":1,"axis":"training_window","sessions":504}`。唯一来源 `manual_window_v1`，一轮一个候选。沿原有方法建议编译、固定计划和资源入账。正常新任务 12 次控制拟合加 4 次候选拟合，外部模型请求为 0。已开始的失败计入预算，恢复不能重新选择或透支。
- 预检、确认和后台核对同一选择、数据、元数据与源码。对被替换的原始文件或数据说明，先核对变更并重新预检。证据缺失、重复折号、重复测试行或不合规执行不能产生可比结论。
- 对旧决策协议，行动以唯一槽位绑定原答。缺交付凭据或未运行的配对归入未知或未运行，不能当成模型拒绝。此修复不改变历史验收结论。
- 核心测试可运行 `python -m pytest -q tests/test_manual_window.py tests/test_manual_workspace.py tests/test_verified_comparisons.py tests/test_workspace_manual_ui.py tests/test_pair_delivery.py tests/test_comparison_origins.py`。JS 单测需要 Node。浏览器另安装 Playwright 和 Chromium，设置 `FFA_BROWSER_E2E=1`，删除真实输入覆盖，串行执行 `python -m pytest -q tests/browser/test_manual_window_workspace.py`。可用 `FFA_TEST_CHROMIUM` 指定已安装浏览器，用 `FFA_MANUAL_OUTPUT` 指向仓库外空目录保留合成证据。
- 人工体验复核仍需独立用户完成。请记录第一次卡住的位置和所用时间，询问改了什么、整体变化、哪一折变差、为什么保留起点及如何找回证据。通过前不宣称理解成本或留存改善。

## 后续隔离

优先检验用户能否复现实验，再考虑只读导入自有预测、离线顾问对照。后续每个新变量都要独立验证来源、预算、反证和停止条件。任何真实模型、独立验证、行情许可或产品默认值的变化均需要各自的证据。现有研究路线与正式验收状态保持。

## 历史回归如何复核

原仓库有些离线回归会从临时目录启动 Python 子进程，或在测试临时目录中读 Git 提交身份。请使用已安装的项目或把 src、scripts、apps 的绝对路径加入 PYTHONPATH。测试临时目录可以用仓库内新建的空子目录，DVC 测试需要可用的 dvc 命令。下面为 Linux 示范，路径保持在临时目录内。不要把已有资料目录传给 pytest 的 --basetemp。

```bash
export PYTHONPATH="$PWD/src:$PWD/scripts:$PWD/apps"
export DVC_NO_ANALYTICS=true OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p .pytest_tmp
out=$(mktemp -d "$PWD/.pytest_tmp/check.XXXXXXXX")
python -m pytest -q --basetemp="$out/run" tests/test_manual_window.py tests/test_manual_workspace.py tests/test_verified_comparisons.py
```

干净克隆不包含部分历史验证所需的原件，例如多任务基准报告、MTGNN 的审阅卡、DLinear 的论文原件、ETSformer、FiLM 与 FEDformer 对应版本的源码。缺少原件时保留失败记录。复核历史输入的规范摘要时请使用原始环境和封存材料，不要用当前结果更新期望哈希或更改旧验证记录。
