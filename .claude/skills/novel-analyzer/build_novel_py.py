import sys
import os


def read_file(lujing):
    """读取文件内容"""
    f = open(lujing, "r", encoding="utf-8")
    text = f.read()
    f.close()
    return text


def write_file(lujing, content):
    """写入文件内容"""
    f = open(lujing, "w", encoding="utf-8")
    f.write(content)
    f.close()


def load_cipin_150(lujing):
    """读取 jieba_fc.py 生成的 150 词频文件"""
    lines = read_file(lujing).strip().split("\n")
    result = []
    marker = "回"
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith("# marker:"):
            marker = line.split(":", 1)[1].strip()
            continue
        if line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) == 2:
            result.append((parts[0].strip(), int(parts[1].strip())))
    return marker, result


def build_alias_if_statements(bieming):
    """把别名映射字典转成 red_sys.py 风格的 if 语句块"""
    lines = []
    for k, v in bieming.items():
        lines.append('    if word == "' + k + '":')
        lines.append('        word = "' + v + '"')
    return "\n".join(lines)


def build_jieba_add_words(Names):
    """为 jieba 添加自定义人名词"""
    lines = []
    for name in Names:
        if len(name) >= 2:
            lines.append('jieba.add_word("' + name + '")')
    return "\n".join(lines)


def build_char_list(Names):
    """生成 Names 列表字面量"""
    items = ['"' + n + '"' for n in Names]
    return "[" + ", ".join(items) + "]"


def build_menu_functions(novel_name, marker, default_char):
    """生成 showFunctionWindow 中的硬编码函数调用"""
    txt_file = novel_name + ".txt"
    cipin_file = novel_name + "_词频.txt"
    lines = []
    lines.append('        if fun == \'1\':')
    lines.append('            wordFreq("' + txt_file + '", 20)')
    lines.append('        elif fun == \'2\':')
    lines.append('            getWordCloud("' + cipin_file + '")')
    lines.append('        elif fun == \'3\':')
    lines.append('            chapter("' + txt_file + '", "' + marker + '")')
    lines.append('        elif fun == \'4\':')
    lines.append('            name_chuchang("' + txt_file + '", "' + default_char + '", "' + marker + '")')
    lines.append('        elif fun == \'5\':')
    lines.append('            beixi_figure("' + txt_file + '", "' + marker + '")')
    lines.append('        elif fun == \'6\':')
    lines.append('            chaperwordscount("' + txt_file + '", "' + marker + '")')
    lines.append('        elif fun == \'7\':')
    lines.append('            relationnet("' + txt_file + '", "' + marker + '")')
    lines.append('        elif fun == \'0\':')
    return "\n".join(lines)


