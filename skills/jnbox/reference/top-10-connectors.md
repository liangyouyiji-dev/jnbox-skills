# 高价值连接器接入指南

用途：面对大型开放平台文档时决定先做什么、怎么验收。具体连接器是否存在、动作数量、版本和鉴权字段全部以当前 catalog/detail 为准，不保存环境快照。

## 总规则

1. 首批只做 3–8 个高频动作，不搬运全量 API。
2. 读取文档前先检查专用源登录态；公开开放平台在未登录时立即回退同厂商公开官方页面，禁止用第三方转载补关键事实。
3. 先 `catalog search/actions/describe`；已有官方动作直接复用，不重复创建。
4. 新接入统一生成 `kind: ConnectorPackage`，走 `compile/lint/dry-run/apply/verify --strict`。
5. HTTP action 必须有文档给出的 `successStatusCodes`；业务码另写 response rule。
6. TOKEN/OAUTH/SIGNATURE 只通过 Schema v1 AuthConfig 注入，不在每个 action 中复制鉴权参数。
7. 文件、multipart、特殊签名、动态 schema 无法按当前 contract 建模时标为 unsupported，不生成假 JSON 动作。
8. Trigger 不通过 Package 创建；只从 catalog 获取已有 trigger detail 并在 Flow 中引用。
9. 至少用低风险 fixture 跑一个读取类 action；未做真实外部调用时明确报告未验证。

## 优先场景

| 优先级 | 场景 | 首批动作 | 常见风险 |
|---:|---|---|---|
| 1 | 钉钉/企微/飞书 | 消息、用户、部门、审批、待办 | token 注入位置、scope、旧/新版 API 混用 |
| 2 | HTTP/Webhook | HTTP request、已有 webhook trigger | 不得用通用 HTTP 取代已有官方动作 |
| 3 | MySQL/数据表 | 查询、写入、记录触发 | 动态 schema、SQL 权限、store/table ID |
| 4 | Jira/GitHub/GitLab | issue、comment、PR/MR、pipeline | PAT scope、分页、动态字段 |
| 5 | 邮件/文件存储 | 邮件触发、对象读写 | OAuth、binary、multipart、签名算法 |

使用前先查：

```bash
jnbox catalog search <keyword> --format json
jnbox catalog actions <connectorId> --format json
jnbox catalog triggers <connectorId> --format json
jnbox catalog describe <resourceId> --kind action --connector <connectorId> --format json
```

## 完成门禁

以下按阶段执行；live verify 前先准备 ready 默认账号和已授权的隔离测试目标。

```bash
jnbox package compile -F connector.package.yaml --strict --format json
jnbox package lint -F connector.package.yaml --strict --format json
jnbox package dry-run -F connector.package.yaml --strict --format json --out /tmp/plan.json
jnbox package apply -F connector.package.yaml --plan-id "$(jq -r .planId /tmp/plan.json)" --strict --format json
jnbox package verify -F connector.package.yaml --connector-id <connectorId> --against-live --require-published --strict --format json
jnbox auth fields <connectorId> --format json
jnbox action run <connectorId>/<actionId> --account-id <accountId> --input @fixture.json --format json
```

只有 compile/lint/dry-run/apply/verify 通过、账号 ready、完整 live verify 返回 E2E_VERIFIED，才可以报告“连接器可用”。Catalog 能发现但缺固定版本 schema、configSchema、compiler 或 fixture 时只能报告 `DISCOVERABLE_ONLY`。
