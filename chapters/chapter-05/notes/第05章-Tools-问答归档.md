# 第 05 章：Tools｜问答归档

- 完成日期：2026-08-05
- 题目数量：14
- 首次作答总分：74/100
- 章节状态：已完成待复盘
- 实际学习时长：未提供

说明：本归档保留学习者首次提交的原回答，不润色、不改写。后续在对话中完成的综合挑战纠正单独记录，不覆盖首次回答。

## 第 1 题：函数与 Tool（6 分）

### 原问题

普通 Python 函数经过 `@tool` 装饰后增加了哪些能力？至少写出两项。

### 学习者原回答

> 普通 Python 函数经过 `@tool` 装饰后，会变成一个 Tool 对象，具有名称、描述和参数 Schema，并且保留可调用能力。

### 单题评分

**6/6**

### 纠正与补充

回答完整覆盖可调用行为、名称与描述、参数 Schema。

## 第 2 题：调用阶段（6 分）

### 原问题

`response.tool_calls` 非空时，是否表示工具已经执行？应用接下来必须做什么？

### 学习者原回答

> 不代表已经执行，应用应该通过模型返回的tool call信息，找到对应的工具，并执行。

### 单题评分

**4/6**

### 纠正与补充

还需要追加带匹配 `tool_call_id` 的 `ToolMessage`，再调用模型生成最终回答。

## 第 3 题：Schema 来源（7 分）

### 原问题

说明工具 Schema 的 `name`、`description`、参数类型、参数说明和 `required` 分别主要来自哪里。

### 学习者原回答

> name可能来自于函数名，也有可能通过name_or_callable参数覆盖；description主要来自于docstring的首段，参数类型也是通过类型注解推断，参数说明来自于docstring中的Args部分，required来自于是否有默认值，若有默认值则不会在required中出现，在default中体现。

### 单题评分

**7/7**

### 纠正与补充

回答完整，能够说明默认值与 `required` 的关系。

## 第 4 题：返回类型判断（6 分）

### 原问题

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

### 学习者原回答

> 第一次调用返回的是函数结果 str，第二次返回是保留id的

### 单题评分

**4/6**

### 纠正与补充

第二次的典型返回类型是 `ToolMessage`，完整调用中的 `id` 会成为它的 `tool_call_id`。

## 第 5 题：默认参数（6 分）

### 原问题

```python
def search(query: str, limit: int = 10) -> str:
    ...
```

哪个参数应出现在 Schema 的 `required` 中？为什么？

### 学习者原回答

> query必填，因为limit有默认值10

### 单题评分

**6/6**

### 纠正与补充

判断及原因均正确。

## 第 6 题：修复 docstring（7 分）

### 原问题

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

### 学习者原回答

> Args中的location要和函数签名保持一致，改为city

### 单题评分

**6/7**

### 纠正与补充

定位和修改正确；还应说明异常发生在 Tool Schema 构造阶段，而不是函数体执行阶段。

## 第 7 题：装饰器解释（7 分）

### 原问题

用普通函数调用形式近似改写：

```python
@tool
def ping(name: str) -> str:
    """返回问候。"""
    return f"你好，{name}"
```

为什么说它不只是 Java 风格的元数据注解？

### 学习者原回答

> 不明白在问什么

### 单题评分

**0/7**

### 纠正与补充

近似改写为 `ping = tool(ping)`。装饰后变量 `ping` 指向包装后的 Tool 对象，不再只是原始函数，因此运行时对象和可用接口都会变化。

## 第 8 题：排列消息顺序（7 分）

### 原问题

将以下对象按正确顺序排列，并解释原因：最终 `AIMessage`、`HumanMessage`、`ToolMessage`、带 `tool_calls` 的 `AIMessage`。

### 学习者原回答

> HumanMessage AIMessage(tool_calls) ToolMessage AIMessage
> 首先用户提出问题，绑定tool,模型返回调用请求，tool执行，模型整合结果

### 单题评分

**7/7**

### 纠正与补充

顺序和主要因果关系正确。

## 第 9 题：修复消息覆盖（7 分）

### 原问题

```python
response = model_with_tools.invoke(messages)
messages = [response]
for call in response.tool_calls:
    messages.append(tools_by_name[call["name"]].invoke(call))
```

指出问题并给出最小修复。

### 学习者原回答

> messages通过赋值的方式，会丢失历史消息，应该改为messages.append(response)
> 还有一个问题是，通过tools_by_name[call["name"]]的方式，不利于对none的处理

### 单题评分

**7/7**

### 纠正与补充

能够定位历史覆盖并给出最小修复；额外识别了未知工具处理边界。

## 第 10 题：工具分发（7 分）

### 原问题

