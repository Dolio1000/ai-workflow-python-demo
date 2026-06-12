import jieba
import wordcloud
import imageio
import matplotlib.pyplot as plt
import networkx as nx
import matplotlib

#from imageio import imread
#import imageio.v2 as imread
bg_pic = imageio.v2.imread('dog.jpeg')  # 读入形状图片


#1.读取红楼梦小说文件
def getText(filepath):
    file = open(filepath,"r",encoding="utf-8")
    text = file.read()    
    file.close()
    return text
#print(getText("红楼梦.txt"))

#2.停用此表
def stopwordslist(filepath):  
    stopwords = [line.strip() for line in open(filepath, 'r', encoding='utf-8').readlines()]  
    return stopwords

#3.对红楼梦文件进行分词并统计词频
def wordFreq(filepath,text,topn):
    words  = jieba.lcut(text.strip())
    counts = {}
    stopwords = stopwordslist('my_stop_words.txt')
    for word in words:
        if len(word) == 1:
            continue
        elif word not in stopwords:
            if word == "凤姐儿" or word == "王熙凤":
                word = "凤姐"
            counts[word] = counts.get(word,0) + 1        
    items = list(counts.items())
    items.sort(key = lambda x:x[1], reverse = True)
    f = open(filepath[:-4]+'_词频.txt', "w")
    for i in range(topn):
        word, count = items[i]
        f.writelines("{}\t{}\n".format(word, count))
    f.close()
    print("词频已经生成")
    
def getWordCloud(filepath):
    f = open(filepath,'r')
    text = f.read()
    f.close()
    wcloud=wordcloud.WordCloud(font_path = r'C:\Windows\Fonts\simhei.ttf',
                                background_color = "white",width=1000,
                                 max_words = 500,
                                 mask = bg_pic, # mask参数设置词云形状
                  height = 860, margin = 2).generate(text)

    wcloud.to_file("红楼梦cloud_star.png")
    #  显示词云图片
    plt.imshow(wcloud)
    plt.axis('off')
    plt.show()
    print("词云已经生成")

def chapter():
    f = open('红楼梦.txt','r',encoding='utf-8') 
    s = f.read()
    import re
    lst_chapter = []
    chapter = re.findall("第[\u4E00-\u9FA5]+回", s)#"第([\u4E00-\u9FA5]+)回"返回第和回中间的内容    
    for x in chapter:
        if x not in lst_chapter and len(x)<=5:
            lst_chapter.append(x)
    print(lst_chapter)
    lst_start_chapterindex = []
    for x in lst_chapter:
         lst_start_chapterindex.append(s.index(x))
    print(lst_start_chapterindex)
    lst_end_chapterindex = lst_start_chapterindex[1:]+[len(s)]
    lst_chapterindex=list(zip(lst_start_chapterindex,lst_end_chapterindex))    
    print(lst_chapterindex)
    print("章回已分割")
    return (lst_chapterindex,lst_chapter)

def liulaolaocount():
    #计算每回刘姥姥出现次数
    cnt_liulaolao = []
    lst_chapterindex1 = chapter()
    lst_chapterindex = lst_chapterindex1[0]
    f = open('红楼梦.txt','r',encoding='utf-8')
    s = f.read()
    for ii in range(120):
        start = lst_chapterindex[ii][0]
        end = lst_chapterindex[ii][1]
        cnt_liulaolao.append(s[start:end].count("刘姥姥"))
    print(cnt_liulaolao)
    plt.rcParams['font.sans-serif']=['SimHei']
    plt.figure(figsize=(18,4))
    plt.plot(cnt_liulaolao,label="刘姥姥出场次数")
    plt.xlabel("章节数",fontproperties='SimHei')
    plt.ylabel("出场次数",fontproperties='SimHei')
    plt.legend()
    plt.title("《红楼梦》--刘姥姥三进荣国府",fontproperties='SimHei')
    plt.show()

def red_laughcry():
    #计算每回苦笑悲喜次数
    lst_chapterindex1 = chapter()
    lst_chapterindex = lst_chapterindex1[0]
    f = open('红楼梦.txt','r',encoding='utf-8')
    s = f.read()
    cnt_laugh=[]
    cnt_cry=[]
    for ii in range(120):
        start=lst_chapterindex[ii][0]
        end=lst_chapterindex[ii][1]
        cnt_laugh.append(s[start:end].count("笑")+s[start:end].count("喜"))
        cnt_cry.append(s[start:end].count("哭")+s[start:end].count("悲"))
    #画悲喜图   
    plt.rcParams['font.sans-serif']=['SimHei'] #用来正常显示中文标签
    plt.figure(figsize=(18,4))
    plt.plot(cnt_laugh,label="笑和喜")
    plt.plot(cnt_cry,label="哭和悲")
    plt.xlabel("章节数",fontproperties='SimHei')
    plt.ylabel("出现次数",fontproperties='SimHei')
    plt.legend()
    plt.title("《红楼梦》120回悲喜变化图",fontproperties='SimHei')
    plt.show()

