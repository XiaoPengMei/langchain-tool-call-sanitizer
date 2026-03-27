# LangChain Tool Call Sanitizer

这是一个面向 Python/AI 工作流的小工具，用来修复一个很具体的问题：**当一批 streamed tool calls 里混进一个 malformed sibling 时，不能把整批 valid calls 一起丢掉**。

这个仓库提供两层能力：

- 一个 sanitizer core：把 fragmented tool-call chunks 先组装，再分类成 `valid`、`pending`、`invalid`
- 一个 CLI：回放 JSON / JSONL transcript fixture，并输出标准化 JSON 结果

## 面向谁

适合正在排查 LangChain / OpenAI tool-call 流式协议问题的开发者，尤其是那些已经遇到“一个坏 chunk 让整批工具调用都消失”这种 silent-data-loss 问题的人。

## 当前能力

- 保留 mixed batch 里的 valid sibling calls
- 在 finalize 前把不完整参数标成 `pending`
- 在 finalize 后把 malformed call 标成 `invalid`
- 支持从文件读取 JSON / JSONL transcript fixture
- 输出统一的 `calls[]` + `warnings[]` JSON 结果

## 本地运行

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest tests
python3 -m pip install -e .
toolcall-sanitize tests/fixtures/mixed_tool_calls.json
```

如果你只想快速试一遍，可以直接运行最后一条命令。当前 fixture 会返回一个 `valid` 调用和一个 `invalid` 调用，用来证明 malformed sibling 不会拖垮整批结果。

## Happy Path

运行：

```bash
toolcall-sanitize tests/fixtures/mixed_tool_calls.json
```

预期结果：

- `call-valid` 保留为 `valid`
- `call-bad` 被标成 `invalid`
- `warnings[]` 明确告诉你哪一个 call 出了什么问题

## 项目结构

- `src/langchain_tool_call_sanitizer/sanitizer.py`：组装与分类核心
- `src/langchain_tool_call_sanitizer/replay.py`：fixture / stdin 读取逻辑
- `src/langchain_tool_call_sanitizer/cli.py`：命令行入口
- `tests/fixtures/`：回放用 transcript 样例
- `tests/`：回归测试
- `scripts/run-guards.sh`：轻量 guard runner

## 当前限制

- 这是一个小而明确的 transcript sanitizer，不是完整的 LangChain integration package
- 还没有覆盖所有 provider 协议和所有 event shape
- 还没有做自动重试、工具执行或 agent orchestration
- 现在的重点是“保住 valid calls + 明确坏在哪里”，不是“自动修复所有异常流”

## 后续再做

- 增加 OpenAI Responses API 风格 fixture
- 增加更多 mixed stream / missing-id / missing-name 回归样例
- 把 CLI 输出格式补得更适合 CI 或 batch replay
