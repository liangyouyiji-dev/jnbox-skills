# Example: 从 OpenAPI 接入 CRM 连接器

用户给出 `./crm.openapi.yaml`，系统使用固定 Bearer Token。Agent 先从 OpenAPI 提取文档事实并写出 `./crm.package.yaml`，其顶层必须是 `kind: ConnectorPackage`。

## 验证 Package

```bash
jnbox status
jnbox contract schema connector-package --format json
jnbox package compile -F ./crm.package.yaml --strict --format json --out /tmp/crm.compiled.json
jnbox package lint -F ./crm.package.yaml --strict --format json --out /tmp/crm.lint.json
jnbox package dry-run -F ./crm.package.yaml --strict --format json --out /tmp/crm.plan.json
```

确认 diagnostics 无 ERROR、每个 HTTP action 都有 `successStatusCodes`，AuthConfig 编译结果通过当前 Schema v1 校验且不包含独立版本字段，再执行写入：

```bash
PLAN_ID=$(jq -er '.planId | select(type == "string" and length > 0)' /tmp/crm.plan.json)
jnbox package apply -F ./crm.package.yaml --plan-id "$PLAN_ID" \
  --strict --format json --out /tmp/crm.apply.json

CONNECTOR_ID=$(jq -er '.connectorId | select(type == "string" and length > 0)' /tmp/crm.apply.json)
jnbox package verify -F ./crm.package.yaml --connector-id "$CONNECTOR_ID" \
  --strict --format json
```

## 账号与动作验证

```bash
jnbox auth fields "$CONNECTOR_ID" --format json
jnbox auth add --connector "$CONNECTOR_ID" --name integration-test --field token=<token>
jnbox catalog actions "$CONNECTOR_ID" --format json
jnbox catalog describe <actionId> --kind action --connector "$CONNECTOR_ID" --format json
jnbox action run "$CONNECTOR_ID/<actionId>" --account-id <accountId> \
  --input @crm-read-fixture.json --format json
```

不要复制文档里的 connector/action ID。Flow 需要 CRM 动作时，重新读取当前 action detail 的 `flowEndpoint`、input/output schema 和正式版本。

完整接入验收还需确认该连接器有已授权设置的 ready 默认账号，再执行：

```bash
jnbox package verify --file ./crm.package.yaml --connector-id "$CONNECTOR_ID" \
  --against-live --require-published --strict --format json
```

静态 verify 或某一个 action 成功不替代全部动作验收。该步骤真实执行 Package 示例；先确认测试目标及外部影响，只有 E2E_VERIFIED 才报告完整接入通过。
