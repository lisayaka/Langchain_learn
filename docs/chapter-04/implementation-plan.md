# 第 04 章引导式学习材料实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 生成一份 45～60 分钟的引导式 Jupyter Notebook 和完整问答归档，使学习者能独立编写、解释并修改 LangChain 消息与提示词模板代码。

**Architecture:** Notebook 按“预测 → 运行 → 观察 → 解释 → 纠错”组织，前半段完全使用本地消息对象，后半段才提供可跳过的 `ChatTongyi` 真实调用。一个标准库 `unittest` 文件同时验证归档题数、Notebook 结构和所有无 API 代码单元的可执行性。

**Tech Stack:** Python 3.13、Jupyter Notebook JSON v4、LangChain Community、DashScope、python-dotenv、Python 标准库 `json` / `re` / `unittest`

## Global Constraints

- 不新增项目依赖，不修改 `pyproject.toml` 或 `uv.lock`。
- 不修改 `courseware/` 下的原始课件。
- 不修改 `chapters/chapter-04/review/第04章-消息与提示词模板-A4复习.pdf`。
- 无 API 学习单元不得访问网络。
- 真实模型单元缺少 `DASHSCOPE_API_KEY` 时必须明确跳过，不得伪造结果。
- 不输出、记录或归档 API Key。
- Notebook 单段讲解控制在 5～8 行，单个代码单元只验证一个概念。
- 代码注释、文档和提交信息使用简体中文。

## 文件结构

- Create: `chapters/chapter-04/notes/第04章-消息与提示词模板-问答归档.md`
  - 只负责保存 15 道题的原问题、原回答、评分、纠正和总评。
- Create: `chapters/chapter-04/04-message-prompt-guided-lab.ipynb`
  - 只负责引导式学习、实验、纠错和最终挑战。
- Create: `tests/test_chapter04_learning_materials.py`
  - 验证两个交付物的结构、关键内容和无 API 单元可执行性。
- Reference: `docs/chapter-04/design.md`
  - 已确认的范围与验收标准。

---

### Task 1: 归档 15 道问答

**Files:**
- Create: `tests/test_chapter04_learning_materials.py`
- Create: `chapters/chapter-04/notes/第04章-消息与提示词模板-问答归档.md`

**Interfaces:**
- Consumes: 下方“问答源数据”中的 15 道题。
- Produces: 标题格式为 `## 第 N 题` 的 Markdown 归档；后续 Notebook 在“学习记录”区链接该文件。

- [ ] **Step 1: 编写归档结构测试**

在 `tests/test_chapter04_learning_materials.py` 写入：

```python
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "chapters/chapter-04/notes/第04章-消息与提示词模板-问答归档.md"
NOTEBOOK = ROOT / "chapters/chapter-04/04-message-prompt-guided-lab.ipynb"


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
```

- [ ] **Step 2: 运行测试并确认失败**

Run:

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

Expected: `ERROR`，提示归档文件不存在。

- [ ] **Step 3: 创建问答归档**

归档开头固定写入：

```markdown
# 第 04 章：消息与提示词模板｜问答归档

- 日期：2026-07-24 至 2026-07-25
- 题数：15
- 单题满分：10
- **总评：84/100**

> 本文保留学习者原回答，并在每题后记录评分、纠正和应掌握的标准答案。
```

每题统一使用：

```markdown
## 第 N 题

### 问题

...

### 我的原回答

> ...

**评分：** X/10

### 纠正与补充

...
```

归档内容严格依据“问答源数据”，不得润色或改写“我的原回答”。代码回答使用代码块原样保存。

- [ ] **Step 4: 运行归档测试**

Run:

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

Expected: 归档测试 `PASS`。

- [ ] **Step 5: 提交问答归档**

```bash
rtk git add chapters/chapter-04/notes/第04章-消息与提示词模板-问答归档.md tests/test_chapter04_learning_materials.py
rtk git commit -m "文档：归档第04章问答记录"
```

---

### Task 2: 创建无 API 的引导式 Notebook 主线

**Files:**
- Create: `chapters/chapter-04/04-message-prompt-guided-lab.ipynb`
- Modify: `tests/test_chapter04_learning_materials.py`

**Interfaces:**
- Consumes: `langchain_core.messages` 和 `langchain_core.prompts`。
- Produces: `show_messages(messages) -> None` 辅助函数，以及可顺序执行的消息、模板、历史和纠错实验。

- [ ] **Step 1: 扩展 Notebook 结构测试**

向测试类添加：

