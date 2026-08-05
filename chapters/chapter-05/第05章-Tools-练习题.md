# 第 05 章 Tools 练习题

- 题数：14
- 总分：100 分
- 建议：先独立完成全部题目，再展开参考答案。
- 本文件不是问答归档；不会记录或推测学习者回答。

## 第 1 题：函数与 Tool（6 分）

**考查点：** Tool 的职责。

普通 Python 函数经过 `@tool` 装饰后增加了哪些能力？至少写出两项。

回答：普通 Python 函数经过 `@tool` 装饰后，会变成一个 Tool 对象，具有名称、描述和参数 Schema，并且保留可调用能力。

<details><summary>参考答案与评分点</summary>

参考答案：它被包装成带名称、描述和参数 Schema 的 Tool 对象，同时保留可调用能力，可供模型理解和应用执行。

评分点：可调用行为 2 分；名称/描述 2 分；参数 Schema 2 分。

</details>

## 第 2 题：调用阶段（6 分）

**考查点：** 区分调用请求与真实执行。

`response.tool_calls` 非空时，是否表示工具已经执行？应用接下来必须做什么？
回答：不代表已经执行，应用应该通过模型返回的tool call信息，找到对应的工具，并执行。

<details><summary>参考答案与评分点</summary>

没有执行。应用要按名称找到工具、用 `args` 执行、生成并追加带匹配 `tool_call_id` 的 `ToolMessage`，再调用模型生成最终回答。

评分点：否定“已经执行”2 分；执行工具 2 分；追加结果并再次调用模型 2 分。

</details>

## 第 3 题：Schema 来源（7 分）

**考查点：** Python 定义到 JSON Schema 的映射。

说明工具 Schema 的 `name`、`description`、参数类型、参数说明和 `required` 分别主要来自哪里。

回答：name可能来自于函数名，也有可能通过name_or_callable参数覆盖；description主要来自于docstring的首段，参数类型也是通过类型注解推断，参数说明来自于docstring中的Args部分，required来自于是否有默认值，若有默认值则不会在required中出现，在default中体现。

<details><summary>参考答案与评分点</summary>

函数名或装饰器参数形成 `name`；docstring 首段形成工具描述；类型注解形成参数类型；`Args:` 形成参数说明；没有默认值的参数通常进入 `required`。

评分点：五项各 1 分；能说明默认值与 `required` 的关系再得 2 分。

</details>

## 第 4 题：返回类型判断（6 分）

**考查点：** `.invoke()` 的不同输入。

判断以下两次调用的典型返回类型，并解释差别：

```python
lookup_stock.invoke({"product": "机械键盘"})
lookup_stock.invoke({
    "name": "lookup_stock",
    "args": {"product": "机械键盘"},
    "id": "call-1",
    "type": "tool_call",
})
```

回答：第一次调用返回的是函数结果 str，第二次返回是保留id的

<details><summary>参考答案与评分点</summary>

第一种传普通参数字典，返回函数结果（本例为 `str`）；第二种传完整工具调用字典，返回 `ToolMessage`，并保留 `id` 为 `tool_call_id`。

评分点：两个返回类型各 2 分；解释 ID 关联 2 分。

</details>

## 第 5 题：默认参数（6 分）

**考查点：** 必填参数与默认值。

```python
def search(query: str, limit: int = 10) -> str:
    ...
```

哪个参数应出现在 Schema 的 `required` 中？为什么？

回答：query必填，因为limit有默认值10

<details><summary>参考答案与评分点</summary>

只有 `query` 必填；`limit` 有默认值 10，可以省略，Schema 通常记录其 `default` 而不把它列入 `required`。

评分点：判断正确 3 分；说明默认值关系 3 分。

</details>

## 第 6 题：修复 docstring（7 分）

**考查点：** Google 风格 docstring 与签名一致性。

修复下面定义，使 `parse_docstring=True` 能正确解析：

```python
@tool(parse_docstring=True)
def get_weather(city: str) -> str:
    """查询天气。

    Args:
        location: 城市。
    """
    return f"{city}：晴"
```
回答：Args中的location要和函数签名保持一致，改为city

