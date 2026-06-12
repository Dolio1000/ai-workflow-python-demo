import sys
import os
import re
import jieba


# === 种子停用词 ===
SEED_STOP_WORDS = sorted({
    "的", "了", "是", "在", "有", "和", "就", "不", "都", "一", "也", "很",
    "说", "要", "着", "过", "上", "下", "把", "被", "给", "对", "与", "及",
    "或", "但", "而", "又", "已", "曾", "将", "应", "该", "能", "会", "可",
    "让", "向", "从", "到", "去", "来", "出", "进", "回", "起",
    "那", "这", "哪", "里", "么", "什", "之", "于", "以", "为", "所", "其",
    "此", "彼", "每", "各", "某", "何", "谁",
    "时", "候", "面", "前", "后", "外", "内", "间", "中",
    "第",
    "如", "若", "似", "像", "虽", "即", "则", "便", "且", "并", "诚", "实",
    "确", "真", "假", "难", "易", "好", "坏",
    "大", "小", "多", "少", "高", "低", "长", "短", "新", "旧",
    "明", "暗", "黑", "白", "红", "青", "黄", "紫", "绿",
    "二", "三", "四", "五", "六", "七", "八", "九", "十",
    "百", "千", "万", "几", "两",
})


def getText(xiaoshuo_lujing):
    """读取小说文件,自动尝试 utf-8 / gbk / gb18030 编码"""
    if not os.path.exists(xiaoshuo_lujing):
        print("[错误] 找不到文件:", xiaoshuo_lujing)
        sys.exit(1)
    for enc in ("utf-8", "gbk", "gb18030"):
        try:
            f = open(xiaoshuo_lujing, "r", encoding=enc)
            text = f.read()
            f.close()
            return text, enc
        except UnicodeDecodeError:
            continue
    print("[错误] 文件编码既不是 utf-8 也不是 gbk:", xiaoshuo_lujing)
    sys.exit(1)


def detect_chapter_marker(text):
    """自动检测章节标记: 第X回 / 第X章 / 第X节,返回出现最多的那个"""
    counts = {
        "回": len(re.findall("第[一-龥]+回", text)),
        "章": len(re.findall("第[一-龥]+章", text)),
        "节": len(re.findall("第[一-龥]+节", text)),
    }
    marker = max(counts, key=counts.get)
    return marker if counts[marker] > 0 else "回"


def load_stopwords(tingyongci_lujing):
    """加载停用词表"""
    if not os.path.exists(tingyongci_lujing):
        return set()
    stopwords = set()
    with open(tingyongci_lujing, "r", encoding="utf-8") as f:
        for line in f:
            w = line.strip()
            if not w or w.startswith("#"):
                continue
            stopwords.add(w)
    return stopwords


def write_seed_stopwords(tingyongci_lujing, xiaoshuo_ming):
    """若文件不存在,创建种子停用词表"""
    if os.path.exists(tingyongci_lujing):
        return
    with open(tingyongci_lujing, "w", encoding="utf-8") as f:
        f.write("# 针对《" + xiaoshuo_ming + "》的停用词表\n")
        f.write("# 由 jieba_fc.py 自动生成,可在生成 小说名.py 之前手动增删\n")
        f.write("# 一个词占一行;单字不进入此表(单字在 jieba_fc.py 阶段已被剔除)\n\n")
        for w in SEED_STOP_WORDS:
            f.write(w + "\n")


def jieba_word_freq(text, stopwords):
    """jieba 分词并统计词频"""
    words = jieba.lcut(text.strip())
    counts = {}
    for w in words:
        w = w.strip()
        if not w:
            continue
        if len(w) == 1:
            continue
        if w in stopwords:
            continue
        counts[w] = counts.get(w, 0) + 1
    return counts


def write_150_freq(xiaoshuo_lujing, marker, counts, output_path):
    """把前 150 词频写到文件,头部带 marker"""
    items = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:150]
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# marker: " + marker + "\n")
        f.write("# 源文件: " + xiaoshuo_lujing + "\n")
        f.write("# 排名前 150 词频(单字已剔除,停用词已剔除),制表符分隔\n")
        f.write("# 注意:此文件由 skill 循环迭代生成,每次都基于最新 my_stop_words.txt 过滤\n")
        for word, count in items:
            f.write(word + "\t" + str(count) + "\n")
    return items


