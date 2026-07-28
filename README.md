# LangChain 学习项目

这是一个以章节为单位整理 LangChain 学习材料的仓库。原始课件用于提供知识范围，Notebook 负责引导学习，练习与测试负责确认知识是否真正掌握。

从第 04 章开始，每章默认采用统一学习闭环：

```text
先预测 -> 运行代码 -> 观察对象 -> 用自己的话解释 -> 修复错误
```

## 当前内容

| 路径 | 内容 |
| --- | --- |
| `courseware/` | 原始 PDF 课件及参考依赖清单 |
| `chapters/chapter-02/` | 第 02 章已有 Notebook |
| `chapters/chapter-04/` | 第 04 章 Notebook、问答归档和复习资料 |
| `tests/` | 学习材料结构与无 API 单元执行测试 |
| `docs/chapter-04/` | 第 04 章设计说明和实施计划 |
| `docs/roadmap.md` | 真实课件规模、章节状态与学习计划 |
| `docs/python-concepts-covered.md` | 已接触和待强化的 Python 特性 |
| `AGENTS.md` | 后续章节的材料生成规范 |

第 04 章主要入口：

- `chapters/chapter-04/04-message-prompt-guided-lab.ipynb`
- `chapters/chapter-04/notes/第04章-消息与提示词模板-问答归档.md`
- `chapters/chapter-04/review/第04章-消息与提示词模板-A4复习.pdf`

## 环境准备

项目使用 Python 3.13 和 `uv` 管理依赖：

```bash
uv sync --dev
```

在 IDE 或 Notebook 客户端中选择项目生成的 `.venv/bin/python` 作为 Kernel。根目录 `pyproject.toml` 和 `uv.lock` 是当前项目的依赖来源；`courseware/requirements.txt` 仅作为原课件附带的参考清单。

## 使用 Notebook

建议按单元顺序学习，不要先展开答案：

1. 先写下预测。
2. 运行当前代码单元。
3. 检查实际对象、类型和消息顺序。
4. 用自己的话解释结果。
5. 完成错误诊所和脱离示例挑战。

第 04 章前半段不需要 API Key。真实模型调用集中在带 `requires-api` 标签的独立单元中，未配置 Key 时会明确跳过。

如需调用通义模型，可在本地 `.env` 中配置：

```dotenv
DASHSCOPE_API_KEY=your-api-key
```

`.env` 已被 Git 忽略。不要把 API Key 写入 Notebook、日志、测试、截图或提交记录。

## 验证

运行第四章专项测试：

```bash
uv run python -m unittest tests/test_chapter04_learning_materials.py -v
```

测试会检查问答归档、Notebook 结构、单元 ID、练习内容以及所有无 API 代码单元的顺序执行，不会发起真实模型请求。

## 后续章节

新增或整理章节前先阅读 `AGENTS.md` 和 `docs/roadmap.md`。后续模型应复用第 04 章的学习方式，根据 `docs/python-concepts-covered.md` 调整 Python 讲解，并从对应原始课件和学习者真实回答出发，不能复制第四章的具体题目、答案或业务内容。