```python
    def load_notebook(self):
        return json.loads(NOTEBOOK.read_text(encoding="utf-8"))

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
```

- [ ] **Step 2: 添加无 API 单元执行测试**

向测试类添加：

```python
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
```

- [ ] **Step 3: 运行测试并确认 Notebook 缺失**

Run:

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

Expected: 归档测试通过，两个 Notebook 测试因文件不存在而 `ERROR`。

- [ ] **Step 4: 创建 Notebook 基础结构**

使用合法的 Notebook JSON v4，元数据固定为：

```json
{
  "kernelspec": {
    "display_name": "Python 3",
    "language": "python",
    "name": "python3"
  },
  "language_info": {
    "name": "python",
    "version": "3.13"
  }
}
```

Notebook 开头包含：

```markdown
# 第 04 章：消息与提示词模板

目标不是背 API，而是看清一条数据如何从模板进入模型，再作为 AIMessage 回到历史。

学习循环：**先预测 → 运行 → 观察 → 解释 → 纠错**
```

再链接归档：

```markdown
完整答题记录：[第04章问答归档](notes/第04章-消息与提示词模板-问答归档.md)
```

- [ ] **Step 5: 添加课前诊断与折叠答案**

诊断区只使用 Markdown，不需要执行：

```markdown
## 1. 课前诊断

1. `model.invoke()` 返回的对象已经是什么消息类型？
2. 如果下一轮重新写 `history = [...]`，旧历史会发生什么？
3. `ToolMessage` 是不是封装在 `AIMessage` 里面？

<details>
<summary>完成后展开答案</summary>

1. 返回 `AIMessage`。
2. 旧历史被覆盖。
3. 不是；它是独立消息，通过 `tool_call_id` 关联工具调用。
</details>
```

- [ ] **Step 6: 添加消息对象实验**

导入单元：

```python
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
```

观察辅助函数：

```python
def show_messages(messages):
    for index, message in enumerate(messages, 1):
        content = message.content
        print(f"{index}. {message.type:<6} | {content}")
        if getattr(message, "tool_calls", None):
            print(f"   tool_calls={message.tool_calls}")
        if isinstance(message, ToolMessage):
            print(f"   tool_call_id={message.tool_call_id}")
```

对象实验：

```python
messages = [
    SystemMessage("你是 Python 导师"),
    HumanMessage("列表可以修改吗？"),
    AIMessage("可以，列表是可变对象"),
]
show_messages(messages)
```

紧随其后的 Markdown 要求学习者回答：“角色信息保存在哪里？如果把三条内容拼成一个字符串，会丢失什么？”

- [ ] **Step 7: 添加提示词模板实验**

模板创建与 `invoke()`：

```python
template = ChatPromptTemplate.from_messages([
    ("system", "你是 {role}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])
python_template = template.partial(role="Python 导师")

prompt_value = python_template.invoke({
    "history": messages[1:],
    "question": "那么元组呢？",
})
show_messages(prompt_value.messages)
```

分别用两个短单元观察：

```python
formatted_messages = python_template.format_messages(
    history=messages[1:],
    question="那么元组呢？",
)
print(type(formatted_messages))
```

```python
formatted_text = python_template.format(
    history=messages[1:],
    question="那么元组呢？",
)
print(type(formatted_text))
print(formatted_text)
```

Markdown 明确总结：

```text
partial()：生成预填变量的新模板
模板 invoke()：变量 → ChatPromptValue
format_messages()：变量 → 消息列表
format()：变量 → 字符串，角色结构被压平
```

- [ ] **Step 8: 添加多轮历史对照实验**

正确追加：

```python
history = [
    HumanMessage("列表可以修改吗？"),
    AIMessage("可以，列表是可变对象"),
]
question = "元组可以修改吗？"
fake_response = AIMessage("不可以，元组是不可变对象")

history.extend([HumanMessage(question), fake_response])
show_messages(history)
```

覆盖历史的反例放在 `expected-error` 标签单元中，但代码本身不抛异常：

```python
wrong_history = history.copy()
wrong_history = [
    HumanMessage("字典可以修改吗？"),
    AIMessage("可以"),
]
show_messages(wrong_history)
```

下一段 Markdown 要求学习者比较两组输出，写出“记忆消失”的直接原因。

- [ ] **Step 9: 添加错误诊所**

四个练习均先给错误代码，代码单元标记 `exercise`，下方使用 `<details>` 展示修正。

练习 1：

```python
# 错误：response 已经是 AIMessage
response = AIMessage("模型回复")
history.append(AIMessage(response))
```

