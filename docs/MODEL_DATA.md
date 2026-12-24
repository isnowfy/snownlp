# SnowNLP 模型与数据文件说明

本文说明 `snownlp/` 各子包内置的语料、词典与模型文件：来源、体积、格式、加载方式，以及如何用仓库自带语料重新生成。适用于 0.13.0（Python 3.9–3.13）。

## 总览

| 路径 | 类型 | 大小（字节） | 是否随 wheel/sdist 分发 | 用途 |
|---|---|---:|---|---|
| `snownlp/seg/data.txt` | UTF-8 文本 | 11,068,395 | 是 | 分词训练语料（字符级 BMG 标注） |
| `snownlp/seg/seg.marshal.3` | gzip + marshal | 13,086,974 | 是 | 分词模型（`CharacterBasedGenerativeModel`） |
| `snownlp/tag/199801.txt` | UTF-8 文本 | 10,139,941 | 是 | 词性标注训练语料（`词/词性`） |
| `snownlp/tag/tag.marshal.3` | gzip + marshal | 1,519,540 | 是 | 词性标注模型（`TnT`） |
| `snownlp/sentiment/neg.txt` | UTF-8 文本 | 3,458,459 | 是 | 情感训练语料：负面，每行一条 |
| `snownlp/sentiment/pos.txt` | UTF-8 文本 | 3,997,697 | 是 | 情感训练语料：正面，每行一条 |
| `snownlp/sentiment/sentiment.marshal.3` | gzip + marshal | 314,206 | 是 | 情感分类模型（`Bayes`） |
| `snownlp/normal/pinyin.txt` | UTF-8 文本 | 1,027,193 | 是 | 拼音词典（Trie 最大匹配） |
| `snownlp/normal/stopwords.txt` | UTF-8 文本 | 10,653 | 是 | 停用词表，每行一个词 |
| `snownlp/normal/zh.py` | Python 源码 | 66,782 | 是 | 繁→简映射字典（不是 `.txt` / `.marshal`） |
| `snownlp/seg/seg.marshal` | gzip + marshal（Python 2 遗留） | 11,055,603 | **否** | 旧版 Py2 分词模型，0.13.0 起不再分发 |
| `snownlp/tag/tag.marshal` | gzip + marshal（Python 2 遗留） | 1,697,393 | **否** | 旧版 Py2 词性模型 |
| `snownlp/sentiment/sentiment.marshal` | gzip + marshal（Python 2 遗留） | 301,734 | **否** | 旧版 Py2 情感模型 |

> 体积为本仓库 0.13.0 工作副本实测字节数；`wheel` 中 `*.marshal`（无 `.3` 后缀）已被 `MANIFEST.in` 的 `global-exclude *.marshal` 与 `pyproject.toml` 的 `package-data` 排除，只保留 `*.txt` 与 `*.marshal.3`。`snownlp/normal` 下没有 `.marshal.3` 文件。

## 一、分词 `snownlp/seg`

- `data.txt`：约 19,484 行、约 10.6 MiB。每行一个句子，词间空格分隔，每个词标注为「字/b|m|e|s」的字符级 BMG 标注（`b` 词首、`m` 词中、`e` 词尾、`s` 单字成词），例如 `迈/b 向/e 充/b 满/e ...`。语料内容为 1998 年人民日报标注语料的字符级转换版本，由上游作者随项目提供，上游未单独声明语料许可（随仓库按 MIT 分发，商用请自行确认语料来源）。
- `seg.marshal.3`：约 12.5 MiB，`gzip` 压缩的 Python `marshal` 数据，对应 `snownlp/seg/y09_2047.py` 的 `CharacterBasedGenerativeModel`，顶层键为 `l1/l2/l3/status/uni/bi/tri`（字符级 3-gram 频率表与插值权重）。
- 加载：`snownlp/seg/__init__.py` 在模块导入时执行 `segger.load(data_path, True)`，默认路径 `snownlp/seg/seg.marshal`；Python 3 下 `load()` 自动追加 `.3` 后缀并按 gzip 读取（`gzip.open` + `marshal.loads`）。
- 重新训练与生成：

  ```bash
  python -X utf8 -c "from snownlp import seg; seg.train('snownlp/seg/data.txt'); seg.save('snownlp/seg/seg.marshal')"
  ```

  `save('snownlp/seg/seg.marshal')` 会实际写出 `snownlp/seg/seg.marshal.3`（自动追加 `.3`）。全量语料训练耗时较长（分钟级），请耐心等待。

## 二、词性标注 `snownlp/tag`

- `199801.txt`：约 19,484 行、约 9.7 MiB。1998 年 1 月人民日报分词与词性标注语料，格式为 `词/词性`，以空格分隔，例如 `迈向/v 充满/v 希望/n 的/u 新/a 世纪/n`。上游未单独声明语料许可。
- `tag.marshal.3`：约 1.45 MiB，`gzip + marshal`，对应 `snownlp/utils/tnt.py` 的 `TnT` 模型，顶层键为 `N/l1/l2/l3/status/wd/eos/eosd/uni/bi/tri/word/trans`。
- 加载：`snownlp/tag/__init__.py` 导入时 `tagger.load(data_path)`，默认路径 `snownlp/tag/tag.marshal`（Python 3 下追加 `.3`）。
- 重新训练与生成：

  ```bash
  python -X utf8 -c "from snownlp import tag; tag.train('snownlp/tag/199801.txt'); tag.save('snownlp/tag/tag.marshal')"
  ```

## 三、情感分析 `snownlp/sentiment`

