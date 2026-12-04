# Workflow: 观察流程运行

## 健康总览

```bash
jnbox flow stats <flowId> --since-hours 24 --format json
jnbox flow runs <flowId> --since-hours 24 --limit 20 --format json
jnbox flow runs <flowId> --status failed --since-hours 24 --format json
```

## 单次运行

```bash
jnbox flow logs <runId> --format json
jnbox flow logs <runId> --node <nodeId> --format json
jnbox flow diagnose <runId> --format json
```

`flow logs` 可以自动反查 flowId；明确知道 flowId 时传 `--flow <flowId>` 可减少一次查询。

## 调试与正式运行

`flow debug` 和 `flow run` 都是 `risk=runtime-execute`，可能调用外部系统。只观察现有运行时不执行下列命令；只有用户要求调试/触发，且输入和外部影响都在作用域内时执行。

```bash
# 调试执行，受 debug 次数保护
jnbox flow debug <flowId> --input '{"foo":"bar"}' --format json

# 正式手动运行，会消耗正式运行额度/FlowPoint
jnbox flow run <flowId> --input '{"foo":"bar"}' --format json
```

`flow run` 不轮询状态：`SYNC_FLOW` 等待并返回最终结果，其他 Flow admission 成功后立即返回 `accepted + runId`。Agent 来源运行包含 `agentCallable=false` Action 的 Flow 时会被拒绝，不创建运行记录，也不能通过确认参数绕过。异步结果直接使用 admission 返回的 runId 查询 flow logs，不重新 run，也不默认调用隐藏的 execution 命令。

新增或变更节点时，可在获得执行授权后用 `flow test-node` 和代表性输入验证。`flow preflight` 默认静态检查，加 `--execute` 会执行调试和节点测试，可能产生外部读写。运行未验收时记录缺少的授权或测试条件。

## 主动查询

异步 Flow 需要结果时，使用 admission 返回的 `runId` 主动查询：

```bash
jnbox flow logs <runId> --format json
```

如果失败数大于 0，进入 [diagnose-and-fix-failure.md](diagnose-and-fix-failure.md)。

查询到 accepted/running/pause 等非终态时，不报告成功。需要等待最终结果时设置任务级等待上限、间隔查询原 runId；超时保留 runId 和最后状态，不自动重跑。debug/test-node 的 recorded=false 结果在本次 stdout，保存该响应，不把它当作可从正式历史重查的记录。

## 恢复已有运行

只有任务包含恢复/重试时才使用 `flow resume`；它可能再次调用外部系统并消耗正式运行额度。

- pause 使用原 runId，--input 是恢复节点收到的 body；受理后继续查询该 runId。人工确认节点通过 human-task confirm 处理，不用 pause 绕过确认。
- retry 只接受失败运行，从问题节点恢复；rerun 从头执行。两者固定使用原输入和原版本，不能传 --input 覆盖；修了新版本后应新建运行验证该版本。
- retry/rerun 从响应读取新的 runId，sourceRunId 是原运行。相同操作恢复请求保持原 --idempotency-key，不同操作使用不同 key。
- status=failed/terminated/break 返回非零，stdout 仍保留新的运行 ID；不要把 accepted=true 当作恢复成功。`flow logs` 核对节点最后一次结果，终态用 `flow runs` / `flow diagnose` 核对，不假定日志对象必有 status。
- human-task retry-resume 只用于 RESUME_FAILED；先读取任务的 resumeDelivery 和原运行状态。提交确认成功也需要观察运行终态，不能重复 confirm。