<details><summary>参考答案与评分点</summary>

把 `location` 改为 `city`，或者同步修改函数签名和函数体，保证名字完全一致。

评分点：定位不一致 3 分；给出一致修复 3 分；说明错误发生在 Schema 构造阶段 1 分。

</details>

## 第 7 题：装饰器解释（7 分）

**考查点：** Python 装饰器语义。

用普通函数调用形式近似改写：

```python
@tool
def ping(name: str) -> str:
    """返回问候。"""
    return f"你好，{name}"
```

为什么说它不只是 Java 风格的元数据注解？

回答：类似于convert_to_openai_tool(),ping指向包装后的 Tool 对象。python中的@tool不只是类似 Java 注解的元数据标记，会改变运行时的对象，比如之前是str类型，可能@tool修饰后就是Tool对象

<details><summary>参考答案与评分点</summary>

近似为 `ping = tool(ping)`。装饰器执行后，名称 `ping` 指向包装后的 Tool 对象，而不再只是原始函数，因此它会改变运行时对象和可用接口。

评分点：等价改写 3 分；对象被替换/包装 2 分；说明运行时行为 2 分。

</details>

## 第 8 题：排列消息顺序（7 分）

**考查点：** 完整工具消息协议。

将以下对象按正确顺序排列，并解释原因：最终 `AIMessage`、`HumanMessage`、`ToolMessage`、带 `tool_calls` 的 `AIMessage`。

回答：HumanMessage AIMessage(tool_calls) ToolMessage AIMessage
首先用户提出问题，绑定tool,模型返回调用请求，tool执行，模型整合结果

<details><summary>参考答案与评分点</summary>

`HumanMessage -> AIMessage(tool_calls) -> ToolMessage -> 最终 AIMessage`。用户先提问，模型提出调用，应用返回匹配工具结果，模型基于结果作答。

评分点：顺序 4 分；因果解释 3 分。

</details>

## 第 9 题：修复消息覆盖（7 分）

**考查点：** 状态追加。

```python
response = model_with_tools.invoke(messages)
messages = [response]
for call in response.tool_calls:
    messages.append(tools_by_name[call["name"]].invoke(call))
```

指出问题并给出最小修复。

回答：messages通过赋值的方式，会丢失历史消息，应该改为messages.append(response)
还有一个问题是，通过tools_by_name[call["name"]]的方式，不利于对none的处理

<details><summary>参考答案与评分点</summary>

重新赋值丢失了原有用户消息和历史。改为 `messages.append(response)`，然后继续追加每个工具结果。

评分点：定位覆盖问题 3 分；正确修改 2 分；说明必须保留发起请求的 AIMessage 2 分。

</details>

## 第 10 题：工具分发（7 分）

**考查点：** 字典映射和未知工具处理。

编写 4-8 行代码：从 `tools_by_name` 查找 `tool_call["name"]`，未知工具抛出包含工具名的 `ValueError`，否则执行并追加结果。

回答：
```
select_tool = tools_by_name.get(tool_call["name"])
   if select_tool is None:
        raise ValueError(f"未知工具：{tool_call["name"]}")
result = select_tool.invoke(tool_call)
message.append(result)
```

<details><summary>参考答案与评分点</summary>

```python
selected_tool = tools_by_name.get(tool_call["name"])
if selected_tool is None:
    raise ValueError(f"未知工具：{tool_call['name']}")
messages.append(selected_tool.invoke(tool_call))
```

评分点：安全查找 2 分；明确异常 2 分；执行完整调用字典 2 分；追加结果 1 分。

</details>

## 第 11 题：多工具边界（7 分）

**考查点：** 遍历全部调用并保持 ID 对应。

一次 `AIMessage` 包含两个 `tool_calls`。应用只执行第一个会有什么问题？正确处理应满足哪些条件？

回答：只执行第一个会丢失第二个tool请求，最终的AIMessage整合的结果可能不够全面。正确处理应该是遍历 tool_calls 来执行,并且保证id能够追踪