- `neg.txt`：18,576 行、约 3.3 MiB，每行一条负面文档（以图书/商品短评为主）。
- `pos.txt`：16,548 行、约 3.8 MiB，每行一条正面文档。
- 两份语料均为 UTF-8 文本，由上游作者收集随项目提供，上游未单独声明语料许可。`sentiment.train()` 会忽略空行；`Sentiment.train()` 会跳过分词过滤后为空的文档（0.13.0 起，避免空类别导致 `ZeroDivisionError`）。
- `sentiment.marshal.3`：约 307 KiB，`gzip + marshal`，对应 `snownlp/classification/bayes.py` 的 `Bayes`，顶层结构为 `{'total': int, 'd': {'neg': AddOneProb.__dict__, 'pos': AddOneProb.__dict__}}`。
- 加载：`snownlp/sentiment/__init__.py` 导入时 `classifier.load()`，默认路径 `snownlp/sentiment/sentiment.marshal`（Python 3 下追加 `.3`）。
- 重新训练与生成：

  ```bash
  python -X utf8 -c "from snownlp import sentiment; sentiment.train('snownlp/sentiment/neg.txt', 'snownlp/sentiment/pos.txt'); sentiment.save('snownlp/sentiment/sentiment.marshal')"
  ```

  日常演示可用 [`examples/train_sentiment.py`](../examples/train_sentiment.py)（默认每类取 1000 条，约半分钟）。

## 四、词典 `snownlp/normal`

- `pinyin.txt`：56,081 行、约 1.0 MiB。每行「词 拼音（可多个，空格分隔）」，允许重复行（Trie 中后出现的条目覆盖先出现的条目）；`snownlp/normal/pinyin.py` 在导入时构建 Trie。
- `stopwords.txt`：1,426 行，每行一个停用词；`snownlp/normal/__init__.py` 导入时读入为集合，供 `filter_stop()` 使用。
- `zh.py`：约 3,230 行 Python 字典 `zh2hans`（繁体/异体 → 简体），被 `normal.zh2hans()` / `SnowNLP.han` 使用；不属于 `*.txt` 或 `*.marshal.3`。

## 五、Python 2 遗留文件 `*.marshal`

仓库中仍保留 `seg.marshal`、`tag.marshal`、`sentiment.marshal` 三个 Python 2 时代模型（`marshal` 格式与 Python 版本不兼容）。0.13.0 起：

- `pyproject.toml` 只把 `*.marshal.3` 声明为 package-data；
- `MANIFEST.in` 使用 `global-exclude *.marshal` 排除它们；
- `load()` 在 Python 3 下固定追加 `.3`，不会读取旧文件。

它们仅作为历史文件留在 Git 工作副本中，**不会进入 wheel / sdist**。

## 六、加载机制与开销

- 三个模型都在 **import 阶段同步加载**（`snownlp/__init__.py` → `seg` / `tag` / `sentiment` 各自在模块顶部 `load()`），不是惰性加载。
- 实测（Windows，Python 3.13）`import snownlp` 约 3.8–4.0 秒，主要耗时在 gzip 解压 + `marshal.loads` 加载 `seg.marshal.3`（约 13 MB）与构建频率表。
- `save(fname)` / `load(fname)` 在 Python 3 下都会自动在 `fname` 后追加 `.3`；`iszip=True`（默认）为 `gzip + marshal`，`iszip=False` 为裸 `marshal`。
- `marshal` 的字节码/格式**与 Python 小版本绑定**：模型请在与运行环境相同的 Python 版本下训练或加载；跨版本（如 3.12 → 3.13）请重新训练后再保存。跨平台（Linux ↔ Windows）在同版本 Python 下为纯数据对象，通常可通用，仍建议以实测为准。

## 七、安全说明（信任边界）

- `*.marshal.3` 是 `gzip + marshal` 二进制模型，不是文本；用编辑器打开会提示「不是 UTF-8 / 编码错误」，这是正常现象（上游 #104）。**不要用文本编辑器修改模型文件**，请用训练脚本重新生成。
- `marshal` 与 `pickle` 同属 Python 原生反序列化格式，Python 官方明确不建议对不可信数据使用 `marshal.loads()`。静态分析工具（GitHub CodeQL）会将其归为 CWE-502（不可信数据反序列化，上游 #126）。
- 本项目的信任边界：默认只加载**随包安装的**模型文件（位于 `site-packages/snownlp/...`，属于受信代码的一部分）。只有当你把**外部可控的路径或文件**传给 `seg.load()` / `tag.load()` / `sentiment.load()` / `Sentiment.load()` 时，才需要按「执行外部代码同等风险」对待这些文件——仅加载自己训练或来自可信来源的模型。
- 正常使用 `SnowNLP(text)` 处理不可信文本不会触发反序列化：用户输入只参与分词、打分等纯计算，不会被当作模型加载。

## 八、相关上游 issue / PR

- #83：Python 3 下空输入词性标注 `UnboundLocalError: stage`，0.13.0 已修（`TnT.tag()` 支持空输入）。
- #75：空语料训练时 `frequency.freq` 除零，0.13.0 已修（空语料/空文档容错）。
- #104：`sentiment.marshal.3` 在编辑器中显示非 UTF-8 — 属二进制模型文件的正常表现，见本文第七节。
- #90 / #111：如何用自己的语料训练模型 — 见本文各节「重新训练与生成」与 README「训练自定义模型」。
- #126：安全静态扫描汇总（CWE-502）— 见本文第七节信任边界说明。
- #116 / #128：BM25 相似度负分 — 标准 BM25 公式在词出现在超过半数文档时 IDF 为负，见 README「关于 BM25 负分」。