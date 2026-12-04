# Reference: 退出码与结构化错误

## 退出码

| Exit Code | 含义 | Agent 处理 |
|---:|---|---|
| 0 | 成功 | 继续下一阶段 |
| 1 | CLI 内部异常或 crash（保留码） | 不重试写操作；保留原始 stderr/buildId 并诊断；crash 不保证有 JSON |
| 2 | usage | 修参数、flag、输入格式或不支持的 Kind |
| 3 | not-found | 重新查 catalog/detail；不要复用旧 ID |
| 4 | conflict | 核对冲突事实；过期计划重新预演，版本冲突重新读取并合并 |
| 5 | backend | 只有 `retryable:true` 才可有限重试 |
| 6 | timeout | 检查服务和外部依赖；确认安全后有限重试 |
| 7 | validation | 按 path/hint 修 Package/Auth/Flow，禁止继续 apply/publish |
| 8 | not-implemented | 换正式支持路径或停止 |

## stderr 结构

```json
{
  "code": "FLOW_DISPLAY_META_MISSING",
  "httpStatus": 400,
  "path": "flows[0].flowSchema.bindings.byNodeId.node_code[0].source",
  "message": "source must be a structured ValueSource",
  "hint": "Compile the Flow Package with the current server contract.",
  "retryable": false,
  "details": {}
}
```

上例仅展示结构。stderr 可能同时有进度、警告或非 JSON 的内部错误；保留原文，提取明确的错误对象，不把 quota notice 当作业务错误。决策以退出码和 `code + retryable + retryAfterSeconds + path` 为准，不解析 Java stack 或人类表格文本来猜字段。

常见分类：

| code/现象 | 处理 |
|---|---|
| `PACKAGE_SCHEMA_INVALID` / `PACKAGE_COMPILE_FAILED` | 修源 Package；不要手改 canonical 绕过 |
| `PACKAGE_PLAN_REQUIRED` / `PACKAGE_PLAN_CONFLICT` | 重新 `package dry-run`，把新 planId 交给 apply |
| `AUTH_*` | 先 `auth lint/explain/simulate`，检查当前 AuthConfig source/path/phase/capture |
| `CATALOG_REF_NOT_FOUND` / not-found | 重新 `catalog search/actions/triggers/describe` 获取真实 ID/版本 |
| `CATALOG_SEARCH_PLAN_INVALID` | 按 path 修批量计划或 flags，不重试原请求 |
| `CATALOG_SEARCH_TIMEOUT` | 本次无部分结果；检查范围及服务，再调整搜索时限 |
| `CATALOG_SEARCH_RESPONSE_INVALID` | 服务响应违反目录合同；先排查版本/服务，不使用该结果绑定节点 |
| `CATALOG_REFERENCE_RESOLUTION_INCOMPLETE` | 保留 stdout 中全部结果，检查各项 status/reason，仅使用满足需求的 VERIFIED 合同 |
| `FLOW_POST_SAVE_VERIFICATION_FAILED` | Flow 已保存；从 details.flowId/version/persisted 读取身份，先 get/export 和审计核对，不重复创建 |
| `FLOW_*` validation | 修Schema v1 的 Flow graph、binding、Schema 或变量引用，再 dry-run |
| `FLOW_SCHEMA_VALIDATION_FAILED` + issue `node_required_config_missing` | 从 `details.issues[].missingInputs` 读取完整输入路径，为该节点填写固定值或绑定上游输出；不要重试原请求 |
| OAuth timeout | 重新检查 provider callback/session；不要调用隐藏 `auth oauth-*` 迁移命令 |
| 账号 not ready | 修 required fields、fetch/capture/validate；不要依赖默认账号兜底 |

## 重试规则

- usage、not-found、conflict、validation、not-implemented：不重试相同请求。
- backend/timeout：只有错误明确 `retryable:true` 且操作幂等或无写入时，按 `retryAfterSeconds` 等待并最多重试两次。
- Package apply 失败：保留 applyId、planId 和 traceId，查询对应 connector/action/flow 及审计记录核对实际落库结果；没有通用的 package status 命令，不猜入口或直接重复提交旧 plan。
- 外部 action 失败：鉴权、权限、业务码或 schema 错误应修配置，不当网络抖动重试。

不要直接 curl 后端绕过 jnbox 的错误映射和兼容处理。

## Flow 必填入参诊断

`flow apply` 或 `flow publish` 返回 `FLOW_SCHEMA_VALIDATION_FAILED` 时，逐项读取
`details.issues`（兼容字段为 `details.diagnostics`）：

```json
{
  "code": "node_required_config_missing",
  "nodeId": "node_action",
  "nodeName": "deepseek / create-chat-completion",
  "inputPath": "Body",
  "missingInputs": ["Body.model", "Body.messages"],
  "message": "节点「deepseek / create-chat-completion」缺少必填入参：Body.model、Body.messages",
  "remediation": "打开该节点的“入参”配置，为上述字段填写固定值或绑定上游节点输出后再发布。"
}
```

Agent 必须按 `nodeId` 定位节点，按 `missingInputs` 逐字段修改 canonical
`bindings.byNodeId[nodeId]`，然后重新 `flow apply --dry-run`。`nodeName` 和
`message` 仅用于向人说明，不能代替稳定 ID；不要通过删除 input schema 的
`required` 绕过校验。

## 发布恢复

只读查询必须同时提供 Flow 和发布操作标识：

```bash
jnbox flow publish-status <flowId> <operationId> --format json
jnbox flow publish-status <flowId> --request-key <originalKey> --format json
```

两种查询选一种；operationId 与 --request-key 互斥。只给 flowId 不能确定是哪次发布。

首次 flow publish 自动 preflight 并保存本地发布回执。发布响应包含 operationId/state，只有 ACTIVE 是完成，PREPARING/READY 仍待处理；FAILED/SUPERSEDED 先读取失败事实。

```bash
jnbox flow publish-status <flowId> <operationId> --format json

# 提交响应丢失，但调用方保留了原 request key 时：
jnbox flow publish-status <flowId> --request-key <requestKey> --format json
```

operationId 与 --request-key 二选一；查询不会提交发布。恢复原发布时保持原 endpoint、身份、工作区、输入文件和 idempotency key，使用原 publish 命令；CLI 读取回执，不重复 preflight。flow apply mode=publish 也应保留原作者文件。不要删除回执或换 key 试探。

只有原操作已终结且现在确实要发布新 draft 时才使用 --new-publication；若提供 --idempotency-key，必须是该新发布自己的 key。不能因读取超时就把它当作新发布。

## 写入结果未确定

- 命令报错可能发生在远程成功之后，例如 jq、输出写盘或后置验证失败。先查资源/审计和当前版本，再决定修复或后续动作。
- 只给 --idempotency-key 不足以证明所有操作可安全重试；同一操作的 key 不能换，另一操作也不能复用它。按具体服务合同判断。
- action run、flow run、live verify 超时后先查已知 runId/traceId；缺结果不等于未执行，不能自动再发一次外部写入。
- 重新 dry-run 用于事实已核对后的新计划，不用于掩盖部分 apply 成功。
