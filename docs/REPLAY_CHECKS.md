# 十项历史回放与开发验收

日常运行 [窗口实验](WINDOW_WORKSPACE.md) 无需论文、外部模型源码或旧版 PDF 解析器。此页仅用于复查历史结果。所有原断言与旧交付收据保持原样。

| 历史检查 | 干净检出时的原因 | 影响与处理 |
| --- | --- | --- |
| 三个多任务对比 | 缺少 multi_benchmark_suite.json | 从本仓库 1a657192d0d55e9e05901f6f2bca58469cd83e4c 恢复 Git 对象 c1aecf27be7a890e3b935248bbbc637d2ffc1b2b。四个 task 对象逐项与 benchmark_registry 一致。验证已有 4×5 报告，不代表重训，重训仍需原数据。 |
| MTGNN 一项 | 缺少论文方法卡，复现计划中的仓库说明不能充当训练原文 | 同源恢复 Git 对象 90e9f81d02e62536ba5b56f3fe1a364991557176。对应 arxiv_2005_11650_exchange_h12_native。保留旧计划文件，未重新审批或运行模型。 |
| 三个原生补丁 | ETSformer、FiLM、FEDformer 的源码在忽略目录，缺失会令补丁探测为空 | 逐一下载原先登记的提交中所需的源文件，只读检查目录、重复次数与恢复逻辑。完整原生实验仍需单独的源码、数据、环境和授权。 |
| DLinear 两项 | 缺 PDF。另用 pypdf 6.21.4 解析也无法命中原回放键 | 用 PDF 的 SHA-256 及隔离的 6.14.2 复原原始文本摘要 c611ce7852956016，再用现有 a244047067fcaf58 回放和 31 处证据校验。无新模型请求。 |
| 20 份旧合成输入一项 | 同一代码、同一价格路径，BLAS 求和次序改变了 Pearson 的浮点末位，证据、状态与请求标识随之变化 | 只在旧分组合成样例构建时按完整价格路径匹配、重算和核对历史输入精度。生产相关系数、MAE、阈值、建议、真实回执均不修改。 |

## 一次性准备

在干净的测试克隆和隔离 Python 环境执行。下载脚本只向三个 GitHub 原始文件地址和 arXiv 公开 PDF 地址请求指定资料，不上传本地数据，不运行第三方模型代码。每个文件按 SHA-256 检查。若已有不同内容则拒绝覆盖，请保留原件并用另一份检出复核。不要将只含补丁入口文件的目录作为完整训练环境。

```bash
python -m pip install -e ".[dev,ui,byo,benchmark,browser]"
python -m pip install --no-deps pypdf==6.14.2
python scripts/prepare_legacy_checks.py --download
python scripts/prepare_legacy_checks.py
python -m pytest -q tests/test_multi_benchmark_suite.py tests/test_native_catalog_builder.py tests/test_native_execution.py::test_mtgnn_curated_card_binds_protocol_fields_to_paper_evidence tests/test_p1_real_validation_artifacts.py tests/test_research_closeout_materials.py tests/test_replay_inputs.py
```

不带下载开关只核验，不发网络请求。若缺文件、版本错误、文件不同，脚本以非零退出。旧解析器只用于这份已核对的 PDF。可用 pip 的 --target 安装到隔离目录，在上述命令的 PYTHONPATH 首位加入该目录，避免更改主环境。测试覆盖文件还包含原先正常的检查，因此数量大于十。

## 数值复核

原始 20 例包含 12 个基础题、4 个身份变体、4 个数值题。十条不同的价格路径共享七组首折训练相关系数。固定提交 079362c 同样能复现原错误。在同一 Linux 主机，NumPy 2.3.5 配 SkylakeX 与 Haswell 得到的首个 Pearson 分别为 0.9314320861015198 和 0.9314320861015203，旧字节中的值为 0.9314320861015205。

两个系数直接比对 tests/test_grouped_v2_contract.py 的两份原始压缩 canonical_input。其余五个系数在重算值附近分别检查正负五个最小浮点间隔内的候选表示，按原代码重建所有引用和状态，用原始 20 份输入的有序摘要确认整组一致。恢复的是合成题的输入精度，不能作为独立科学证据。原始 SHA-256 为 497f3f57961e905d68e6c574a8fe3911aed0c409ef86df6d53f5c67da5068a3c。没有重写断言或给不同平台登记多份可过关的哈希。

scripts/frozen_synthetic_pearson.py 在已登记路径上仍先使用真实计算。非有限值、未知路径或差异超过 32 个最小浮点间隔一律报错。这个保护仅用于已封存的合成输入，任何其他字段变化仍会使完整原摘要检查失败。新增研究样例保持默认计算。请勿将此兼容逻辑复制到真实评估、训练、排行榜或新的研究题。

## 合入前

全库测试还需要 Node、可运行的 DVC 命令和可选依赖。PowerShell 用于启动器的拒绝路径检查。将 src、scripts、apps 的绝对路径加入 PYTHONPATH，按窗口说明为每次 pytest 准备全新临时目录。先跑普通测试，再用 FFA_BROWSER_E2E=1 和 Playwright Chromium 串行跑 tests/browser。未提供证据、被跳过、真实模型验收、真人测试均单独记录。切换版本前等待后台任务结束，旧任务在不同源码身份下可能拒绝恢复，请保留原提交和数据库。
