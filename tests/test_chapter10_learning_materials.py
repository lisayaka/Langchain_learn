import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "chapters/chapter-10/10-rag-guided-lab.ipynb"
EXERCISES = ROOT / "chapters/chapter-10/第10章-RAG-练习题.md"
DESIGN = ROOT / "docs/chapter-10/design.md"


class Chapter10LearningMaterialsTest(unittest.TestCase):
    def load_notebook(self):
        return json.loads(NOTEBOOK.read_text(encoding="utf-8"))

    def notebook_source(self):
        return "\n".join("".join(cell.get("source", [])) for cell in self.load_notebook()["cells"])

    def test_required_files_exist(self):
        self.assertTrue(NOTEBOOK.is_file())
        self.assertTrue(EXERCISES.is_file())
        self.assertTrue(DESIGN.is_file())

    def test_notebook_is_valid_v4_with_unique_ids(self):
        notebook = self.load_notebook()
        self.assertEqual(notebook["nbformat"], 4)
        self.assertEqual(notebook["nbformat_minor"], 5)
        ids = [cell.get("id") for cell in notebook["cells"]]
        self.assertTrue(all(ids))
        self.assertEqual(len(ids), len(set(ids)))

    def test_required_learning_sections_and_terms(self):
        source = self.notebook_source()
        required = ['Document', 'RecursiveCharacterTextSplitter', 'Embeddings', 'InMemoryVectorStore', 'Retriever', 'similarity', 'RAG', '学习单元3', '综合挑战', '最终自测清单']
        for item in required:
            with self.subTest(item=item):
                self.assertIn(item, source)
        self.assertGreaterEqual(source.count("错误诊所"), 3)

    def test_required_tags_are_present_and_scoped(self):
        notebook = self.load_notebook()
        tagged = {}
        for cell in notebook["cells"]:
            for tag in cell.get("metadata", {}).get("tags", []):
                tagged.setdefault(tag, []).append(cell)
        self.assertEqual(len(tagged.get("requires-api", [])), 1)
        self.assertEqual(len(tagged.get("exercise", [])), 1)
        self.assertEqual(len(tagged.get("expected-error", [])), 1)
        api_source = "".join(tagged["requires-api"][0]["source"])
        self.assertIn("DASHSCOPE_API_KEY", api_source)
        self.assertIn("跳过真实模型调用", api_source)
        self.assertIn("type(exc).__name__", api_source)
        self.assertNotIn("sk-", api_source)
        exercise_source = "".join(tagged["exercise"][0]["source"])
        self.assertIn("answer_with_sources", exercise_source)
        self.assertIn("NotImplementedError", exercise_source)

    def test_no_api_code_cells_execute_in_order(self):
        notebook = self.load_notebook()
        namespace = {"__name__": "__notebook_test__"}
        skipped = {"requires-api", "exercise", "expected-error"}
        for index, cell in enumerate(notebook["cells"]):
            if cell.get("cell_type") != "code":
                continue
            if set(cell.get("metadata", {}).get("tags", [])) & skipped:
                continue
            source = "".join(cell.get("source", []))
            try:
                exec(compile(source, f"notebook-cell-{index}", "exec"), namespace)
            except Exception as exc:
                self.fail(f"无 API 单元 {index} 执行失败：{exc!r}")

    def test_exercises_have_14_questions_and_100_points(self):
        text = EXERCISES.read_text(encoding="utf-8")
        questions = re.findall(r"^## 第 (\d+) 题", text, re.MULTILINE)
        points = [int(value) for value in re.findall(r"^## 第 \d+ 题.*（(\d+) 分）$", text, re.MULTILINE)]
        self.assertEqual(questions, [str(i) for i in range(1, 15)])
        self.assertEqual(sum(points), 100)
        self.assertEqual(text.count("<details><summary>参考答案与评分点</summary>"), 14)
        self.assertEqual(text.count("**考查点：**"), 14)
        self.assertNotIn("我的原回答", text)

    def test_design_preserves_generation_only_boundary(self):
        text = DESIGN.read_text(encoding="utf-8")
        self.assertIn("不新增依赖", text)
        self.assertIn("不更新路线图状态", text)
        self.assertIn("资料已生成、可开始学习", text)


if __name__ == "__main__":
    unittest.main()
