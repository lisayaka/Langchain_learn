import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "chapters/chapter-04/notes/第04章-消息与提示词模板-问答归档.md"
NOTEBOOK = ROOT / "chapters/chapter-04/04-message-prompt-guided-lab.ipynb"


class Chapter04LearningMaterialsTest(unittest.TestCase):
    def load_notebook(self):
        return json.loads(NOTEBOOK.read_text(encoding="utf-8"))

    def test_archive_contains_all_questions_and_scores(self):
        text = ARCHIVE.read_text(encoding="utf-8")
        questions = re.findall(r"^## 第 (\d+) 题", text, re.MULTILINE)
        scores = re.findall(r"^\*\*评分：\*\* ([0-9.]+)/10$", text, re.MULTILINE)

        self.assertEqual(questions, [str(i) for i in range(1, 16)])
        self.assertEqual(len(scores), 15)
        self.assertAlmostEqual(sum(map(float, scores)), 126.0)
        self.assertIn("**总评：84/100**", text)
        self.assertIn("AIMessage(response)", text)
        self.assertIn("tool_call_id", text)
        self.assertIn("## 薄弱点总结", text)
        self.assertIn("调用阶段辨析", text)

    def test_notebook_has_required_learning_sections(self):
        notebook = self.load_notebook()
        self.assertEqual(notebook["nbformat"], 4)
        self.assertEqual(notebook["nbformat_minor"], 5)

        source = "\n".join(
            "".join(cell.get("source", []))
            for cell in notebook["cells"]
        )
        required = [
            "# 第 04 章：消息与提示词模板",
            "## 1. 课前诊断",
            "## 2. 消息对象实验",
            "## 3. 提示词模板实验",
            "## 4. 多轮历史实验",
            "## 5. 错误诊所",
            "MessagesPlaceholder",
            "history.extend",
            "AIMessage(response)",
            "tool_call_id",
        ]
        for item in required:
            with self.subTest(item=item):
                self.assertIn(item, source)

    def test_notebook_cells_have_unique_ids(self):
        notebook = self.load_notebook()
        cell_ids = [cell.get("id") for cell in notebook["cells"]]

        self.assertTrue(all(cell_ids))
        self.assertEqual(len(cell_ids), len(set(cell_ids)))

    def test_notebook_has_mapping_exercise_cell(self):
        notebook = self.load_notebook()
        exercise_cells = [
            cell
            for cell in notebook["cells"]
            if cell.get("cell_type") == "code"
            and "exercise" in cell.get("metadata", {}).get("tags", [])
        ]

        self.assertTrue(any(
            all(item in "".join(cell["source"]) for item in (
                "partial()",
                "template.invoke()",
                "model.invoke()",
            ))
            for cell in exercise_cells
        ))

    def test_real_api_cells_are_isolated_and_skippable(self):
        notebook = self.load_notebook()
        api_cells = [
            cell for cell in notebook["cells"]
            if "requires-api" in cell.get("metadata", {}).get("tags", [])
        ]
        self.assertGreaterEqual(len(api_cells), 1)

        source = "\n".join("".join(cell["source"]) for cell in api_cells)
        self.assertIn("DASHSCOPE_API_KEY", source)
        self.assertIn("ChatTongyi", source)
        self.assertIn("跳过真实模型调用", source)
        self.assertIn("type(exc).__name__", source)
        self.assertIn("检查网络、API Key 和模型名称", source)
        self.assertNotIn("sk-", source)

    def test_error_clinic_saves_complete_turn_and_explains_tool_message(self):
        notebook = self.load_notebook()
        sources_by_id = {
            cell["id"]: "".join(cell.get("source", []))
            for cell in notebook["cells"]
        }

        self.assertIn(
            'history.extend([HumanMessage("新问题"), response])',
            sources_by_id["answer-history"],
        )
        self.assertIn("ToolMessage` 是独立消息", sources_by_id["answer-tool-call"])

    def test_all_no_api_code_cells_execute(self):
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


if __name__ == "__main__":
    unittest.main()
