# LaTeX 导出与排版指南

本 skill 交付的**每一份 PDF**均须先生成自包含 `.tex`，再通过 XeLaTeX 或 LuaLaTeX 实际编译（使用本机入口 `run-local.ps1`）。最终 PDF 放在对应文件夹顶层，同名 `.tex` 与 Markdown 源稿放在同级 `源文件/` 子目录。

## 一、标准命令

```powershell
# 知识清单 / 备考计划
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' render_study_pdf.py 源文件/知识清单.md 源文件/知识清单.tex --kind knowledge --map-config 源文件/导图.json
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' compile_study_pdf.py 源文件/知识清单.tex 知识清单.pdf

# 每日课程（同一份 Markdown 源稿分别渲染紧凑版与宽松版）
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' render_study_pdf.py 源文件/今日课程.md 源文件/今日课程-紧凑.tex --kind day --layout compact --map-config 源文件/导图.json
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' render_study_pdf.py 源文件/今日课程.md 源文件/今日课程-宽松.tex --kind day --layout loose --map-config 源文件/导图.json
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' compile_study_pdf.py 源文件/今日课程-紧凑.tex D001-紧凑排版型.pdf
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' compile_study_pdf.py 源文件/今日课程-宽松.tex D001-宽松排版型.pdf

# 错题本 / 独立教学配图（无需 --map-config，无导图封面）
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' render_study_pdf.py 源文件/错题本.md 源文件/错题本.tex --kind errors
& 'C:\Users\sora\.codex\skills\good-learning\scripts\run-local.ps1' render_study_pdf.py 源文件/配图说明.md 源文件/配图说明.tex --kind diagram
```

## 二、转换脚本支持的 Markdown 语法与结构约定

[`scripts/render_study_pdf.py`](../scripts/render_study_pdf.py) 已支持本技能全套教学 Markdown 语法：

- **四级标题**：`#`（章标题）、`##`（单元/大节）、`###`（小节/例题/练习题）、`####`（四级小标题，例如练习内的 `原题`、`简明答案`、`详细解析`、`题型与模型总结`）。
- **行内格式**：粗体 `**...**`、斜体 `*...*`、行内代码 `` `...` ``、链接 `[text](url)`、行内数学 `$...$`、独立公式 `$$...$$`、圈号 `①`–`⑩`。
- **块级元素**：无序/有序列表、Markdown 表格、引用块 `> ...`（适合强调直觉理解、核心结论或设计要点）、水平分隔线 `---`。
- **代码与矢量图**：
  - ` ```tikz ... ``` ` 围栏：包含完整的 `\begin{tikzpicture}...\end{tikzpicture}`，在正文原位渲染为矢量图，仅在超出行宽时自动缩小。已预加载 `arrows.meta, positioning, calc, shapes.geometric, fit`。
  - 其他语言的代码围栏（如 ` ```asm `、` ```c `、` ```python `）：原样保留为等宽代码块。
- **嵌入原课件清晰图片**：使用标准 Markdown 图片 `![图题](相对路径或绝对路径)`（例如 `![查询输入接口电路](images/p70_input.png)`）。图片居中原位排版、超宽自动缩放、下方带图题。`compile_study_pdf.py` 编译时会自动收集并复制 `.tex` 引用的本地图片到 ASCII 临时目录，避免 Windows 中文路径编译失败。

## 三、每日课程的推荐标题结构与宽松版留白规则

1. **单元讲解与例题（智能防空页，不留手写空白）**：
   - 使用 `## 单元 1 · ...` 或 `## 1 ...` 组织各知识单元；`## 单元 N` 使用 `\Needspace{18\baselineskip}` 智能分页——页面余量充足时自然衔接（避免开篇导语或 3 行小结独自占满一整页），余量不足时自动另起新页。**严禁为了凑单页而删减正文内容**，单单元自然跨 2–4 页完全正常。
   - 单元内用 `### 例题 1 · ...` 呈现完整例题，并在例题下使用 `#### 原题`、`#### 简明答案`、`#### 详细解析`、`#### 题型与模型总结`（或粗体段首）。例题在紧凑版与宽松版中均**不留手写作答区**。
2. **课后练习（统一置于正文末尾，防题干孤悬页底，宽松版自动留大作答区）**：
   - 正文所有知识与例题结束后，使用 `## 课后练习`（脚本同时兼容 `## 独立练习`、`## 巩固练习` 等标题）开启练习区，自动另起一页。
   - 每道题可用以下任一形式起题（`### 练习 N` 自动附加 `\Needspace{15\baselineskip}`，避免题干吊在页底与答案劈开）：
     - **推荐形式**：`### 练习 1 · 题目标题`（或 `### 挑战练习 1 · 题目标题`），下接 `#### 原题`、`#### 简明答案`、`#### 详细解析`、`#### 题型与模型总结`；
     - **编号形式**：`**A1.** 题干...`（或 `**题1.**`、`1. ...`），下接 `### 简明答案`、`### 详细解析`、`### 题型与模型总结`。
   - **留白位置与高度**：脚本会自动把宽松版的手写作答区（带“手写作答区”标签与可写空间，默认 `55mm`）放置在**本题的答案、解析与模型总结之后**（即下一题或下一大节开始前），从而既保证简明答案紧接原题，又给学习者留出真正够写推导或画图的空间。
   - 若某道电路设计题或长证明题需要更大画图/作答空白，可在该题任意位置单独加一行注释指定高度，例如：`<!-- space: 85mm -->`（或 `<!-- space: 75 -->`）。
   - 如果材料含脚本尚未支持的复杂 LaTeX 宏包或版式，可直接扩展脚本或编写自包含 `.tex`，不得丢弃正文或必要图示。

## 四、封面导图 JSON 配置（支持 4–7 个主节点）

知识清单（`knowledge`）、备考计划（`plan`）与每日课程（`day`）的封面导图从 `--map-config` 指定的 JSON 读取对应键，支持 **4–7 个主节点**（不再强制写死 6 个节点）：

```json
{
  "day": {
    "title": "第五课 输入输出接口",
    "headline": "从总线接口到四种传送机制",
    "tagline": "接口结构 → 地址译码 → 数据传送 → GPIO 内部电路",
    "footnote": "先讲透机理与例题，再集中完成课后练习",
    "nodes": [
      { "title": "接口与编址", "lines": ["锁存器与三态缓冲器", "统一编址 vs 独立编址"] },
      { "title": "地址译码", "lines": ["门电路单口译码", "74LS138 窗口与比较器"] },
      { "title": "查询与握手", "lines": ["D 触发器状态闭环", "输入 JE 与输出 JNE"] },
      { "title": "中断与 DMA", "lines": ["CPU 响应与现场保护", "三种总线分时方式"] },
      { "title": "GPIO 内部电路", "lines": ["开漏 P0 与准双向 P1", "读引脚 vs 读锁存器"] }
    ]
  }
}
```

## 五、错题本与编译检查

- 错题本使用 `--kind errors` 渲染，不加导图封面与开篇说明，首页直接从 `## 错题 1` 开始，第二条起另起一页。
- `compile_study_pdf.py` 会在 ASCII 临时目录中自动调用编译器两遍（默认 `xelatex`，可用 `--compiler lualatex` 切换）以稳定交叉引用并规避 Windows 中文日志路径报错。
- 交付前必须检查编译日志（有无缺字、Overfull 越界）并渲染抽查/逐页检查 PDF：中文、公式、代码块、TikZ/嵌入图片、表格、断页与手写作答区均清晰可读，且紧凑版与宽松版除作答区外正文完全一致。
