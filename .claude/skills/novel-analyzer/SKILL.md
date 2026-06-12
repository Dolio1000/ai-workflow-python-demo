---
name: novel-analyzer
description: Use when the user wants to analyze a Chinese novel and generate a hard-coded Python script in the style of red_sys.py for word frequency, word cloud, chapter segmentation, character appearance, emotion trends, and character relationship networks.
---

# Novel Analyzer

对中文小说进行流程化分析,生成一个仿写 `red_sys.py` 的 `<小说名>.py` 文件。

## 触发条件

用户想要分析一部中文小说,例如:
- "帮我分析红楼梦"
- "生成武林外史的分析程序"
- "做个小说文本分析系统"

## 前置条件

- 项目使用 `uv` 管理 Python 环境
- 已安装: `jieba`, `wordcloud`, `matplotlib`, `networkx`, `imageio`, `pillow`
- 小说 `.txt` 文件存在于项目目录中
- `red_sys.py` 和 `star.jpg` 已拷贝到 `.claude/skills/novel-analyzer/`

## 核心原则

1. **不读取小说内容进行分析决策** — 用 Python 程序处理文本,人只读程序的输出结果。
2. **硬编码参数** — 生成的 `<小说名>.py` 中,路径、人物列表、章节标记、目标人物、班级学号姓名、登录账号密码等全部直接写死在代码里。
3. **仿写 `red_sys.py`** — 函数结构、命名风格、注释风格尽量保持一致。
4. **单文件多函数** — 所有功能写在一个 `.py` 文件中。
5. **别名用 `if` 语句** — 不用字典,按 `red_sys.py` 风格逐个判断。
6. **默认目标人物为最高频人物** — 不再询问用户。
7. **章节数不硬编码** — 使用 `len(lst_chapterindex)`。
8. **章节标记自动检测** — 在 `jieba_fc.py` 阶段检测,硬编码到生成的脚本中。
9. **网络搜索先于词频迭代** — 先获得"已知人物清单",再判断词频前 15 是否都是人物。
10. **循环上限 5 次** — 避免无限循环。

## 文件结构

```
.claude/skills/novel-analyzer/
├── SKILL.md              # 本文件
├── red_sys.py            # 参考代码
├── star.jpg              # 词云形状蒙版
├── jieba_fc.py           # 分词与 150 词频统计
└── build_novel_py.py     # 生成最终的 <小说名>.py
```

## 整体流程

1. 把 `star.jpg` 复制到项目根目录,方便生成的脚本用相对路径读取。
2. **连网查询**小说主要人物列表,形成候选人物清单。
3. **循环运行 `jieba_fc.py`**:最多 5 次,让词频前 15 尽量都是人物。
4. **交叉验证** jieba 前 15 词频与网络人物清单,确定最终 `Names` 列表。
5. **确定别名映射**,生成 `_biaming()` 中的 `if` 语句块。
6. **调用 `build_novel_py.py`**,生成 `<小说名>.py`。
7. 运行语法检查,确认输出文件可用。

---

## 执行步骤

### 第 1 步: 复制参考文件到项目根目录

```bash
cp ".claude/skills/novel-analyzer/star.jpg" "star.jpg"
```

### 第 2 步: 连网搜索主要人物

用 `WebSearch` 搜索:
- `<小说名> 主要人物 列表`
- `<小说名> 主要人物`

目标: 获得 **15 个左右主要人物名**,记录为候选清单。

### 第 3 步: 迭代运行 jieba_fc.py (最多 5 次)

```bash
uv run python .claude/skills/novel-analyzer/jieba_fc.py <小说文件名>
```

#### 3.1 第一次运行

会生成:
- `<小说名>_150_词频.txt`
- `my_stop_words.txt` (种子停用词)

#### 3.2 检查前 15 词

读取 `<小说名>_150_词频.txt` 的前 15 行:
- 全部在已知人物清单中 → 进入第 4 步
- 存在非人物词 → 进入 3.3

#### 3.3 追加停用词

把前 15 中的**非人物词**(两字以上)追加到 `my_stop_words.txt`:

```bash
echo "什么" >> my_stop_words.txt
echo "一个" >> my_stop_words.txt
```