答案：

```python
history.append(response)
```

练习 2：

```python
# 错误：覆盖旧历史
history = [HumanMessage("新问题")]
```

答案：

```python
history.append(HumanMessage("新问题"))
```

练习 3：

```python
ai_message = AIMessage(
    content="",
    tool_calls=[{
        "name": "get_weather",
        "args": {"city": "北京"},
        "id": "call_123",
        "type": "tool_call",
    }],
)
tool_message = ToolMessage(
    content="北京今天晴天",
    tool_call_id="call_999",
)
```

答案要求将 `call_999` 改为 `call_123`，并写出顺序：

```text
HumanMessage → AIMessage(tool_calls) → ToolMessage → AIMessage(最终回答)
```

练习 4 要求把下列三个动作连线：

```text
partial()          固定模板变量
template.invoke()  生成 ChatPromptValue
model.invoke()     返回 AIMessage
```

- [ ] **Step 10: 运行无 API Notebook 测试**

Run:

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

Expected: 3 个测试全部 `PASS`。

- [ ] **Step 11: 提交无 API 学习主线**

```bash
rtk git add chapters/chapter-04/04-message-prompt-guided-lab.ipynb tests/test_chapter04_learning_materials.py
rtk git commit -m "学习：新增消息与模板无API实验"
```

---

### Task 3: 添加真实模型、最终挑战与扩展内容

**Files:**
- Modify: `chapters/chapter-04/04-message-prompt-guided-lab.ipynb`
- Modify: `tests/test_chapter04_learning_materials.py`

**Interfaces:**
- Consumes: Notebook 前文的 `python_template`、`history` 和 `show_messages()`。
- Produces: 可跳过的真实 `ChatTongyi` 调用、空白综合练习、扩展知识和最终自测。

- [ ] **Step 1: 添加真实 API 单元标记测试**

向测试类添加：

```python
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
        self.assertNotIn("sk-", source)
```

- [ ] **Step 2: 运行测试并确认失败**

Run:

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

Expected: 新增测试失败，因为还没有 `requires-api` 单元。

- [ ] **Step 3: 添加真实模型调用**

Markdown 先说明该节可跳过，然后添加带 `requires-api` 标签的代码单元：

```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("DASHSCOPE_API_KEY")

if not api_key:
    print("未找到 DASHSCOPE_API_KEY，跳过真实模型调用；前面的学习结果不受影响。")
else:
    from langchain_community.chat_models.tongyi import ChatTongyi

    model = ChatTongyi(model="qwen-plus")
    real_history = []
    question = "请用一句话解释 Python 列表"
    prompt = python_template.invoke({
        "history": real_history,
        "question": question,
    })
    response = model.invoke(prompt)
    real_history.extend([HumanMessage(question), response])
    show_messages(real_history)
```

下一段 Markdown 明确指出：真实程序与前面模拟程序的唯一区别，是 `fake_response` 被 `model.invoke(prompt)` 替代。

- [ ] **Step 4: 添加脱离示例挑战**

添加标题 `## 7. 脱离示例挑战`，随后给一个带 `exercise` 标签的空白代码单元，单元中只保留四行中文提示：

```python
# 1. 创建包含 system、history 占位符和当前问题的模板
# 2. 用 history 和 question 生成 prompt
# 3. 调用 model 得到 response
# 4. 把当前 HumanMessage 和 response 保存进 history
```

下方折叠答案必须包含：

```python
template = ChatPromptTemplate.from_messages([
    ("system", "你是 Python 导师"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

prompt = template.invoke({
    "history": history,
    "question": question,
})
response = model.invoke(prompt)
history.extend([HumanMessage(question), response])
```

- [ ] **Step 5: 添加扩展内容**

添加 `## 8. 学完主线后再看：扩展内容`，只保留以下四块：

1. `content` 与 `content_blocks`
   - 普通文本使用 `content` 最简单；
   - 跨供应商多模态、推理或引用优先检查标准化的 `content_blocks`。
2. `usage_metadata` 与 `response_metadata`
   - token 统计优先看标准化的 `usage_metadata`；
   - 供应商底层信息看 `response_metadata`。
3. 最近 N 轮
   - 普通对话通常保留 `SystemMessage + 最近 N 组 Human/AI`；
   - 删除早期历史会丢失事实。
4. 工具链裁剪
   - 不能拆开 `AIMessage(tool_calls)` 与匹配的 `ToolMessage`。

- [ ] **Step 6: 添加最终自测**

Notebook 最后使用 Markdown：