def generate_novel_py(novel_name, marker, Names, bieming, default_char, class_info="", check_user="admin", check_pass="123456"):
    """生成仿 red_sys.py 的单文件小说分析脚本"""
    txt_file = novel_name + ".txt"
    cipin_file = novel_name + "_词频.txt"
    cloud_file = novel_name + "cloud_star.png"

    alias_block = build_alias_if_statements(bieming)
    jieba_add_block = build_jieba_add_words(Names)
    char_list = build_char_list(Names)
    menu_calls = build_menu_functions(novel_name, marker, default_char)

    code = '''import jieba
import wordcloud
import imageio
import matplotlib.pyplot as plt
import networkx as nx
import matplotlib
import re

# 词云蒙版图片
bg_pic = imageio.v2.imread('star.jpg')

# jieba 自定义词典:添加人名,避免被错误切分
''' + jieba_add_block + '''

# 主要人物列表(网络搜索确认)
Names = ''' + char_list + '''

# 别名映射:把不同称呼统一到标准名
def _biaming(word):
''' + alias_block + '''
    return word


def getText(xiaoshuo_lujing):
    """读取小说文件"""
    f = open(xiaoshuo_lujing, "r", encoding="utf-8")
    text = f.read()
    f.close()
    return text


def stopwordslist(tingyongci_lujing):
    """读取停用词表"""
    stopwords = [line.strip() for line in open(tingyongci_lujing, 'r', encoding='utf-8').readlines()
                 if line.strip() and not line.strip().startswith("#")]
    return stopwords


def wordFreq(xiaoshuo_lujing, topn):
    """分词并统计指定数量的高频词"""
    text = getText(xiaoshuo_lujing)
    words = jieba.lcut(text.strip())
    counts = {}
    stopwords = stopwordslist('my_stop_words.txt')
    for word in words:
        if len(word) == 1:
            continue
        elif word not in stopwords:
            word = _biaming(word)
            counts[word] = counts.get(word, 0) + 1
    items = list(counts.items())
    items.sort(key=lambda x: x[1], reverse=True)
    out = xiaoshuo_lujing[:-4] + '_词频.txt'
    f = open(out, "w", encoding="utf-8")
    for i in range(min(topn, len(items))):
        word, count = items[i]
        f.writelines("{}\\t{}\\n".format(word, count))
    f.close()
    print("词频已经生成:", out)


def getWordCloud(cipin_lujing):
    """生成词云图片"""
    f = open(cipin_lujing, 'r', encoding='utf-8')
    text = f.read()
    f.close()
    wcloud = wordcloud.WordCloud(
        font_path=r'C:\\Windows\\Fonts\\simhei.ttf',
        background_color="white", width=1000,
        max_words=500,
        mask=bg_pic,
        height=860, margin=2
    ).generate(text)
    wcloud.to_file("''' + cloud_file + '''")
    plt.imshow(wcloud)
    plt.axis('off')
    plt.show()
    print("词云已经生成")


def chapter(xiaoshuo_lujing, marker):
    """分割章节,返回起始位置列表"""
    s = getText(xiaoshuo_lujing)
    lst_chapter = []
    pattern = "第[一-龥]+" + marker
    chapter_matches = re.findall(pattern, s)
    for x in chapter_matches:
        if x not in lst_chapter and len(x) <= 5:
            lst_chapter.append(x)
    print(lst_chapter)
    lst_start_chapterindex = []
    for x in lst_chapter:
        lst_start_chapterindex.append(s.index(x))
    print(lst_start_chapterindex)
    lst_end_chapterindex = lst_start_chapterindex[1:] + [len(s)]
    lst_chapterindex = list(zip(lst_start_chapterindex, lst_end_chapterindex))
    print(lst_chapterindex)
    print("章回已分割")
    return (lst_chapterindex, lst_chapter)


def name_chuchang(xiaoshuo_lujing, renwu_ming, marker):
    """统计指定人物在各章节的出场次数并绘制折线图"""
    lst_chapterindex1 = chapter(xiaoshuo_lujing, marker)
    lst_chapterindex = lst_chapterindex1[0]
    s = getText(xiaoshuo_lujing)
    cnt_renwu = []
    num_chapters = len(lst_chapterindex)
    for ii in range(num_chapters):
        start = lst_chapterindex[ii][0]
        end = lst_chapterindex[ii][1]
        cnt_renwu.append(s[start:end].count(renwu_ming))
    print(cnt_renwu)
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.figure(figsize=(18, 4))
    plt.plot(cnt_renwu, label=renwu_ming + "出场次数")
    plt.xlabel("章节数", fontproperties='SimHei')
    plt.ylabel("出场次数", fontproperties='SimHei')
    plt.legend()
    plt.title("《''' + novel_name + '''》--" + renwu_ming + "出场次数", fontproperties='SimHei')
    plt.show()


def beixi_figure(xiaoshuo_lujing, marker):
    """统计每章悲喜(笑/哭)词频并绘制对比图"""
    lst_chapterindex1 = chapter(xiaoshuo_lujing, marker)
    lst_chapterindex = lst_chapterindex1[0]
    s = getText(xiaoshuo_lujing)
    cnt_laugh = []
    cnt_cry = []
    num_chapters = len(lst_chapterindex)
    for ii in range(num_chapters):
        start = lst_chapterindex[ii][0]
        end = lst_chapterindex[ii][1]
        cnt_laugh.append(s[start:end].count("笑") + s[start:end].count("喜"))
        cnt_cry.append(s[start:end].count("哭") + s[start:end].count("悲"))
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.figure(figsize=(18, 4))
    plt.plot(cnt_laugh, label="笑和喜")
    plt.plot(cnt_cry, label="哭和悲")
    plt.xlabel("章节数", fontproperties='SimHei')
    plt.ylabel("出现次数", fontproperties='SimHei')
    plt.legend()
    plt.title("《''' + novel_name + '''》悲喜变化图", fontproperties='SimHei')
    plt.show()


def chaperwordscount(xiaoshuo_lujing, marker):
    """统计每章段落数和字数,绘制散点图"""
    lst_chapterindex1 = chapter(xiaoshuo_lujing, marker)
    lst_chapterindex = lst_chapterindex1[0]
    lst_chapter = lst_chapterindex1[1]
    s = getText(xiaoshuo_lujing)
    cnt_chap = []
    cnt_word = []
    num_chapters = len(lst_chapterindex)
    for ii in range(num_chapters):
        start = lst_chapterindex[ii][0]
        end = lst_chapterindex[ii][1]
        cnt_chap.append(s[start:end].count("\\n"))
        cnt_word.append(len(s[start:end]))
    plt.figure(figsize=(8, 6))
    plt.scatter(cnt_chap, cnt_word)
    for ii in range(num_chapters):
        plt.text(cnt_chap[ii] - 2, cnt_word[ii] + 100, lst_chapter[ii],
                 fontproperties='SimHei', size=7)
    plt.xlabel("章节段数", fontproperties='SimHei')
    plt.ylabel("章节字数", fontproperties='SimHei')
    plt.title("《''' + novel_name + '''》章回散点图", fontproperties='SimHei')
    plt.show()


def relationnet(xiaoshuo_lujing, marker):
    """生成主要人物社交关系网络图"""
    s = getText(xiaoshuo_lujing)
    relations = {}
    lst_para = s.split('\\n')
    for text in lst_para:
        for name1 in Names:
            if name1 in text:
                for name2 in Names:
                    if name2 in text and name1 != name2 and (name2, name1) not in relations:
                        relations[(name1, name2)] = relations.get((name1, name2), 0) + 1
    maxRela = max([v for k, v in relations.items()])
    relations = {k: v / maxRela for k, v in relations.items()}
    print(relations.items(), maxRela)
    matplotlib.rcParams['font.sans-serif'] = ['SimHei']
    plt.figure(figsize=(15, 15))
    G = nx.Graph()
    for k, v in relations.items():
        G.add_edge(k[0], k[1], weight=v)
    elarge = [(u, v) for (u, v, d) in G.edges(data=True) if d['weight'] > 0.6]
    emidle = [(u, v) for (u, v, d) in G.edges(data=True)
              if (d['weight'] > 0.3) & (d['weight'] <= 0.6)]
    esmall = [(u, v) for (u, v, d) in G.edges(data=True) if d['weight'] <= 0.3]

    pos = nx.spring_layout(G)
    nx.draw_networkx_nodes(G, pos, alpha=0.8, node_size=800)
    nx.draw_networkx_edges(G, pos, edgelist=elarge, width=2.5, alpha=0.9, edge_color='g')
    nx.draw_networkx_edges(G, pos, edgelist=emidle, width=1.5, alpha=0.6, edge_color='y')
    nx.draw_networkx_edges(G, pos, edgelist=esmall, width=1, alpha=0.4, edge_color='b', style='dashed')
    nx.draw_networkx_labels(G, pos, font_size=12)
    plt.axis('off')
    plt.title("《''' + novel_name + '''》主要人物社交关系网络图")
    plt.show()

    pos = nx.circular_layout(G)
    nx.draw_networkx_nodes(G, pos, alpha=0.6, node_size=800)
    nx.draw_networkx_edges(G, pos, edgelist=elarge, width=2.5, alpha=0.9, edge_color='g')
    nx.draw_networkx_edges(G, pos, edgelist=emidle, width=1.5, alpha=0.6, edge_color='y')
    nx.draw_networkx_edges(G, pos, edgelist=esmall, width=1, alpha=0.2, edge_color='b', style='dashed')
    nx.draw_networkx_labels(G, pos, font_size=12)
    plt.axis('off')
    plt.title("《''' + novel_name + '''》主要人物社交关系网络图")
    plt.show()


def printStar():
    """打印分隔星号线"""
    print("******************************************************")


def check():
    """登录验证"""
    username = input("用户名：").strip()
    password = input("密码：").strip()
    if username == "''' + check_user + '''" and password == "''' + check_pass + '''":
        return True
    return False


def showFunctionWindow():
    """主菜单循环:提供词频/词云/章回/出场/悲喜/散点/关系网功能"""
    while True:
        printStar()
        print("******欢迎进入《''' + novel_name + '''》中文文本分析系统******")
        print("*''' + class_info + '''")
        print("*1.《''' + novel_name + '''》--生成词频")
        print("*2.《''' + novel_name + '''》--生成词云")
        print("*3.《''' + novel_name + '''》--分割章回")
        print("*4.《''' + novel_name + '''》--每章人物出场次数")
        print("*5.《''' + novel_name + '''》--画悲喜图")
        print("*6.《''' + novel_name + '''》--章回段落数的散点图")
        print("*7.《''' + novel_name + '''》--主要人物社交关系网络图")
        print("*0.《''' + novel_name + '''》--退出系统")
        printStar()
        fun = input("请选择功能号(1-7是功能,0是退出系统):")
''' + menu_calls + '''
            print("您已退出系统")
            break


def main():
    """程序入口:先登录验证,再进入主菜单"""
    if check():
        showFunctionWindow()
    else:
        print("你输入用户名或密码有错误,请重新输入")


if __name__ == "__main__":
    main()
# chapter marker: ''' + marker + '''
# generated by novel-analyzer skill
'''
    return code


def main():
    if len(sys.argv) < 6:
        print("用法: uv run python build_novel_py.py <小说名> <章节标记> <默认人物> <人物列表文件> <别名文件>")
        print("示例: uv run python build_novel_py.py 红楼梦 回 宝玉 names.txt aliases.txt")
        sys.exit(1)

    novel_name = sys.argv[1]
    marker = sys.argv[2]
    default_char = sys.argv[3]
    names_file = sys.argv[4]
    alias_file = sys.argv[5]

    Names = [line.strip() for line in read_file(names_file).strip().split("\n") if line.strip()]

    bieming = {}
    for line in read_file(alias_file).strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) == 2:
            bieming[parts[0].strip()] = parts[1].strip()

    class_info = "班级：；学号：；姓名："
    code = generate_novel_py(novel_name, marker, Names, bieming, default_char, class_info=class_info)

    out_path = novel_name + ".py"
    write_file(out_path, code)
    print("已生成:", os.path.abspath(out_path))


if __name__ == "__main__":
    main()
