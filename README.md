# LangChain 学习实验室

这是一个将 LangChain 原始课件整理为可独立学习材料的仓库。它不是课件摘要或 API 速查表，而是通过预测、实验、解释和纠错，训练学习者独立阅读、编写和调试 LangChain 代码。

材料主要面向熟悉 Java 和工程化实践、正在补充 Python 基础的开发者。Python 特性会在第一次出现时结合 Java 概念简要说明，但最终以 Python 和 LangChain 的真实运行行为为准。

## 学习方法

每个章节遵循同一个学习闭环：

```text
浏览课件，建立知识地图
→ 先预测代码结果
→ 运行代码
→ 观察对象、类型和状态变化
→ 用自己的话解释
→ 定位并修复错误
→ 独立完成综合挑战和练习题
```

建议把引导式 Notebook 作为主学习材料：

1. 用 10-15 分钟浏览对应课件，只看主题、流程和陌生术语。
2. 按顺序完成 Notebook，不要提前展开参考答案。
3. 每个代码单元先写预测，再运行并观察实际输出。
4. 完成错误诊所和综合挑战后，再做章节练习题。
5. 针对具体 API、版本差异或运行异常查阅官方文档，不需要预先通读官网。
6. 根据错题复盘，而不是重复阅读整章材料。

完整学习路线、章节依赖和材料状态以 [`docs/roadmap.md`](docs/roadmap.md) 为准。

## 快速开始

### 1. 准备环境

需要：

- Python 3.13 或更高版本；
- [`uv`](https://docs.astral.sh/uv/)；
- 支持 Jupyter Notebook 的 IDE 或客户端。

在仓库根目录安装项目依赖：

```bash
uv sync --dev
```

然后在 IDE 或 Notebook 客户端中选择项目的 Python 解释器作为 Kernel：

```text
.venv/bin/python
```

项目依赖以 `pyproject.toml` 和 `uv.lock` 为准。`courseware/requirements.txt` 是原课件附带的参考清单，不用于当前项目环境安装。

### 2. 选择章节

先阅读 [`docs/roadmap.md`](docs/roadmap.md)，确认章节的前置依赖和建议学习顺序，然后进入对应的 `chapters/chapter-XX/` 目录。

一个整理完整的章节通常包含：

```text
XX-<topic>-guided-lab.ipynb   引导式实验
第XX章-<主题>-练习题.md         独立练习与评分点
notes/                       真实问答与错题归档
review/                      可选复习材料
```

`notes/` 可能包含其他学习者的真实回答和批改结果，会泄露答案。首次学习时不要打开；已有 Notebook 中如果存在作答或批注，建议在个人分支中清空或复制后再开始自己的回答。

### 3. 完成一个学习单元

每个学习单元通常需要 45-60 分钟。学习时重点观察：

- 当前代码的输入和输出类型；
- LangChain 返回的实际对象及关键字段；
- 消息、状态或数据结构如何变化；
- 错误发生在哪个阶段；
- 能否脱离示例重新写出最小可运行代码。

不要把“代码运行过”当作“已经掌握”。完成综合挑战、练习和无 API 验证后，再根据路线图中的标准判断是否需要复盘。

## 目录结构

| 路径 | 用途 |
| --- | --- |
| `courseware/` | 原始 PDF 课件，只读使用，不在整理过程中覆盖 |
| `chapters/` | 引导式 Notebook、练习题、学习归档和复习材料 |
| `docs/roadmap.md` | 学习顺序、前置依赖、预计时长和真实进度 |
| `docs/python-concepts-covered.md` | 已接触和待强化的 Python 特性 |
| `docs/chapter-XX/` | 对应章节的材料设计与教学边界 |
| `tests/` | Notebook 结构、标签、归档和无 API 单元验证 |
| `AGENTS.md` | 生成或维护学习材料时必须遵循的项目规范 |

建议在个人分支中记录自己的预测、答案和纠错过程，避免覆盖 `courseware/` 或其他学习者的归档。

## 可选的真实模型调用

核心学习主线默认不依赖网络。需要访问真实模型的单元会带有 `requires-api` 标签，并集中放在主线之后；缺少 API Key 时应明确跳过，不影响无 API 实验。

运行真实模型单元前，在启动 Jupyter Kernel 的环境中设置：

```bash
export DASHSCOPE_API_KEY="your-api-key"
export DASHSCOPE_MODEL="qwen-plus"  # 可选
```

使用 IDE 时，也可以在对应的运行配置或 Kernel 环境中设置变量。不要把 API Key、Token 或 Cookie 写进 Notebook、日志、截图和提交记录。

## 验证学习材料

测试使用 Python 标准库 `unittest`，不会发起真实模型请求。

运行单章专项测试：

```bash
uv run python -m unittest tests.test_chapter05_learning_materials
```

运行全部章节测试：

```bash
uv run python -m unittest discover -s tests -p 'test_chapter*_learning_materials.py'
```

测试主要检查：

- Notebook 是合法的 Jupyter JSON v4；
- 单元 ID 和教学章节完整；
- `requires-api`、`exercise`、`expected-error` 标签正确；
- 所有无 API 代码单元能够按顺序执行；
- 练习题、评分和真实问答归档保持一致；
- 测试过程没有访问网络。

## 维护学习材料

新增或整理章节前，先阅读 [`AGENTS.md`](AGENTS.md)、[`docs/roadmap.md`](docs/roadmap.md) 和最近章节的问答归档。只复用教学结构和质量标准，不复制其他章节的具体题目或答案，也不要伪造学习者回答、评分、学习日期或模型运行结果。