```markdown
## 最终自测

- [ ] 我能说出 `model.invoke()` 返回什么。
- [ ] 我能解释为什么不能执行 `AIMessage(response)`。
- [ ] 我能解释为什么 `history = [...]` 会让模型“失忆”。
- [ ] 我能区分模板 `invoke()` 和模型 `invoke()`。
- [ ] 我能写出工具消息的正确顺序。
- [ ] 我能从空白单元写出最小多轮聊天代码。

全部勾选后，再把 A4 PDF 当作速查表使用。
```

- [ ] **Step 7: 运行完整验证**

Run:

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

Expected: 4 个测试全部 `PASS`，且不会发起网络请求。

Run:

```bash
uv run python -c "import json; from pathlib import Path; p=Path('chapters/chapter-04/04-message-prompt-guided-lab.ipynb'); n=json.loads(p.read_text()); print('cells', len(n['cells']), 'nbformat', n['nbformat'])"
```

Expected: 输出单元数量和 `nbformat 4`。

Run:

```bash
rtk git diff --check
```

Expected: 无输出，退出码为 0。

- [ ] **Step 8: 提交最终学习材料**

```bash
rtk git add chapters/chapter-04/04-message-prompt-guided-lab.ipynb tests/test_chapter04_learning_materials.py
rtk git commit -m "学习：完善真实模型与综合练习"
```

---

## 问答源数据

实施 Task 1 时必须使用以下内容，不得凭记忆补写。

### 第 1 题

- 问题：第一轮用户说“我叫张三”，第二轮只发送“我叫什么名字”，模型能否准确回答？为什么？如何让它记住？
- 原回答：`不能，因为api是无状态的，如果希望它记住，则需要将回答拼接给下次请求`
- 评分：8
- 纠正：应传递结构化的必要完整历史，不是只拼接 AI 回答。

### 第 2 题

- 问题：`SystemMessage`、`HumanMessage`、`AIMessage` 分别有什么作用？为什么区分角色？
- 原回答：`SystemMessage是对应role:system 系统提示词,HumanMessage是对应role:user ,用户自定义提示词 ，AIMessage是AI返回的消息。区分角色是方便系统管理，将所有内容拼接成一个普通字符串，会很容易拼接错误，缺失或者重复拼接`
- 评分：8.5
- 纠正：`HumanMessage` 更准确地说是用户输入；角色还承载模型原生的语义和边界。

### 第 3 题

- 问题：用三种消息对象表示给定 system、user、assistant 内容。
- 原回答：

```python
message=[SystemMessage("你是一名 Python 老师"),HumanMessage("什么是列表？"),AIMessage("列表是一种有序集合")]
```

- 评分：10
- 纠正：答案正确；变量名使用复数 `messages` 更清晰。

### 第 4 题

- 问题：第一次模型调用后缺少哪一行，导致第二轮历史不完整？
- 原回答：`messages.append(AIMessage(response1)) 缺少了AIMessage，不能拆散AIMessage，会导致会话列表不完整`
- 评分：7
- 纠正：`response1` 已经是 `AIMessage`，应直接执行 `messages.append(response1)`。

### 第 5 题

- 问题：完整历史不断增长有什么问题？最近 3 轮应保留什么？删除早期历史有什么副作用？
- 原回答：`5.1总是保留 system 消息 5.2 SystemMessage和AIMessage 5.3 可能会缺少部分重要上下文`
- 评分：6
- 纠正：还会增加 token、费用和延迟；一轮通常是 `HumanMessage + AIMessage`。

### 第 6 题

- 问题：比较 `PromptTemplate` 和 `ChatPromptTemplate`。
- 原回答：`PromptTemplate和ChatPromptTemplate，两者格式化后的主要输出分别为一个完整的字符串和一个消息列表。ChatPromptTemplate可以明确区分roles,现代聊天应用更推荐ChatPromptTemplate，因为在多轮对话时，PromptTemplate需要手动拼接并且伪造角色`
- 评分：9.5
- 纠正：核心理解正确；具体返回类型还取决于调用方法。

### 第 7 题

- 问题：说明 `invoke()`、`format()`、`format_messages()` 的返回类型。
- 原回答：`7.1 ChatPromptTemplate.invoke()返回ChatPromptValue 内部包含消息列表 7.2 ChatPromptTemplate.format() →格式化后的字符串 7.3ChatPromptTemplate.format_messages() ->list[BaseMessage] 想要保留角色，优先使用invoke 和 format_messages`
- 评分：10
- 纠正：答案正确。

### 第 8 题

