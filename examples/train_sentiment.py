# -*- coding: utf-8 -*-
"""训练一个自定义的情感分析模型（SnowNLP 示例）。

用法（在仓库根目录执行）::

    python examples/train_sentiment.py
    python examples/train_sentiment.py --limit 5000
    python examples/train_sentiment.py --limit 0   # 使用全部语料

脚本读取 snownlp/sentiment/neg.txt 与 pos.txt（每行一条语料），
取前 --limit 条训练朴素贝叶斯分类器，保存到临时目录后重新加载，
并对几条样例句子打分。
"""

import argparse
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from snownlp.sentiment import Sentiment  # noqa: E402

DEFAULT_NEG = os.path.join(ROOT, "snownlp", "sentiment", "neg.txt")
DEFAULT_POS = os.path.join(ROOT, "snownlp", "sentiment", "pos.txt")

SAMPLES = [
    ("物流很快，质量很好，非常满意", "pos"),
    ("质量太差了，非常失望，再也不会买", "neg"),
    ("包装有点简陋，但整体还可以", "?"),
]


def read_lines(path, limit):
    lines = []
    with open(path, "r", encoding="utf-8") as fp:
        for line in fp:
            line = line.strip()
            if not line:
                continue
            lines.append(line)
            if limit and len(lines) >= limit:
                break
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description="用 SnowNLP 训练并验证情感分析模型")
    parser.add_argument("--neg", default=DEFAULT_NEG, help="负面语料文件，每行一条")
    parser.add_argument("--pos", default=DEFAULT_POS, help="正面语料文件，每行一条")
    parser.add_argument("--limit", type=int, default=1000,
                        help="每类最多读取的条数，默认 1000；0 表示使用全部")
    parser.add_argument(
        "--output",
        default=os.path.join(tempfile.gettempdir(), "snownlp_sentiment_demo"),
        help="模型保存路径（Python 3 会自动追加 .3 后缀）",
    )
    args = parser.parse_args(argv)

    neg_docs = read_lines(args.neg, args.limit)
    pos_docs = read_lines(args.pos, args.limit)
    if not neg_docs or not pos_docs:
        parser.error("语料为空，请检查 --neg / --pos 路径")
    print("训练语料：负面 %d 条，正面 %d 条" % (len(neg_docs), len(pos_docs)))

    output = args.output
    if output.endswith(".3"):
        output = output[:-2]

    clf = Sentiment()
    clf.train(neg_docs, pos_docs)
    clf.save(output)
    print("模型已保存：%s.3" % output)

    # 重新加载刚保存的模型，确认 save/load 往返可用
    reloaded = Sentiment()
    reloaded.load(output)
    print("")
    print("样例打分（sentiments = 正面概率，越接近 1 越正面）：")
    for text, label in SAMPLES:
        score = reloaded.classify(text)
        print("  %.4f  [期望 %s]  %s" % (score, label, text))
    return 0


if __name__ == "__main__":
    sys.exit(main())