编写 4-8 行代码：从 `tools_by_name` 查找 `tool_call["name"]`，未知工具抛出包含工具名的 `ValueError`，否则执行并追加结果。

### 学习者原回答

```python
select_tool = tools_by_name(get(tool_call["name"]))
   if select_tool is None:
        raise ValueError(f"未知工具：{tool_call["name"]}")
result = select_tool.invoke(tool_call)
message.append(result)
```

### 单题评分

**4/7**

### 纠正与补充

正确意图是使用 `tools_by_name.get(tool_call["name"])`，但原回答存在字典调用、缩进、嵌套引号和 `message/messages` 变量名问题。完整 ToolCall 的执行方式正确。

## 第 11 题：多工具边界（7 分）

### 原问题

一次 `AIMessage` 包含两个 `tool_calls`。应用只执行第一个会有什么问题？正确处理应满足哪些条件？

### 学习者原回答

> 只执行第一个会丢失第二个tool请求，最终的AIMessage整合的结果可能不够全面。正确处理应该是遍历 tool_calls 来执行,并且保证id能够追踪

### 单题评分

**6/7**

### 纠正与补充

还应明确每个调用恰好生成一个 ID 匹配的 `ToolMessage`，并把全部结果追加到同一消息历史，不能覆盖历史。

## 第 12 题：循环退出条件（7 分）

### 原问题

为什么完整循环通常在 `not response.tool_calls` 时退出，而不是执行一次工具后立即退出？还应考虑什么安全边界？

### 学习者原回答

> 因为可能会有多个工具调用的请求。需要考虑的安全边界，例如，registry_tool通过name来获取时，需要判断是否能正常获取，get后是否非空

### 单题评分

**3/7**

### 纠正与补充

同一响应中的多个调用由内层遍历处理；外层循环继续的原因是模型读到工具结果后可能发起新一轮调用。只有响应不再包含 `tool_calls` 才获得最终回答。生产代码还应设置最大迭代次数，并处理参数错误和工具异常。

## 第 13 题：工具设计评审（7 分）

### 原问题

评审这个工具并给出更合理的拆分方案：

```python
@tool
def do_everything(action: str, data: str) -> str:
    """执行操作。"""
    ...
```

### 学习者原回答

> 1.没有Args的说明，建议使用docstring，并说明各个参数的含义 2.对于工具的描述太广泛了，并不知道具体能做什么

### 单题评分

**4/7**

### 纠正与补充

除改进名称、描述和参数说明外，还应按独立业务能力拆分，例如 `search_products(query)` 与 `calculate_total(price, quantity)`，避免用 `action` 分支承载多个职责。

## 第 14 题：综合应用（13 分）

### 原问题

实现 `execute_tool_requests(messages, response, tool_registry)`：追加已有 `AIMessage`；执行全部调用；未知工具明确失败；追加匹配的 `ToolMessage`；返回原列表。然后用自己的话解释数据流。

### 学习者原回答

```python
def execute_tool_requests(messages, response, tool_registry):
    messages.append(response)
    for current_call in response.tool_calls:
       selected_tool = tool_registry.get(current_call["name"])
   if selected_tool is None:
       raise ValueError(f"Unknown tool: {current_call['name']}")

   result = selected_tool.invoke(current_call)
   messages.append(result)
return messages
```

> 追加已有AIMessage，通过name获取tool,tool调用并带着id作为ToolMessage的tool_id,追加匹配的 `ToolMessage`

### 单题评分

**10/13**

### 纠正与补充

首次回答覆盖了核心步骤，但缩进导致代码不可运行，且数据流说明未提到将完整历史交还模型。学习者后续独立纠正为：

```python
def execute_tool_requests(messages, response, tool_registry):
    messages.append(response)
    for current_call in response.tool_calls:
        selected_tool = tool_registry.get(current_call["name"])

        if selected_tool is None:
            raise ValueError(f"Unknown tool: {current_call['name']}")

        result = selected_tool.invoke(current_call)
        messages.append(result)
    return messages
```

纠正后的实现能够追加原始 `AIMessage`、遍历全部调用、处理未知工具、传入完整 ToolCall、追加匹配的 `ToolMessage` 并返回原列表。

## 总评

- 首次作答：74/100，达到 70 分线。
- 综合挑战：首次回答核心数据流基本正确，后续已写出可运行结构。
- 已掌握：Tool Schema 主要来源、默认参数与 `required`、工具请求与执行的区别、完整消息顺序、消息追加、多工具遍历与 ID 关联。
- 待复盘：`@tool` 的运行时装饰器语义、工具分发代码的 Python 语法、单轮多调用与多轮工具循环的区别、按单一职责拆分 Tool。
- 章节建议：标记为“已完成待复盘”，后续章节通过短回顾继续巩固，不要求继续修改本次答案。
