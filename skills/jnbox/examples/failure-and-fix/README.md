# Example: 失败诊断、修复 draft 与可控回归

用户报告 `onboarding-on-customer-created` 最近失败。本例先做只读诊断；只有用户明确要求修复后才进入写入阶段。

## 1. 只读诊断

```bash
FLOW_ID=$(jnbox flow list --name "onboarding-on-customer-created" \
  --format raw --jq 'map(select(.name == "onboarding-on-customer-created")) | if length == 1 then .[0].flowId else error("expected one exact Flow match") end') || exit $?

jnbox flow runs "$FLOW_ID" --status failed --since-hours 24 --format json \
  --jq '.items | map({runId,recordId,status,startTime,errorMessage})'

LATEST_FAIL=$(jnbox flow runs "$FLOW_ID" --status failed --since-hours 24 \
  --limit 1 --format raw --jq 'if (.items | length) == 1 then .items[0].runId else error("no failed run") end') || exit $?

jnbox flow diagnose "$LATEST_FAIL" --format json \
  --jq '{runId,failureCount,failures,healthy}'
```

假设 `diagnose.failures[0]` 返回：

```json
{
  "nodeId": "n_create_customer",
  "errorCode": "VALIDATION_ERROR",
  "errorDetail": "name 不能为空"
}
```

从诊断结果取节点 ID，再读真实节点记录：

```bash
NODE_ID=$(jnbox flow diagnose "$LATEST_FAIL" --format raw \
  --jq 'if (.failures[0].nodeId | type) == "string" then .failures[0].nodeId else error("no failed node") end') || exit $?

jnbox flow logs "$LATEST_FAIL" --flow "$FLOW_ID" \
  --node "$NODE_ID" --format json

jnbox flow export "$FLOW_ID" --output /tmp/current-flow.yaml
```

对照 action/trigger 固定版本 schema 和 log，确认触发输出字段是 `fullName`，而当前 BindingRule 引用了 `name`。只读请求到这里结束，报告根因和建议修改，不 apply/publish/run。

## 2. 修复 draft

用户明确要求修复后，先由服务端从失败 run 沉淀真实 Flow 输入：

```bash
TEST_NAME="repro-$LATEST_FAIL"
jnbox test save --flow "$FLOW_ID" --name "$TEST_NAME" \
  --from-run "$LATEST_FAIL" --format json > /tmp/repro-case.json || exit $?

jnbox test get "$TEST_NAME" --flow "$FLOW_ID" --format json \
  --jq '.content.input' > /tmp/repro-input.json
```

修改 `/tmp/current-flow.yaml` 中的 canonical BindingRule：

```yaml
# Before
bindings:
  byNodeId:
    n_create_customer:
      - target: $.Body.name
        source:
          kind: reference
          path: $.nodes.n_trigger.output.name

# After
bindings:
  byNodeId:
    n_create_customer:
      - target: $.Body.name
        source:
          kind: reference
          path: $.nodes.n_trigger.output.fullName
```

然后按 diff、联网 dry-run、保存 draft 的顺序执行：

```bash
jnbox flow apply --file /tmp/current-flow.yaml --diff --strict
jnbox flow apply --file /tmp/current-flow.yaml \
  --dry-run --update-only --strict --format json
jnbox flow apply --file /tmp/current-flow.yaml \
  --update-only --strict --format json
```

## 3. 验证与发布

在真实外部调用已获授权且测试目标明确时，用失败时的真实输入验证 draft：

```bash
jnbox flow preflight "$FLOW_ID" --version draft --execute --input @/tmp/repro-input.json \
  --strict --format json
```

`preflight` 默认静态检查。`--execute` 会执行调试和节点测试，可能产生真实业务变更。

修复作用域明确包含上线时：

```bash
jnbox flow publish "$FLOW_ID" \
  --strict --format json
```

首次 `publish` 自动静态校验，发布生效以 `ACTIVE` 为准。响应不确定时用 `publish-status` 查询并恢复原回执。

用户要求回归，且 TestCase 可能产生的外部影响在作用域内时：

```bash
jnbox flow run "$FLOW_ID" --case "$TEST_NAME" --format json
```

flow run --case 只读取用例输入，执行当前正式 Flow；先核对发布成功和版本。这不同于 test run 按用例保存的 content.version 运行；绑定原失败版本的复现用例不直接充当新版本验收。

不从 `.context.n_trigger[0].result.payload` 手工抽取输入，不默认批量正式回放所有历史失败。

## 4. 完成报告

报告包含：

- 失败 runId、节点 ID 和结构化错误。
- canonical BindingRule 的 before/after。
- diff/dry-run/apply 是否成功。
- preflight 真实执行了哪些检查，是否有尚未完成的运行检查。
- 是否发布、是否使用 TestCase 输入执行正式回归；未执行的步骤明确写“未验证”。