def main():
    if len(sys.argv) < 2:
        print("用法: uv run python jieba_fc.py <小说路径> [人物名]")
        print("示例: uv run python jieba_fc.py 红楼梦.txt")
        print("      uv run python jieba_fc.py 红楼梦.txt 宝玉")
        sys.exit(1)

    xiaoshuo_lujing = sys.argv[1]
    target_renwu = sys.argv[2] if len(sys.argv) >= 3 else None
    xiaoshuo_ming = os.path.splitext(os.path.basename(xiaoshuo_lujing))[0]

    if not os.path.isabs(xiaoshuo_lujing):
        if os.path.exists(xiaoshuo_lujing):
            xiaoshuo_lujing = os.path.abspath(xiaoshuo_lujing)
        else:
            jiaoben_mulu = os.path.dirname(os.path.abspath(__file__))
            cur = jiaoben_mulu
            zhaodao = None
            for _ in range(5):
                if os.path.exists(os.path.join(cur, xiaoshuo_lujing)):
                    zhaodao = os.path.join(cur, xiaoshuo_lujing)
                    break
                parent = os.path.dirname(cur)
                if parent == cur:
                    break
                cur = parent
            xiaoshuo_lujing = zhaodao or os.path.abspath(xiaoshuo_lujing)

    print("[*] 读取小说:", xiaoshuo_lujing)
    text, enc = getText(xiaoshuo_lujing)
    print("[*] 编码:", enc, ", 字符数:", len(text))

    marker = detect_chapter_marker(text)
    print("[*] 检测到章节标记: 第X" + marker)

    xiaoshuo_mulu = os.path.dirname(os.path.abspath(xiaoshuo_lujing))
    tingyongci_lujing = os.path.join(xiaoshuo_mulu, "my_stop_words.txt")
    output_freq = os.path.join(xiaoshuo_mulu, xiaoshuo_ming + "_150_词频.txt")

    stopwords = load_stopwords(tingyongci_lujing)
    print("[*] 当前停用词数:", len(stopwords),
          "(文件存在)" if os.path.exists(tingyongci_lujing) else "(文件不存在,首次运行)")

    write_seed_stopwords(tingyongci_lujing, xiaoshuo_ming)
    if not stopwords:
        stopwords = set(SEED_STOP_WORDS)
        print("[*] 已写入种子停用词表:", tingyongci_lujing)

    print("[*] jieba 分词并统计词频(单字与停用词已剔除)...")
    counts = jieba_word_freq(text, stopwords)
    print("[*] 共识别到", len(counts), "个不同词(过滤后)")

    top150 = write_150_freq(xiaoshuo_lujing, marker, counts, output_freq)
    print("[*] 已生成:", output_freq)
    print("[*] 前 15 词频(供 skill 判断是否都是人名):")
    for w, c in top150[:15]:
        print("     " + w + "\t" + str(c))

    if target_renwu:
        found = False
        for idx, (w, c) in enumerate(top150):
            if w == target_renwu:
                print("[*] 目标人物 '" + target_renwu + "' 排名: 第" + str(idx + 1) + "位, 次数: " + str(c))
                found = True
                break
        if not found:
            print("[*] 目标人物 '" + target_renwu + "' 未进入前 150")

    print()
    print("[*] 下一步(skill 循环流程):")
    print("    1. 判断前 15 词频是否都是人名")
    print("    2. 若否:把非人名词追加到", tingyongci_lujing, "后再次运行本脚本")
    print("    3. 重复 1-2 直到前 15 都是人名 或 循环 5 次")
    print("    4. 网络搜索主要人物列表,与 jieba 前 15 交叉验证")
    print("    5. 生成", os.path.join(xiaoshuo_mulu, xiaoshuo_ming + ".py"))


if __name__ == "__main__":
    main()
