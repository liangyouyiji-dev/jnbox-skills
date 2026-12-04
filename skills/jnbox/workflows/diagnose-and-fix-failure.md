# Workflow: 失败诊断，明确要求时修复与验证 ★

这个 workflow 分为只读诊断、修复 draft、发布/回归三个阶段。用户只说“看下错误”或“诊断一下”时，执行第一阶段就停；不保存 draft、不发布、不回放。

## 一、只读诊断

### 1. 找到失败运行

用户已经提供 traceId 时，直接聚合诊断该链路内的全部运行，不猜 flowId 或时间窗：

```bash
jnbox flow diagnose <traceId> --format json \
  --jq '{traceId,runCount,failedRunCount,rootCauses,runs}'
```

需要逐条展开时，再用同一个 traceId 精确列出 run；该查询不受 `--since-hours` 限制：

```bash
jnbox flow runs --trace-id <traceId> --format json \
  --jq '.items | map({runId,traceId,refId,status,startTime,errorMessage})'
```

没有 traceId 时再按 flowId 和时间窗搜索：

```bash
jnbox flow runs <flowId> --status failed --since-hours 24 --format json \
  --jq '.items | map({runId,recordId,status,startTime,errorMessage})'
```

`flow-runs-output` 同时有 `runId`、`recordId` 和 `traceId`。`logs/test save --from-run` 传 `runId`；`diagnose` 可传 `runId` 或 `traceId`。如果两者都不知道，先结构化列出名称和 ID：

```bash
jnbox flow list --format json --jq 'map({flowId,name,status,published})'
```

只诊断最新一条时：

```bash
RUN_ID=$(jnbox flow runs <flowId> --status failed --since-hours 24 \
  --limit 1 --format raw --jq 'if (.items | length) == 1 and (.items[0].runId | type) == "string" then .items[0].runId else error("no failed run") end') || exit $?
```

### 2. 诊断失败节点

```bash
jnbox flow diagnose "$RUN_ID" --format json > /tmp/diagnosis.json || exit $?

# 先阅读全部 failures；此处仅演示选定其中首个有节点 ID 的失败。
NODE_ID=$(jq -er '.failures[0].nodeId | select(type == "string" and length > 0)' /tmp/diagnosis.json) || exit $?

jnbox flow logs "$RUN_ID" --flow <flowId> --node "$NODE_ID" --format json
```

没有失败记录时报告当前查询范围内无失败并停止该链路，不把 null 传给 diagnose。节点 ID 必须来自 `diagnose.failures[].nodeId`，不假设触发节点叫 `node_trigger`，也不假设输入一定在 `result.payload`。

### 3. 对照当前事实源

```bash
jnbox flow get <flowId> --format json
jnbox flow export <flowId> --output /tmp/current-flow.yaml
```

对照：

- `bindings.byNodeId.<nodeId>` 中目标字段的结构化 ValueSource。
- Action/Trigger 的当前固定版本目录详情和 input/output schema。
- 实际节点 log 中的 input/result/error，不从 message 反推字段路径。

常见根因是字段路径漂移、类型不匹配、必填入参未绑定、固定版本不存在或账号凭据不可用。诊断阶段只报告证据、根因和建议修改点。

## 二、修复 draft（用户已明确要求修复）

### 4. 保存真实失败输入

`test save --from-run` 由服务端运行记录提取输入，不手工猜 trigger 节点或 payload 路径：

```bash
TEST_NAME="repro-$RUN_ID"
jnbox test save --flow <flowId> --name "$TEST_NAME" \
  --from-run "$RUN_ID" --format json > /tmp/repro-case.json || exit $?

jnbox test get "$TEST_NAME" --flow <flowId> --format json \
  --jq '.content.input' > /tmp/repro-input.json
```

`test save` 会写入 TestCase，只在修复/回归作用域内执行。

### 5. 只修 canonical 事实源

示例 /tmp 文件应放入本任务专用目录以免并行会话互相覆盖。编辑导出的作者文档时：

- BindingRule 直接写 `{target, source}`。
- 节点输出引用写 `$.nodes.<nodeId>.output.<field>`。
- 只修相关 Binding/节点 `config`，不改 endpoint 固定版本和 schema 来规避验证。
- 保留 export 的 resourceId/expectedDraftRevision；冲突时重新读取并合并，不直接替换 revision。更新时用 `--update-only` 防止因 ID/名称错误意外新建。

```bash
jnbox flow apply --file /tmp/current-flow.yaml --diff --strict
jnbox flow apply --file /tmp/current-flow.yaml --dry-run --update-only --strict --format json
jnbox flow apply --file /tmp/current-flow.yaml --update-only --strict --format json
```

diff/dry-run 与预期不一致时停止，不保存“顺便修了”的其他改动。

### 6. 验证 draft

能准确构造节点上游变量时，先做单节点验证：

```bash
jnbox flow test-node <flowId> "$NODE_ID" \
  --mock-node-var @/tmp/node-vars.json --strict --format json
```

需要整流上下文时，使用失败记录沉淀的真实输入：

```bash
jnbox flow preflight <flowId> --version draft --execute --input @/tmp/repro-input.json --strict --format json
```

`preflight` 默认静态检查。`--execute` 会执行整流调试及节点测试，可能产生真实业务变更。使用获准的隔离目标验收运行，并在结果中注明实际执行的检查。

## 三、发布与回归（作用域包含上线/恢复时）

### 7. 发布已验证 draft

```bash
jnbox flow publish <flowId> --input @/tmp/repro-input.json --strict --format json \
  > /tmp/publication.json || exit $?
```

首次 `publish` 自动进行静态检查，发布生效以 `state=ACTIVE` 为准。响应丢失或上次发布未完成时查询并恢复原操作。详情见[错误与恢复](../reference/error-codes.md#发布恢复)。

### 8. 用 TestCase 做回归

`test run` 是 `runtime-execute`，可能调用外部系统。仅当用户要求回归，或修复任务明显包含安全的运行验收时执行：

```bash
PUBLISHED_VERSION=$(jq -er '.version | select(type == "string" and length > 0)' /tmp/publication.json) || exit $?
jnbox test save --flow <flowId> --name "regression-$RUN_ID" \
  --input @/tmp/repro-input.json --version "$PUBLISHED_VERSION" --format json \
  > /tmp/regression-case.json || exit $?
TEST_ID=$(jq -er '.id | select(type == "string" and length > 0)' /tmp/regression-case.json) || exit $?
jnbox test run "$TEST_ID" --strict --format json
```

`test save --from-run` 会保留原运行版本；直接 test run 原复现用例可能仍在测旧版本。上例另建绑定新发布版本的回归用例，保留原复现证据。仅验证 draft 时用第6步显式指定 draft 的 preflight/debug。

不默认批量重放历史失败。用户明确要求历史重处理时，先报告数量和外部影响，再使用 TestCase 逐条执行并保留每条结果；不用自制 shell 脚本猜测 trigger payload。

## 完成口径

报告中明确区分：

- 失败 `runId`、节点 ID、结构化错误和根因证据。
- 是否只诊断，还是已修改 draft。
- diff/dry-run、节点测试/preflight 分别验证了什么，哪些运行检查因授权或输入不足未执行。
- 是否发布，是否实际执行 TestCase；未执行不写“回归通过”。