<details><summary>参考答案与评分点</summary>

第二个请求没有结果，消息协议不完整，模型可能报错或无法完成回答。应遍历全部调用，每个调用恰好产生一个使用相同 ID 的 `ToolMessage`，并把所有结果追加到同一历史中。

评分点：说明遗漏后果 2 分；遍历全部 2 分；ID 一一对应 2 分；不覆盖历史 1 分。

</details>

## 第 12 题：循环退出条件（7 分）

**考查点：** 工具调用循环。

为什么完整循环通常在 `not response.tool_calls` 时退出，而不是执行一次工具后立即退出？还应考虑什么安全边界？

回答：因为可能会有多个工具调用的请求,只有当前相应不再含调用请求，才得到最终回答。需要考虑的安全边界，例如，registry_tool通过name来获取时，需要判断是否能正常获取，get后是否非空

<details><summary>参考答案与评分点</summary>

模型可能在读到工具结果后继续请求其他工具；只有当前响应不再含调用请求，才得到最终回答。生产代码还应设置最大迭代次数，并处理未知工具、参数错误和工具异常。

评分点：说明可能继续调用 3 分；正确退出语义 2 分；最大次数或异常边界 2 分。

</details>

## 第 13 题：工具设计评审（7 分）

**考查点：** 单一职责和描述质量。

评审这个工具并给出更合理的拆分方案：

```python
@tool
def do_everything(action: str, data: str) -> str:
    """执行操作。"""
    ...
```

回答：1.没有Args的说明，建议使用docstring，并说明各个参数的含义 2.对于工具的描述太广泛了，并不知道具体能做什么 3.可以将工具拆成多个，解耦 各司其职

<details><summary>参考答案与评分点</summary>

名称、描述、参数语义模糊，且一个入口承担多个职责，模型难以可靠选择。应按业务能力拆为例如 `get_weather(city)`、`calculate_total(price, quantity)`、`search_products(query)`，各自提供明确 docstring 和类型。

评分点：识别描述问题 2 分；识别职责问题 2 分；合理拆分 2 分；补充清晰 Schema 1 分。

</details>

## 第 14 题：综合应用（13 分）

**考查点：** 完整数据流、代码实现与错误边界。

实现 `execute_tool_requests(messages, response, tool_registry)`：追加已有 `AIMessage`；执行全部调用；未知工具明确失败；追加匹配的 `ToolMessage`；返回原列表。然后用自己的话解释数据流。

回答：
def execute_tool_requests(messages, response, tool_registry):
    messages.append(response)
    for current_call in response.tool_calls:
       selected_tool = tool_registry.get(current_call["name"])
   if selected_tool is None:
       raise ValueError(f"Unknown tool: {current_call['name']}")

   result = selected_tool.invoke(current_call)
   messages.append(result)
return messages

追加已有AIMessage，通过name获取tool,tool调用并带着id作为ToolMessage的tool_id,追加匹配的 `ToolMessage`

<details><summary>参考答案与评分点</summary>

```python
def execute_tool_requests(messages, response, tool_registry):
    messages.append(response)
    for current_call in response.tool_calls:
        selected_tool = tool_registry.get(current_call["name"])
        if selected_tool is None:
            raise ValueError(f"未知工具：{current_call['name']}")
        messages.append(selected_tool.invoke(current_call))
    return messages
```

数据流：模型通过 `AIMessage.tool_calls` 提出结构化请求；应用用名称映射找到本地 Tool，以完整调用字典执行；Tool 产生带匹配 ID 的 `ToolMessage`；完整消息列表随后交还模型生成最终回答。

评分点：追加原 AIMessage 2 分；遍历全部调用 2 分；名称分发 2 分；未知工具处理 2 分；生成并追加 ToolMessage 2 分；返回原列表 1 分；数据流解释 2 分。

</details>

## 计分说明

总分为 100 分。首次作答达到 70 分、综合题核心数据流正确、错题纠正后能解释原因，并通过无 API 测试，才满足本章完成条件。
