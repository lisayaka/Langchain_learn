import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "output/notes/第04章-消息与提示词模板-问答归档.md"
NOTEBOOK = ROOT / "chaper-04/04_message_prompt_guided_lab.ipynb"


class Chapter04LearningMaterialsTest(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
