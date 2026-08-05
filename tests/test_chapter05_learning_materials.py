import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "chapters/chapter-05/05-tools-guided-lab.ipynb"
EXERCISES = ROOT / "chapters/chapter-05/第05章-Tools-练习题.md"
ARCHIVE = ROOT / "chapters/chapter-05/notes/第05章-Tools-问答归档.md"
DESIGN = ROOT / "docs/chapter-05/design.md"
FLOW_IMAGE = ROOT / "chapters/chapter-05/assets/tools-call-flow.png"


class Chapter05LearningMaterialsTest(unittest.TestCase):
    def load_notebook(self):
        return json.loads(NOTEBOOK.read_text(encoding="utf-8"))

    def notebook_source(self):
        notebook = self.load_notebook()
        return "\n".join("".join(cell.get("source", [])) for cell in notebook["cells"])

    def test_required_files_exist(self):
        self.assertTrue(NOTEBOOK.is_file())
        self.assertTrue(EXERCISES.is_file())
        self.assertTrue(ARCHIVE.is_file())
        self.assertTrue(DESIGN.is_file())
        self.assertTrue(FLOW_IMAGE.is_file())

    def test_notebook_is_valid_v4_with_unique_ids(self):
        notebook = self.load_notebook()
        self.assertEqual(notebook["nbformat"], 4)
        self.assertEqual(notebook["nbformat_minor"], 5)
        cell_ids = [cell.get("id") for cell in notebook["cells"]]
        self.assertTrue(all(cell_ids))
        self.assertEqual(len(cell_ids), len(set(cell_ids)))

    def test_notebook_has_required_learning_sections(self):
        source = self.notebook_source()
        required = [
            "# 第 05 章：Tools 引导式实验",
            "## 0. 上章回顾迷你测",
            "## 1. 课前诊断",
            "## 学习单元一",
            "## 学习单元二",
            "Tool Schema",
            "@tool",
            "AIMessage.tool_calls",
            "ToolMessage",
            "tool_call_id",
            "tools_by_name",
            "assets/tools-call-flow.png",
            "## 最终自测清单",
        ]
        for item in required:
            with self.subTest(item=item):
                self.assertIn(item, source)
        self.assertGreaterEqual(source.count("错误诊所"), 5)

    def test_required_tags_are_present_and_scoped(self):
        notebook = self.load_notebook()
        cells_by_tag = {}
        for cell in notebook["cells"]:
            for tag in cell.get("metadata", {}).get("tags", []):
                cells_by_tag.setdefault(tag, []).append(cell)

        self.assertEqual(len(cells_by_tag.get("requires-api", [])), 1)
        self.assertEqual(len(cells_by_tag.get("exercise", [])), 1)
        self.assertEqual(len(cells_by_tag.get("expected-error", [])), 1)

        api_source = "".join(cells_by_tag["requires-api"][0]["source"])
        self.assertIn("DASHSCOPE_API_KEY", api_source)
        self.assertIn("跳过真实模型调用", api_source)
        self.assertIn("type(exc).__name__", api_source)
        self.assertNotIn("sk-", api_source)

        exercise_source = "".join(cells_by_tag["exercise"][0]["source"])
        self.assertIn("execute_tool_requests", exercise_source)
        if "NotImplementedError" not in exercise_source:
            completed_steps = [
                "messages.append(response)",
                "response.tool_calls",
                "tool_registry.get(",
                ".invoke(tool_call)",
                "messages.append(result)",
                "return messages",
            ]
            for step in completed_steps:
                with self.subTest(step=step):
                    self.assertIn(step, exercise_source)

    def test_no_api_code_cells_execute_in_order(self):
        notebook = self.load_notebook()
        namespace = {"__name__": "__notebook_test__"}
        skipped_tags = {"requires-api", "exercise", "expected-error"}

        for index, cell in enumerate(notebook["cells"]):
            if cell.get("cell_type") != "code":
                continue
            tags = set(cell.get("metadata", {}).get("tags", []))
            if tags & skipped_tags:
                continue
            source = "".join(cell.get("source", []))
            try:
                exec(compile(source, f"notebook-cell-{index}", "exec"), namespace)
            except Exception as exc:
                self.fail(f"无 API 单元 {index} 执行失败：{exc!r}")

    def test_local_loop_preserves_complete_message_chain(self):
        source = self.notebook_source()
        self.assertIn("loop_messages.append(response)", source)
        self.assertIn("if not response.tool_calls", source)
        self.assertIn("selected_tool.invoke(current_call)", source)
        self.assertIn("messages.append(response)  # response 已经是 AIMessage", source)

    def test_exercises_have_14_questions_and_100_points(self):
        text = EXERCISES.read_text(encoding="utf-8")
        questions = re.findall(r"^## 第 (\d+) 题", text, re.MULTILINE)
        points = [int(value) for value in re.findall(r"^## 第 \d+ 题.*（(\d+) 分）$", text, re.MULTILINE)]
        self.assertEqual(questions, [str(i) for i in range(1, 15)])
        self.assertEqual(sum(points), 100)
        self.assertEqual(text.count("<details><summary>参考答案与评分点</summary>"), 14)
        self.assertEqual(text.count("**考查点：**"), 14)
        self.assertNotIn("我的原回答", text)

    def test_design_declares_scope_and_completion_boundary(self):
        text = DESIGN.read_text(encoding="utf-8")
        self.assertIn("两个学习单元", text)
        self.assertIn("不新增依赖", text)
        self.assertIn("Pydantic `args_schema` 只用于展示", text)
        self.assertIn("可开始学习", text)
        self.assertIn("不创建未经要求的复习 PDF", text)

    def test_archive_preserves_scores_and_total(self):
        text = ARCHIVE.read_text(encoding="utf-8")
        questions = re.findall(r"^## 第 (\d+) 题", text, re.MULTILINE)
        scores = [
            (int(score), int(max_score))
            for score, max_score in re.findall(
                r"^\*\*(\d+)/(\d+)\*\*$", text, re.MULTILINE
            )
        ]

        self.assertEqual(questions, [str(i) for i in range(1, 15)])
        self.assertEqual(text.count("### 学习者原回答"), 14)
        self.assertEqual(len(scores), 14)
        self.assertEqual(sum(score for score, _ in scores), 74)
        self.assertEqual(sum(max_score for _, max_score in scores), 100)
        self.assertIn("首次作答总分：74/100", text)


if __name__ == "__main__":
    unittest.main()
