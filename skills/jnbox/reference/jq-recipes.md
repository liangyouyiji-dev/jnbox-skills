# Reference: 可组合的 jq 示例

单命令用内置 --jq；跨命令组合或处理已保存 JSON 才使用外部 jq。输出聚合语义见[调用约定](output-shapes.md#jq-与-raw)。以下占位符必须换为已确认的真实 ID。

## Flow 列表与详情

```bash
jnbox flow list --format json --jq 'map({flowId,name,status,published})'

jnbox flow get <flowId> --format raw --jq '.flowSchema.graph.nodes | length'

jnbox flow get <flowId> --format json \
  --jq '[.flowSchema.graph.nodes[] | select(.type == "start" and .endpoint.kind == "trigger") | {id,endpoint}]'

jnbox flow export <flowId> --format json --jq '.spec'
```

`get` 的 DAG 在 flowSchema，`export` 的作者 DAG 在 spec。需要更新时保留完整 export 外壳；不要把上面投影出的 spec 单独交给 apply。

## 运行、分页与诊断

```bash
jnbox flow runs <flowId> --status failed --since-hours 24 --format json \
  --jq '{items:(.items | map({runId,recordId,status,startTime,errorMessage})),page}'

jnbox flow runs --trace-id <traceId> --format json \
  --jq '{items:(.items | map({runId,traceId,refId,status})),page}'

jnbox flow diagnose <runId> --format json --jq '{runId,healthy,failureCount,failures}'

jnbox flow diagnose <traceId> --format json \
  --jq '{traceId,runCount,failedRunCount,rootCauses,runs}'
```

分页响应中的 page 必须保留。`hasMore=true` 时用 nextCursor 续页并保持原查询范围；只有明确要当前页时才丢掉分页信息。traceId 查询是全链路查询，不与 flowId、时间窗或其他过滤器混用。

已确认有失败记录时，取最新 runId；若并发变化导致为空，显式失败而不是得到字符串 null：

```bash
RUN_ID=$(jnbox flow runs <flowId> --status failed --since-hours 24 --limit 1 \
  --format raw --jq 'if (.items | length) == 1 and (.items[0].runId | type) == "string" and (.items[0].runId | length) > 0 then .items[0].runId else error("no failed run in this scope") end') || exit $?
jnbox flow diagnose "$RUN_ID" --format json
```

节点 ID 从诊断结果中选择；没有 failures 时不要调用 logs --node。不要硬编码节点名或假设原始 Flow 输入位于某个 result.payload，需要复现输入时走 test save --from-run。

## Catalog 与账号

```bash
jnbox catalog connectors --name '电商' --format json \
  --jq 'map({connectorId,name,displayName,status})'

jnbox catalog actions <connectorId> --format json \
  --jq 'map({actionId,name,status,version,publishedVersion})'

jnbox catalog describe <actionId> --kind action --connector <connectorId> \
  --version <version> --format json --jq '{inputSchema,outputSchema,flowEndpoint}'

jnbox auth list --connector <connectorId> --format json \
  --jq 'map({id,name,credentialStatus,isDefault})'

jnbox auth list --connector <connectorId> --format json \
  --jq '[.[] | select(.isDefault == true or .isDefault == 1)]'
```

版本从搜索结果原样带入，不把默认“当前正式版”当成选定的固定版本。账号列表只反映当前页和已保存状态；为 Flow 准备引用和账号优先使用 auth prepare。

## 写入结果先保存，再提取

在已授权的 Package 写入步骤中，保留完整计划与应用响应，不在写命令上直接投影成一个 ID：

```bash
jnbox package dry-run --file package.yaml --strict --format json \
  --out plan.json || exit $?
PLAN_ID=$(jq -er '.planId | select(type == "string" and length > 0)' plan.json) || exit $?
jnbox package apply --file package.yaml --plan-id "$PLAN_ID" \
  --strict --format json --out apply.json || exit $?
CONNECTOR_ID=$(jq -er '.connectorId | select(type == "string" and length > 0)' apply.json) || exit $?
```

修改 Package、工作区或目标连接器后重新 dry-run，不把旧 plan 套到新内容。若 apply 报错但可能已写入，先按[错误与恢复](error-codes.md)核查，不把提取失败当作远程未执行。

## 跨命令统计

以下为 Bash 示例；Flow 列表先保存为数组，再由外部 jq 输出逐行 ID。`--jq '.[].flowId' --format raw` 不能直接交给 while read，因为多结果是 JSON 数组。

```bash
set -euo pipefail
jnbox flow list --format json > flows.json
jq -r '.[].flowId' flows.json | while IFS= read -r fid; do
  name=$(jnbox flow get "$fid" --format raw --jq '.name')
  stats=$(jnbox flow stats "$fid" --since-hours 168 --format json)
  jq -cn --arg flowId "$fid" --arg name "$name" --argjson stats "$stats" \
    '{flowId:$flowId,name:$name,stats:$stats}'
done
```

这里的最终输出由外部 jq -c 生成 JSON Lines；不把它与 jnbox 单次 JSON 输出混淆。工作文件放本任务专用目录。

## 保留退出码和诊断

```bash
if jnbox flow get <flowId> --format json > result.json 2> error.log; then
  jq '{flowId,name,version}' result.json
else
  exit_code=$?
  # 保留 result.json、error.log 和 exit_code；按错误合同诊断，不重试写操作。
  printf 'jnbox exit=%s\n' "$exit_code" >&2
fi
```

不能先写 `if ! jnbox ...` 再用 `$?` 取得原退出码，因为它已被逻辑取反。stderr 有进度或警告时保留原文，不能直接假定 error.log 是单个 JSON 文档。
