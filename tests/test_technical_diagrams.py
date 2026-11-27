"""Regression checks for diagram-bearing lessons and upgraded Markdown rendering; no TeX install required."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


renderer = load_module("render_study_pdf")
compiler = load_module("compile_study_pdf")

PICTURE = r"""\begin{tikzpicture}
\node[draw] (g) {$\frac{1}{s+1}$};
\draw[-{Stealth}] (-2,0) -- (g.west);
\end{tikzpicture}"""
FENCED = "```tikz\n" + PICTURE + "\n```"


class TechnicalDiagramTests(unittest.TestCase):
    def test_existing_text_math_and_table(self):
        result = renderer.body_tex(
            "# 标题\n\n文字 **重点** 和 $G(s)$。\n\n"
            "| 变量 | 含义 |\n| --- | --- |\n| $r$ | 输入 |\n\n"
            "- 一个要点\n", "errors", "compact")
        self.assertIn(r"\chaptertitle{标题}", result)
        self.assertIn(r"文字 \textbf{重点} 和 $G(s)$。", result)
        self.assertIn(r"$r$ & 输入", result)
        self.assertIn(r"\item 一个要点", result)

    def test_tikz_is_vector_source_at_its_text_position(self):
        result = renderer.body_tex("图前\n\n" + FENCED + "\n\n图后", "diagram", "compact")
        self.assertIn(PICTURE, result)
        self.assertNotIn(r"\begin{verbatim}", result)
        self.assertNotIn(r"\begin{figure}", result)
        self.assertLess(result.index("图前"), result.index(PICTURE))
        self.assertLess(result.index(PICTURE), result.index("图后"))

    def test_code_contents_not_parsed_as_markdown(self):
        code = '# not a heading\n    $variable = 2\n|a|b|\n**A1.** literal'
        result = renderer.body_tex("```python\n" + code + "\n```", "day", "loose")
        self.assertIn("\\begin{verbatim}\n" + code + "\n\\end{verbatim}", result)
        self.assertNotIn(r"\chaptertitle", result)
        self.assertNotIn(r"\QuestionSpace", result)

    def test_long_and_tilde_fences(self):
        source = "~~~~text\n```\n~~~~~\n\n````tikz\n" + PICTURE + "\n`````"
        result = renderer.body_tex(source, "diagram", "compact")
        self.assertIn("\\begin{verbatim}\n```\n\\end{verbatim}", result)
        self.assertIn(PICTURE, result)

    def test_loose_question_space_follows_all_conditions_and_figure(self):
        source = ("## 独立练习\n\n**A1.** 求输出。\n\n" + FENCED
                  + "\n\n补充条件：零初始状态。\n\n"
                  "**A2.** 判断稳定性。\n\n## 答案\n\n答案文本。")
        result = renderer.body_tex(source, "day", "loose")
        positions = [result.index(fragment) for fragment in (
            r"\CompactQuestion{A1}", PICTURE, "补充条件", r"\QuestionSpace{23}",
            r"\CompactQuestion{A2}", r"\QuestionSpace{26}", r"\section{答案}",
        )]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(result.count(r"\QuestionSpace{"), 2)

    def test_after_class_exercises_place_space_after_summary(self):
        source = (
            "## 课后练习\n\n"
            "### 练习 1 · 74LS138 地址译码\n\n"
            "#### 原题\n\n设计 32 端口译码电路。\n\n"
            "#### 简明答案\n\n低五位片内寻址。\n\n"
            "#### 详细解析\n\n1. 先定低位。\n2. 再定片选。\n\n"
            "#### 题型与模型总结\n\n三步拆线法。\n\n"
            "<!-- space: 80mm -->\n\n"
            "### 挑战练习 2 · GPIO 原理\n\n"
            "#### 原题\n\n分析 P0 与 P1。\n\n"
            "#### 简明答案\n\nP0 为开漏。\n\n"
            "## 课程依据\n\n原课件。"
        )
        result = renderer.body_tex(source, "day", "loose")
        positions = [result.index(fragment) for fragment in (
            r"\section{课后练习}",
            r"\subsection{练习 1 · 74LS138 地址译码}",
            r"\subsubsection{原题}",
            r"\subsubsection{简明答案}",
            r"\subsubsection{详细解析}",
            r"\subsubsection{题型与模型总结}",
            r"\QuestionSpace{80}",
            r"\subsection{挑战练习 2 · GPIO 原理}",
            r"\QuestionSpace{55}",
            r"\section{课程依据}",
        )]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(result.count(r"\QuestionSpace{"), 2)

    def test_numbered_question_with_level3_answer_keeps_space_at_end(self):
        source = (
            "## 课后练习\n\n"
            "**A1.** 设计译码电路。\n\n"
            "### 简明答案\n\n使用 74LS138。\n\n"
            "### 详细解析\n\n推导过程。\n\n"
            "### 题型与模型总结\n\n三步法。\n\n"
            "**A2.** 另一题。"
        )
        result = renderer.body_tex(source, "day", "loose")
        positions = [result.index(fragment) for fragment in (
            r"\CompactQuestion{A1}",
            r"\subsection{简明答案}",
            r"\subsection{题型与模型总结}",
            r"\QuestionSpace{23}",
            r"\CompactQuestion{A2}",
            r"\QuestionSpace{26}",
        )]
        self.assertEqual(positions, sorted(positions))

    def test_inline_code_italic_quote_and_image(self):
        source = (
            "#### 小结\n\n"
            "指令 `TEST AL, 80H` 检查 *最高位*，符号 `A_0`。\n\n"
            "> 痛点先行：没有锁存器时信号瞬间消失。\n\n"
            "![查询输入电路](images/p70_input.png)\n"
        )
        result = renderer.body_tex(source, "day", "compact")
        self.assertIn(r"\subsubsection{小结}", result)
        self.assertIn(r"\texttt{TEST AL, 80H}", result)
        self.assertIn(r"\emph{最高位}", result)
        self.assertIn(r"\texttt{A\_0}", result)
        self.assertIn(r"\begin{StudyQuote}", result)
        self.assertIn(r"\includegraphics{\detokenize{images/p70_input.png}}", result)
        self.assertIn("查询输入电路", result)

    def test_flexible_mindmap_node_counts_4_to_7(self):
        for kind in ("knowledge", "plan", "day"):
            for count in (4, 5, 6, 7):
                info = {
                    "title": f"测试{count}",
                    "nodes": [{"title": f"节点{i}", "lines": ["要点1", "要点2"]} for i in range(1, count + 1)],
                }
                tex = renderer.map_tex(info, kind)
                self.assertIn(r"\begin{tikzpicture}", tex)
                self.assertIn(f"节点{count}", tex)
        with self.assertRaises(ValueError):
            renderer.map_tex({"title": "太少", "nodes": [{"title": "1", "lines": ["a"]}] * 3}, "day")

    def test_compile_bundles_local_images_to_ascii_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            img_dir = root / "插图"
            img_dir.mkdir()
            img = img_dir / "电路图.png"
            img.write_bytes(b"fake-png-bytes")
            src_tex = root / "课程.tex"
            src_tex.write_text(
                r"\includegraphics{\detokenize{插图/电路图.png}}",
                encoding="utf-8",
            )
            build = root / "build"
            build.mkdir()
            out_tex = compiler.prepare_tex_and_assets(src_tex, build)
            self.assertIn(r"\includegraphics{asset_001.png}", out_tex.read_text(encoding="utf-8"))
            self.assertTrue((build / "asset_001.png").is_file())

    def test_smart_pagination_avoids_orphan_intro_and_bottom_exercises(self):
        source = (
            "# 第四章 根轨迹\n\n导语两段。\n\n"
            "## 单元 1 闭环极点\n\n正文。\n\n"
            "## 单元 2 角度与距离\n\n正文。\n\n"
            "## 课后练习\n\n"
            "### 练习 1 · 求增益\n\n#### 原题\n\n求 K。"
        )
        result = renderer.body_tex(source, "day", "compact")
        # Units use smart Needspace instead of unconditional \clearpage
        self.assertIn(r"\Needspace{18\baselineskip}" + "\n" + r"\section{单元 1 闭环极点}", result)
        self.assertIn(r"\Needspace{18\baselineskip}" + "\n" + r"\section{单元 2 角度与距离}", result)
        self.assertNotIn(r"\clearpage" + "\n" + r"\section{单元 1 闭环极点}", result)
        # Exercises section starts on a fresh page and each exercise guards against page-bottom split
        self.assertIn(r"\clearpage" + "\n" + r"\section{课后练习}", result)
        self.assertIn(r"\Needspace{15\baselineskip}" + "\n" + r"\subsection{练习 1 · 求增益}", result)

    def test_compact_questions_keep_figures_without_answer_spaces(self):
        source = "## 独立练习\n\n**A1.** 看图作答。\n\n" + FENCED
        result = renderer.body_tex(source, "day", "compact")
        self.assertIn(PICTURE, result)
        self.assertNotIn(r"\QuestionSpace", result)

    def test_last_question_is_closed_at_end_of_file(self):
        result = renderer.body_tex(
            "## 错题 1\n\n### 再做一题\n\n**R1.** 作答。\n\n最后条件。",
            "errors", "loose")
        self.assertIn(r"\CompactQuestionColon{R1}", result)
        self.assertTrue(result.endswith(r"\QuestionSpace{42}"))
        self.assertLess(result.index("最后条件"), result.index(r"\QuestionSpace"))

    def test_unclosed_fence_reports_location(self):
        with self.assertRaisesRegex(ValueError, "Unclosed code fence at line 3"):
            renderer.body_tex("# 标题\n\n```tikz\n" + PICTURE, "diagram", "compact")

    def test_malformed_picture_is_not_silently_typeset_as_code(self):
        for content in ("", r"\draw (0,0) -- (1,0);", PICTURE + "\n" + PICTURE,
                        PICTURE.replace(r"\end{tikzpicture}", "")):
            with self.subTest(content=content):
                with self.assertRaisesRegex(ValueError, "TikZ fence at line 1"):
                    renderer.body_tex("```tikz\n" + content + "\n```", "diagram", "compact")

    def test_diagram_document_does_not_require_cover_config(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "lesson.md"
            output = Path(directory) / "lesson.tex"
            source.write_text("# 技术图\n\n" + FENCED, encoding="utf-8")
            renderer.render(source, output, "diagram", "compact", {})
            tex = output.read_text(encoding="utf-8")
            self.assertIn(PICTURE, tex)
            self.assertIn(r"\usetikzlibrary{arrows.meta,positioning,calc,shapes.geometric,fit}", tex)
            self.assertNotIn("学习导图", tex)
            self.assertTrue(tex.endswith("\\end{document}\n"))


if __name__ == "__main__":
    unittest.main()