注意不要把人名加进去。追加前逐个对照第 2 步的人物清单。

#### 3.4 重新运行

```bash
uv run python .claude/skills/novel-analyzer/jieba_fc.py <小说文件名>
```

#### 3.5 终止条件

满足任一条件即停止:
- 前 15 词都是人物名
- 已循环 5 次
- 连续 2 次前 15 词完全相同(收敛)

### 第 4 步: 交叉验证人物列表

将 jieba 前 15 与网络人物清单交叉:
- 两边都出现 → 保留
- jieba 有但网络没提 → 保留(可能是别名或重要配角)
- 网络有但 jieba 没进前 15 → 可补充进 `Names`

最终形成一个约 15 人的 `Names` 列表,保存到临时文件 `names.txt`,每行一个人名。

### 第 5 步: 确定默认目标人物

取 jieba 词频最高的人名作为默认目标人物,用于"每章人物出场次数"功能。

### 第 6 步: 确定别名映射

根据网络搜索和词频结果,整理人物别名字典,保存到 `aliases.txt`,格式:

```
凤姐儿\t凤姐
老太太\t贾母
林妹妹\t黛玉
```

### 第 7 步: 生成 <小说名>.py

```bash
uv run python .claude/skills/novel-analyzer/build_novel_py.py <小说名> <章节标记> <默认人物> names.txt aliases.txt
```

例如:

```bash
uv run python .claude/skills/novel-analyzer/build_novel_py.py 红楼梦 回 宝玉 names.txt aliases.txt
```

生成位置: `E:\1\<小说名>.py` (与小说同目录)

生成的脚本特点:
- `Names` 列表硬编码
- `_biaming()` 中别名用 `if` 判断
- `jieba.add_word(...)` 为每个人名添加自定义词典
- `showFunctionWindow()` 中函数调用使用字面量路径
- 班级/学号/姓名显示行留空: `班级：；学号：；姓名：`
- 登录验证默认用户名 `admin`, 密码 `123456`

### 第 8 步: 语法验证

```bash
.venv/Scripts/python -m py_compile <小说名>.py
```

### 第 9 步: 告知用户

```
已生成 <小说名>.py!
运行方式: uv run python <小说名>.py
默认登录: admin / 123456
```

---

## 工具脚本说明

### `jieba_fc.py`

```bash
uv run python .claude/skills/novel-analyzer/jieba_fc.py <小说路径> [人物名]
```

- 自动检测 `第X回` / `第X章` / `第X节`
- 输出 `<小说名>_150_词频.txt`,头部带 `# marker: X`
- 维护 `my_stop_words.txt`
- 可选传入 `[人物名]` 查看该人物在前 150 中的排名

### `build_novel_py.py`

```bash
uv run python .claude/skills/novel-analyzer/build_novel_py.py <小说名> <章节标记> <默认人物> <names.txt> <aliases.txt>
```

- 读取 `names.txt` (每行一个人名) 和 `aliases.txt` (别名\t标准名)
- 生成仿 `red_sys.py` 的单文件脚本

---

## 重要规则

1. **不读取小说内容** — 只用 Python 程序处理分析。
2. **硬编码参数** — 函数调用和菜单中的路径直接硬编码,不用变量。
3. **仿写 `red_sys.py`** — 函数结构、变量命名、风格尽量一致。
4. **单文件多函数** — 所有函数写在一个 `.py` 文件中。
5. **别名用 `if` 语句** — 不用字典,按 `red_sys.py` 风格写 `if` 判断。
6. **班级/学号/姓名硬编码留空** — 用户手动填写。
7. **默认目标人物为最高频人物** — 直接使用,不询问用户。
8. **章节数不硬编码** — 使用 `len(lst_chapterindex)`。
9. **章节标记自动检测** — 在 `jieba_fc.py` 阶段检测,硬编码到生成的 `.py` 中。
10. **wordFreq 最终 topn=20** — 生成的菜单中调用 `wordFreq("<小说名>.txt", 20)`。
11. **循环上限 5 次** — 不要无限循环。
12. **网络搜索先于词频迭代** — 必须先有"已知人物清单"作为判定基准。
