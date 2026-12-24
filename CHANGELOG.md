# 更新日志（Changelog）

本文件记录 SnowNLP 各版本的重要变更。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [0.13.0] - 2026-12-24

让长期停止更新的 SnowNLP（上游 master 最后提交于 2020-01）重新适配最新 Linux / Windows 与 Python 3.9–3.13 的维护版本，对比基线为上游最后一个正式版本 **0.12.3**。

### 新增

- **测试与 CI**：新增 `tests/` 单元测试套件（`test_core` 14 例、`test_empty_input` 6 例、`test_train` 10 例，共 30 个 unittest）；新增 GitHub Actions 工作流 `.github/workflows/ci.yml`，在 `ubuntu-latest`（Python 3.9 因 `ubuntu-26.04` 镜像尚未提供而运行在 `ubuntu-22.04`）、`windows-latest` × Python 3.9 / 3.11 / 3.13 上运行全部测试。
- **打包现代化**：新增 `pyproject.toml`（PEP 621 元数据：版本 0.13.0、`requires-python = ">=3.9"`、3.9–3.13 classifiers、MIT）；`setup.py` 精简为 `setuptools` 兼容 shim；`MANIFEST.in` 显式声明随包数据（含 `examples/` 与 `docs/`）并排除 Python 2 专用 `*.marshal` 文件。
- **训练示例**：新增 `examples/train_sentiment.py`，演示「读取语料 → 训练 → 保存 → 重新加载 → 打分」完整流程，支持 `--limit` / `--output` 参数。
- **文档**：重写 `README.md`（项目简介、安装、支持矩阵、API 速查、训练路径、示例与已知限制），移除 Python 2 时代的说明；新增 `docs/MODEL_DATA.md`，说明 `seg`、`tag`、`sentiment`、`normal` 下语料、词典与模型文件（`*.txt`、`*.marshal.3`）的来源、体积、格式、加载方式、重新训练命令及信任边界。

### 修复

- **空输入除零**：修复 BM25 在空文档 / 空查询 / 空语料下抛出 `ZeroDivisionError` 的问题（对应上游 #119，与 PR #127 的修复等价）。
- **Python 3 训练链路**：
  - `snownlp/utils/good_turing.py`：修正 Python 2 风格的 `range` / `reduce` / `list` 用法；
  - `snownlp/seg/seg.py` 的 `train()` 与 `snownlp/tag/__init__.py` 的 `train()`：改为列表推导构建训练数据；
  - `snownlp/sentiment/__init__.py` 的 `train()`：文件句柄改用 `with` 关闭；
  - 修复后分词、词性标注、情感分析三种模型的训练 / 保存 / 加载在 Python 3 下均可用（由 `tests/test_train.py` 覆盖）。
- **空输入词性标注**（上游 #83）：修复 `TnT.tag()` 在输入为空（如 `SnowNLP('').tags`、`tag.tag([])`）时因局部变量 `stage` 未赋值抛出 `UnboundLocalError` 的问题，现返回空结果。
- **空语料 / 空文档训练**（上游 #75）：`frequency.BaseProb.freq()` 在总计数为 0 时返回 `0.0`；`Bayes.train()` 与 `Sentiment.train()` 跳过空文档；`sentiment.train()` 忽略语料中的空行并正确关闭文件句柄，不再出现 `ZeroDivisionError` 或未关闭文件告警。

### 变更

- `tag.tag(words)` 返回值由 Python 3 下的 `zip` 迭代器改为 `list`；`SnowNLP.tags` 仍为 `(词, 词性)` 迭代器，可用 `list(s.tags)` 转成列表。
- 最低支持版本提升为 **Python 3.9**（Python 2 不再支持）。
- 分发包中不再包含 Python 2 专用模型文件 `*.marshal`，仅保留并加载 `*.marshal.3`。
- `SnowNLP('').tags` 与 `tag.tag([])` 返回空结果（旧版抛 `UnboundLocalError`）。
- 包元数据统一由 `pyproject.toml` 管理，`setup.py` 不再书写元数据。

### 兼容性影响（相对 0.12.3）

| 项目 | 0.12.3 | 0.13.0 | 影响 |
|---|---|---|---|
| Python 版本 | 2.7 / 3.x | 3.9–3.13 | 不再支持 Python 2、3.8 及以下 |
| `tag.tag(words)` | 返回 `zip` 迭代器 | 返回 `list` | 需要迭代器语义的调用方可忽略；代码若依赖 `next()` 请改用 `iter(tag.tag(words))` |
| `SnowNLP.tags` | 迭代器 | 迭代器（不变） | 无影响，仍需 `list(s.tags)` |
| 模型数据 | `*.marshal` + `*.marshal.3` | 仅 `*.marshal.3` | 仅 Python 3 可用 |
| `SnowNLP('').summary()` 等空输入 | 可能抛异常 | 返回空结果 | 行为更稳健 |
| 其余公共 API | `words` `sentences` `sentiments` `pinyin` `han` `tf` `idf` `sim` `summary` `keywords` | 不变 | 兼容 |

### 已知限制

- 模型文件采用 `gzip + marshal` 格式，与 Python 小版本相关，请在与使用环境一致的 Python 版本下训练或使用（与旧版一致）。
- 默认情感模型基于购物评价语料，跨领域效果有限，建议用自有语料重新训练。
- 分词模型训练语料全量训练耗时较长，`examples/train_sentiment.py` 默认每类只取 1000 条用于演示。

## [0.12.3] 及更早

上游版本（isnowfy/snownlp master 分支最后提交于 2020-01），无独立变更记录，详见仓库提交历史。