- 问题：使用 `from_messages()` 创建带变量的 system 和 user 模板并调用。
- 原回答：

```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一名{language}老师"),
    ("user", "请用 {level} 难度解释 {topic}")
])

result = prompt.invoke({
    "language": "Python",
    "level": "初学者",
    "topic": "列表"
})
```

`最终生成的两条消息为SystemMessage和HumanMessage`

- 评分：10
- 纠正：答案正确。

### 第 9 题

- 问题：`partial()` 的作用、剩余变量和适用场景是什么？
- 原回答：`it_template.invoke() 时还需要传入task，partial的作用是预填充某些固定不变的变量，适用于某些变量在所有调用中都相同或者需要为不同用户/场景创建定制模板`
- 评分：10
- 纠正：答案正确。

### 第 10 题

- 问题：`MessagesPlaceholder("history")` 插入历史后有几条消息？为什么不能压成普通字符串？
- 原回答：`result中有4条消息，分别为SystemMessage，HumanMessage，AIMessage,HumanMessage。historyMessagesPlaceholder("history")是使用消息占位符，history中的内容会被填充。当作普通字符串填进一条 HumanMessage会丢失AIMessage，导致元信息以及toolMessage丢失`
- 评分：9.5
- 纠正：历史不会物理消失，但会被压平为一条用户消息，角色和边界丢失。

### 第 11 题

- 问题：工具消息示例中 ID 有什么错误？`tool_call_id` 有何作用？为什么不能省略中间 AI 消息？
- 原回答：`1.tool_call_id应该和AIMessage中tool_calls里的id保持一致 2.工具调用唯一id 3.ToolMessage是封装在AIMessage里的`
- 评分：6.5
- 纠正：`ToolMessage` 是独立消息；ID 用于把工具结果关联到具体调用。

### 第 12 题

- 问题：说明 `AIMessage` 的 `content`、`tool_calls`、`usage_metadata`、`response_metadata`。
- 原回答：`content ：模型输出的原始内容  tool_calls ：AIMessage特有属性，表示工具调用信息 usage_metadata ：用量信息 response_metadata：调用模型的底层信息，如token用量，模型来源，请求id等`
- 评分：9
- 纠正：标准化 token 统计优先读取 `usage_metadata`；供应商底层信息读取 `response_metadata`。

### 第 13 题

- 问题：比较 `content` 和 `content_blocks`。
- 原回答：`1.content主要用于文本，若输入为图片，视频，音频是，则需要字典列表形式， content_blocks支持多模态，且在跨模型的场景兼容。 2.只有普通文本使用content 3.content_blocks 4.适配多模态的发展，在模型输入不统一的情况下，减少了开发人员的封装工作`
- 评分：9.5
- 纠正：`content` 也能承载供应商自定义多模态列表；`content_blocks` 是标准化跨供应商表示。

### 第 14 题

- 问题：填写 `MessagesPlaceholder`、`partial()`、模板 `invoke()`、模型入参和历史返回值。
- 原回答：`1.MessagesPlaceholder 2.invoke 3.invoke 4.template+prompt_value 5.AIMessage 这段代码通过占位符对history的消息列表组装，实现多轮对话`
- 评分：4.5
- 纠正：五个空依次为 `MessagesPlaceholder`、`partial`、`invoke`、`prompt_value`、`response`。

### 第 15 题

- 问题：找出最终综合代码中的 4 个问题并修正。
- 原回答：

```python
template = ChatPromptTemplate.from_messages([
    ("system", "你是 Python 导师"),
    ("placeholder", "{history}"),
    ("human", "{question}"),
])

history = [
    HumanMessage("列表可以修改吗？"),
    AIMessage("可以"),
]

prompt = template.format_messages(
    history=history,
    question="元组可以修改吗？",
)

response = model.invoke(prompt)

history = [HumanMessage("元组可以修改吗？")]
history.append(response)
```

- 评分：8
- 纠正：前三项已修正；仍不应重新赋值覆盖 `history`，应使用 `history.extend([HumanMessage(question), response])`。

## 总评数据

- 分数序列：`[8, 8.5, 10, 7, 6, 9.5, 10, 10, 10, 9.5, 6.5, 9, 9.5, 4.5, 8]`
- 合计：`126/150`
- 百分制：`84/100`
- 优势：消息角色、模板类型、模板调用方法、`partial()`、`MessagesPlaceholder`、`content_blocks`
- 薄弱点：重复包装 `AIMessage`、覆盖历史、误解 `ToolMessage`、混淆模板阶段与模型阶段