def chaperwordscount():
    #计算每一回含有多少段、多少字
    lst_chapterindex1 = chapter()
    lst_chapterindex = lst_chapterindex1[0]
    lst_chapter = lst_chapterindex1[1]
    f = open('红楼梦.txt','r',encoding='utf-8')
    s = f.read()
    cnt_chap=[]
    cnt_word=[]
    for ii in range(120):
        start=lst_chapterindex[ii][0]
        end=lst_chapterindex[ii][1]
        cnt_chap.append(s[start:end].count("\n"))
        cnt_word.append(len(s[start:end]))
    ## 字长和段落数的散点图    
    plt.figure(figsize=(8,6))
    plt.scatter(cnt_chap,cnt_word)
    for ii in range(120):
        plt.text(cnt_chap[ii]-2,cnt_word[ii]+100,lst_chapter[ii],fontproperties='SimHei',size = 7)
    plt.xlabel("章节段数",fontproperties='SimHei')
    plt.ylabel("章节字数",fontproperties='SimHei')
    plt.title("《红楼梦》120回",fontproperties='SimHei')
    plt.show()

def relationnet():
    # 生成人物关系权重
    Names=['宝玉','凤姐','贾母','黛玉','王夫人','老太太','袭人','贾琏','平儿','宝钗','薛姨妈','探春','鸳鸯',
       '贾政','晴雯','湘云','刘姥姥','邢夫人','贾珍','紫鹃','香菱','尤氏','薛蟠','贾赦']
    f = open('红楼梦.txt','r',encoding='utf-8')
    s = f.read()
    relations={}
    lst_para=s.split('\n') #按段落划分，假设在同一段落中出现的人物具有共现关系
    for text in lst_para:
        for name1 in Names:
            if name1 in text:
                for name2 in Names:
                    if name2 in text and name1!=name2 and (name2,name1) not in relations:
                        relations[(name1,name2)]=relations.get((name1,name2),0)+1
                        
    #print(relations.items())
    maxRela=max([v for k,v in relations.items()])
    relations={k:v/maxRela for k,v in relations.items()}
    print(relations.items(),maxRela)
    matplotlib.rcParams['font.sans-serif'] = ['SimHei']
    plt.figure(figsize=(15,15))
    G=nx.Graph()

    for k,v in relations.items():
        G.add_edge(k[0],k[1],weight = v)

    elarge=[(u,v) for (u,v,d) in G.edges(data=True)
            if d['weight'] >0.6]

    emidle = [(u,v) for (u,v,d) in G.edges(data=True)
              if (d['weight'] >0.3) & (d['weight'] <= 0.6)]

    esmall=[(u,v) for (u,v,d) in G.edges(data=True)
            if d['weight'] <=0.3]
    pos=nx.spring_layout(G) 

    nx.draw_networkx_nodes(G,pos,alpha=0.8,node_size= 800)

    nx.draw_networkx_edges(G,pos,edgelist=elarge,width=2.5,
                           alpha=0.9,edge_color='g')

    nx.draw_networkx_edges(G,pos,edgelist=emidle,width=1.5,
                           alpha=0.6,edge_color='y')

    nx.draw_networkx_edges(G,pos,edgelist=esmall,width=1,
                           alpha=0.4,edge_color='b',style='dashed')

    nx.draw_networkx_labels(G,pos,font_size= 12)
    plt.axis('off')
    plt.title("《红楼梦》主要人物社交关系网络图")
    plt.show()

    #布局模型
    pos=nx.circular_layout(G)
    nx.draw_networkx_nodes(G,pos,alpha=0.6,node_size = 800)
    #alpha是透明度，width是连接线的宽度
    nx.draw_networkx_edges(G,pos,edgelist=elarge,width=2.5,
                           alpha=0.9,edge_color='g')
    nx.draw_networkx_edges(G,pos,edgelist=emidle,width=1.5,
                           alpha=0.6,edge_color='y')
    nx.draw_networkx_edges(G,pos,edgelist=esmall,width=1,
                           alpha=0.2,edge_color='b',style='dashed')
    nx.draw_networkx_labels(G,pos,font_size=12)
    plt.axis('off')
    plt.title("《红楼梦》主要人物社交关系网络图")
    plt.show()

def printStar():
    print("******************************************************")

def check():
    username = input("用户名：").strip()
    password = input("密码：").strip()
    if username == "admin" and password=="123456": #username是你的姓名，password是你的学号
        return True
    return False

def showFunctionWindow():
    printStar()
    print("******欢迎进入红楼梦中文文本分析系统******")
    print("*班级：xxxx；学号：12345678；姓名：张三")
    print("*1.《红楼梦》--生成词频")
    print("*2.《红楼梦》--生成词云")
    print("*3.《红楼梦》--分割章回")
    print("*4.《红楼梦》--每章刘姥姥出现次数")
    print("*5.《红楼梦》--画悲喜图")
    print("*6.《红楼梦》--章回段落数的散点图")
    print("*7.《红楼梦》--主要人物社交关系网络图")
    print("*0.《红楼梦》--退出系统")
    printStar()
    fun = input("请选择功能号(1-7是功能,0是退出系统):")
    while(1):
        if fun=='1':
            text = getText("红楼梦.txt")
            wordFreq("红楼梦.txt",text,300)
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '2':
            getWordCloud("红楼梦_词频.txt")
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '3':
            chapter()
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '4':
            liulaolaocount()
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '5':
            red_laughcry()
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '6':
            chaperwordscount()
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '7':
            relationnet()
            fun = input("请选择功能号(1-7是功能,0是退出系统):")
        elif fun == '0':
            print("您已退出系统")
            break

 #系统主函数
def main():
    if check():        
        showFunctionWindow()        
    else:
        print("你输入用户名或密码有错误,请重新输入")
    
# 入口判断
if __name__ == "__main__":
    main()   


       

#text = getText("红楼梦.txt")
#wordFreq("红楼梦.txt",text,300)
#getWordCloud("红楼梦_词频.txt")
#chapter()
#liulaolaocount()
#red_laughcry()
#chaperwordscount()
#relationnet()
