# 评测数据

公开仓库仅保留 [`folding_eval_smoke.jsonl`](folding_eval_smoke.jsonl)，用于验证三轮对话的折叠评测流程。运行项目、离线测试和最小评测不需要下载第三方数据集。

先在仓库根目录验证样例格式，不调用模型：

```bash
python -m agents.eval_folding --cases data/folding_eval_smoke.jsonl --output .bear/folding-eval/smoke-check --validate-only
```

实际模型评测会产生 API 费用，操作和工具能力限制见 [折叠评测说明](../wiki/折叠评测部分.md)。输出目录必须尚不存在；再次执行时更换目录名。

## 可选的本地数据

已有的第三方数据保留在本机，以下目录由 `.gitignore` 排除：

| 本地目录 | 用途或上游入口 |
| --- | --- |
| `GAIA/` | [GAIA 数据集](https://huggingface.co/datasets/gaia-benchmark/GAIA)；历史整理文件为 `GAIA/all.json` |
| `HLE/` | [Humanity's Last Exam 数据集](https://huggingface.co/datasets/cais/hle)；历史整理子集为 `HLE/all_500.json` |
| `ALFWorld/`、`API-Bank/`、`RestBench/`、`ToolBench/`、`ToolHop/`、`WebShop/` | 其他可选的本地研究数据，不是运行依赖 |

按需从上游获取数据，并按其说明使用。上游下载格式可能与本地历史整理文件不同，不能只通过改文件名来转换。克隆仓库不会获得这些数据、标准答案和附件。

## 自定义评测格式

`agents.eval_folding` 支持 JSON 数组或 JSONL。推荐显式记录所需工具，例如：

```json
{"id":"recall-demo","prompts":["记住代号 BLUE，只回复 ACK。","继续记住代号，只回复 ACK。","代号是什么？只输出代号。"],"answer":"BLUE","required_tools":[]}
```

`required_tools` 应根据逐题审核填写。当前可用工具为 `read_file`、`list_files`、`grep_search`、`compact_context`；图像题和非文本附件不受支持。只筛选文本题并不代表题目能在当前工具环境中完成。格式解析与能力检查以 [`load_cases()`](../agents/eval_folding.py) 为准。
