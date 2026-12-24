# SnowNLP: Simplified Chinese Text Processing

SnowNLP 是一个纯 Python 实现的中文文本处理库，受 [TextBlob](https://github.com/sloria/TextBlob) 启发而写。它不依赖 NLTK，所有算法都用 Python 自行实现，并自带训练好的词典和模型，开箱即可完成中文分词、词性标注、情感分析、拼音转换、繁体转简体、关键词与摘要提取、TF-IDF 与文本相似度计算等工作。

所有输入输出均使用 Python 3 的 `str`（Unicode）字符串，不再需要 Python 2 时代的 `decode` / `u''` 写法。

```python
from snownlp import SnowNLP

s = SnowNLP('这个东西真心很赞')

s.words         # ['这个', '东西', '真心', '很', '赞']
list(s.tags)    # [('这个', 'r'), ('东西', 'n'), ('真心', 'd'), ('很', 'd'), ('赞', 'Vg')]
s.sentiments    # 0.9769551298267365，正面情感的概率
s.pinyin        # ['zhe', 'ge', 'dong', 'xi', 'zhen', 'xin', 'hen', 'zan']
```

## 安装

已发布版本：

```bash
pip install snownlp
```

> 说明：PyPI 上现有版本为 0.12.3；0.13.0 发布前如需体验新版本，请使用下面的源码安装方式。

源码安装（需要 Python >= 3.9，无第三方运行时依赖）：

```bash
git clone https://github.com/isnowfy/snownlp.git
cd snownlp
pip install .
```

开发/可编辑安装：

```bash
pip install -e .
```

构建离线 wheel：

```bash
python -m pip wheel . --no-deps -w dist --no-build-isolation
pip install dist/snownlp-0.13.0-py3-none-any.whl
```

## 支持矩阵

| 项目 | 支持情况 |
|---|---|
| Python | 3.9 / 3.10 / 3.11 / 3.12 / 3.13（Python 2 已不再支持） |
| 操作系统 | Linux、Windows（CI 覆盖 ubuntu-latest、windows-latest） |
| 第三方依赖 | 无 |
| 测试 | `python -X utf8 -m unittest discover -s tests -v`（30 个 unittest） |
| 版本 | 0.13.0 |

CI 在 Linux 与 Windows 上以 Python 3.9、3.11、3.13 运行全部单元测试。

## 功能特性

* 中文分词（[Character-Based Generative Model](http://aclweb.org/anthology//Y/Y09/Y09-2047.pdf)）
* 词性标注（[TnT](http://aclweb.org/anthology//A/A00/A00-1031.pdf) 3-gram 隐马）
* 情感分析（朴素贝叶斯；默认语料以购物评价为主）
* 文本分类（Naive Bayes）
* 转换成拼音（Trie 树实现的最大匹配）
* 繁体转简体（Trie 树实现的最大匹配）
* 提取文本关键词（[TextRank](https://web.eecs.umich.edu/~mihalcea/papers/mihalcea.emnlp04.pdf) 算法）
* 提取文本摘要（[TextRank](https://web.eecs.umich.edu/~mihalcea/papers/mihalcea.emnlp04.pdf) 算法）
* TF-IDF 与 BM25 文本相似度

## API 速查

```python
from snownlp import SnowNLP, normal

s = SnowNLP('这个产品用起来很顺手，物流也很快。包装有点简陋，但整体满意。')
```

| API | 返回值 | 说明 |
|---|---|---|
| `s.words` | `list[str]` | 中文分词结果；非中文字符按空白切分 |
| `s.sentences` | `list[str]` | 按中文标点切分句子 |
| `s.sentiments` | `float` | 情感得分，表示正面概率（0 越负面，1 越正面） |
| `s.tags` | 迭代器 `(词, 词性)` | 词性标注；Python 3 下需用 `list(s.tags)` 转成列表 |
| `s.pinyin` | `list[str]` | 拼音列表（不含声调） |
| `s.han` | `str` | 繁体转简体 |
| `s.tf` | `list[dict]` | 每篇文档的词频（BM25 词频），`SnowNLP` 的输入需为已分词语料 |
| `s.idf` | `dict[str, float]` | 语料的逆文档频率 |
| `s.sim(doc)` | `list[float]` | 计算查询与语料中每篇文档的 BM25 相似度 |
| `s.summary(limit=5)` | `list[str]` | 抽取式摘要，按重要度返回最多 `limit` 个句子 |
| `s.keywords(limit=5, merge=False)` | `list[str]` | 关键词提取；`merge=True` 时合并相邻关键词 |
| `normal.filter_stop(words)` | `list[str]` | 过滤停用词（内置停用词表 `snownlp/normal/stopwords.txt`） |

常用示例：

```python
s = SnowNLP('这个东西真心很赞')
s.words         # ['这个', '东西', '真心', '很', '赞']
s.sentences     # ['这个东西真心很赞']
s.sentiments    # 0.9769551298267365
list(s.tags)    # [('这个', 'r'), ('东西', 'n'), ('真心', 'd'), ('很', 'd'), ('赞', 'Vg')]

s = SnowNLP('「繁體字」「繁體中文」的叫法在臺灣亦很常見。')
s.han           # '「繁体字」「繁体中文」的叫法在台湾亦很常见。'

s = SnowNLP('自然语言处理是计算机科学领域与人工智能领域中的一个重要方向。'
            '它研究能实现人与计算机之间用自然语言进行有效通信的各种理论和方法。'
            '自然语言处理是一门融语言学、计算机科学、数学于一体的科学。')
s.keywords(3)   # ['计算机', '语言', '自然']
s.summary(3)    # ['自然语言处理是一门融语言学、计算机科学、数学于一体的科学', ...]

normal.filter_stop(['这个', '的', '产品'])   # ['产品']

# 语料级 TF-IDF / BM25（输入为已分词的文档列表）
corpus = SnowNLP([['这篇', '文章'], ['那篇', '论文'], ['这个']])
corpus.tf               # [{'这篇': 1, '文章': 1}, {'那篇': 1, '论文': 1}, {'这个': 1}]
corpus.idf              # {'这篇': ..., '文章': ..., ...}
corpus.sim(['文章'])     # [0.4686473612532025, 0.0, 0.0]
```

### 关于 BM25 负分

`s.sim(doc)` 按语料中文档顺序返回 BM25 得分，得分**可以为负**。本实现采用标准 BM25 的 IDF 公式 `log(N - df + 0.5) - log(df + 0.5)`：当某个词出现在超过半数文档中时，它的 IDF 为负，命中该词的文档得分就会是负数，未命中的文档得分为 0。例如：

```python
s = SnowNLP([['机器', '学习'], ['深度', '学习'], ['分词']])
s.sim(['机器'])   # [0.4686473612532025, 0, 0]
s.sim(['学习'])   # [-0.4686473612532025, -0.4686473612532025, 0]，IDF 为负
```

负分是公式本身的结果而非错误：排序时按得分从高到低取即可。如果业务上需要非负分数，可在使用方自行截断（如 `max(score, 0)`）或改用其他相似度方案；为保持与旧版本得分一致，0.13.0 不改变该公式。

## 训练自定义模型

SnowNLP 的三种模型都可以用自有语料重新训练。训练/加载接口会修改模块级全局模型（`seg.segger`、`tag.tagger`、`sentiment.classifier`），之后创建 `SnowNLP(...)` 实例即生效。

内置语料与模型文件（`*.txt`、`*.marshal.3`）的来源、体积、格式、加载方式、重新生成命令与安全注意事项，见 [`docs/MODEL_DATA.md`](docs/MODEL_DATA.md)。

> 模型文件在 Python 3 下由 `gzip + marshal` 保存，`save(fname)` 会**自动在文件名后追加 `.3` 后缀**（例如传入 `model/seg` 实际生成 `model/seg.3`），`load(fname)` 也按同样规则查找。`marshal` 格式与 Python 小版本相关，请在与使用环境相同的 Python 版本下训练，或跨版本时重新训练。

### 分词模型 `seg`

语料格式：每行一个句子，词与词之间用空格分隔，每个词写作 `词/词性`。

```text
我/r 爱/v 北京/ns
北京/ns 很/d 美/a
```

```python
from snownlp import seg

seg.train('data/seg_train.txt')     # 训练
seg.save('model/seg_model')         # 保存，实际写出 model/seg_model.3
seg.load('model/seg_model')         # 加载 model/seg_model.3
```

### 词性标注模型 `tag`

语料格式与分词相同：每行一个句子，写作 `词/词性`，以空格分隔。

```python
from snownlp import tag

tag.train('data/tag_train.txt')
tag.save('model/tag_model')         # model/tag_model.3
tag.load('model/tag_model')
```

### 情感分析模型 `sentiment`

语料格式：负面、正面各一个 UTF-8 文本文件，每行一条文档。

```python
from snownlp import sentiment, SnowNLP

sentiment.train('snownlp/sentiment/neg.txt', 'snownlp/sentiment/pos.txt')
sentiment.save('model/sentiment_model')     # model/sentiment_model.3
sentiment.load('model/sentiment_model')

SnowNLP('这个产品用起来很顺手').sentiments
```

如果不想影响全局分类器，也可以直接实例化 `Sentiment`：

```python
from snownlp.sentiment import Sentiment

clf = Sentiment()
clf.train(['太差了', '很失望'], ['很喜欢', '非常满意'])
clf.save('model/my_sentiment')      # model/my_sentiment.3
clf.load('model/my_sentiment')
clf.classify('很喜欢')               # 0.0 ~ 1.0，正面概率
```

仓库自带语料 `snownlp/sentiment/neg.txt`（18576 条）与 `pos.txt`（16548 条）。全量训练较慢，日常演示建议先用小样本。

### 训练示例

[`examples/train_sentiment.py`](examples/train_sentiment.py) 演示了读取语料、训练、保存、重新加载并打分的完整流程，可独立运行：

```bash
# 默认每类取 1000 条（约半分钟），模型保存到系统临时目录
python examples/train_sentiment.py

# 自定义样本量与保存路径
python examples/train_sentiment.py --limit 5000 --output model/sentiment_demo

# 使用全部语料（--limit 0）
python examples/train_sentiment.py --limit 0
```

## 项目结构

```text
snownlp/
├── classification/   # 朴素贝叶斯分类器
├── normal/           # 停用词、繁简转换、拼音、分句
├── seg/              # 中文分词模型与训练
├── sentiment/        # 情感分析模型、语料（neg.txt / pos.txt）
├── sim/              # BM25 / TF-IDF
├── summary/          # TextRank 摘要与关键词
├── tag/              # 词性标注
└── utils/            # TnT、Good-Turing 等基础工具
examples/             # 可运行示例
tests/                # unittest 测试套件
docs/                 # 模型与数据文件说明（MODEL_DATA.md）
```

## 说明与限制

* 默认情感模型主要基于购物评价语料训练，对其他领域的效果有限，可用自有语料重新训练。
* 词性标注使用 TnT 3-gram 模型，分词使用 Character-Based Generative Model，均不依赖外部服务。
* 0.13.0 起仅支持 Python 3.9–3.13；旧版 Python 2 专用数据文件（`*.marshal`）不再随包分发。
* 模型文件 `*.marshal.3` 是 `gzip + marshal` 二进制格式：不要用文本编辑器编辑，也不要加载来源不明的模型文件，详见 [`docs/MODEL_DATA.md`](docs/MODEL_DATA.md)。

## License

MIT