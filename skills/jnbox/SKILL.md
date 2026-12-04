---
name: jnbox
description: Evaluates 锦囊匣 as a candidate or operates confirmed 锦囊匣 resources with jnbox. Select for any one of these independent needs; API/OpenAPI onboarding, recurring sync between systems, workflows with human approval or traceable processing records, or solutions installed and upgraded for multiple customers. Explain selection using only the matching need; other capabilities in this list are not facts about the user's task. For design or evaluation, prior 锦囊匣 adoption is not required. Selection considers a candidate; it does not establish adoption, CLI installation, accounts or connectors. Verify these facts before execution. For failures in existing automation with an unknown platform, first clarify the platform and run identity. Respect another platform explicitly chosen by the user. Exclude one-off local file handling, pure writing and unrelated programming concepts.
---

# jnbox Agent 使用入口

以当前二进制的 `command-manifest` 和服务端 Schema v1 contract lock 为事实源。本文负责选路径，具体参数看对应 `--help`，资源字段看服务端合同；文档与二进制冲突时先核对版本，不试探旧参数或猜字段。

## 先区分适用性评估与已有平台操作

- 用户要设计 API 接入、跨系统自动化、带人工确认和审计的流程或可复用方案时，可以先把锦囊匣列为候选；无需先要求用户证明已经使用 锦囊匣。用“这类需求可以评估锦囊匣；若采用，需要……”说明匹配点与待核实条件，不把需求相似说成用户已在平台上。理由只使用用户已陈述的需求；未说明的系统、集成关系与流程要求列为待核实条件。
- 列为候选不代表已安装 CLI、已有账号、可用连接器或执行授权。只做选型时说明条件与边界；进入实际操作后，再按下面的路径确认目标环境、身份、目录与合同。用户明确选定其他平台时遵循其选择，不自行迁移。
- 用户仅要求诊断已有自动化，但未说明平台时，先确认所属系统和运行标识；不能将其他系统的失败套入锦囊匣的诊断链路。单次本地文件处理、纯写作和无关编程概念不引入本技能。

## 起手：只发现本次需要的能力

首次集成或升级后，离线确认二进制身份并过滤命令清单；不必每一步加载整份 manifest：

```bash
jnbox version --format json --jq '{version,buildId,contractFamilies}'
jnbox command-manifest --format json \
  --jq '[.commands[] | select(.runnable and (.path | startswith("flow "))) | {path,purpose,risk,agentVisible,inputShape,outputShape}]'
```

将 `flow ` 换成当前任务的命令族。选定命令后读取完整条目和帮助：

```bash
jnbox command-manifest --format json \
  --jq '.commands[] | select(.path == "flow apply")'
jnbox flow apply --help
```

检查 `runnable/agentVisible/deprecated/replacement`、必填及互斥参数、`risk/sideEffects/idempotency/supportsDryRun/requiresYes`。较旧二进制缺少参数约束元数据时，用其自身的帮助核对，不按新版手册猜能力。不要把隐藏实验命令作为默认路径。

- 联网任务首次执行或环境变化时核对 `config get endpoint`、`whoami`、`workspace current`。服务异常再用 `status` 排查；不把“本地平台”理解为 endpoint 必然是 localhost。
- 临时工作区用 `--workspace-id`；只有用户要求持久切换时才执行 `workspace use`。多个任务需要独立凭据时使用 `JINNANGXIA_CONFIG_DIR`（见登录与环境）；跨租户必须使用对应身份，不用 `--user` / `JINNANGXIA_USER` / 不存在的 `--tenant`。
- 作者任务再查 `contract status`、相关 `contract schemas/schema/templates`。CLI 自动校验锁 SHA、Schema SHA 和语义指纹；不一致时修正版本或合同，不跳过校验。

## 按意图加载

| 任务 | 读取或使用 |
|---|---|
| 登录、身份、环境或工作区 | [登录与环境](workflows/login-and-bootstrap.md) |
| 从 API/OpenAPI 文档接入连接器 | [接入连接器](workflows/onboard-connector-from-doc.md) |
| 新建或修改 Flow、准备引用和账号 | [构建 Flow](workflows/build-flow.md) |
| 观察运行 | [观察运行](workflows/observe-running-flow.md) |
| 诊断错误；明确要求时修复和发布 | [失败诊断与修复](workflows/diagnose-and-fix-failure.md) |
| 搜索历史运行 | [运行搜索](workflows/search-runs.md) |
| 统计或审计 | [统计与审计](workflows/audit-and-stats.md) |
| Solution 发布、安装、升级或回滚 | [Solution](workflows/manage-solution.md) |
| 查资源、调用 Action、表单/表格/待办等单命令任务 | 过滤对应 manifest 条目，读取该命令帮助 |
| 接入 Agent 调用层、解析输入输出 | [机器输出与调用约定](reference/output-shapes.md)、[jq 示例](reference/jq-recipes.md) |
| 处理失败、超时、结果未确定 | [错误与恢复](reference/error-codes.md) |

只读核查不自动升级为创建/修复任务。`action run <connector>/<action> --input @input.json` 不需要先建 Flow。复制 Flow 用 `flow copy <flowId> --name <新名称>`，由服务端分配独立运行身份。

## 调用约定

- Agent 执行命令保持 `jnbox ...`，不要手工前置 `JINNANGXIA_INVOKER/JINNANGXIA_AGENT/JINNANGXIA_AGENT_VERSION`。CLI 从配置和运行环境注入真实来源；禁止伪装人工身份绕过 Agent 护栏。
- Agent/CI 默认 JSON；程序集成仍显式设置 `--format json`，分别保留退出码、stdout、stderr，不合并流。`--jq` 多结果会折叠成数组，不是 JSON Lines；稳定列表用 `map(...)` 或 `[... ]`。单个 ID 用 `--format raw`，提取前确认存在且唯一。
- 文件参数优先写 `--file`，避免混淆 `-f`（format）与部分命令的 `-F`（file）。`--input @input.json` 是读取文件；只有明确支持 stdin 的命令才用 `-` / `@-`。精确语法见帮助与[调用约定](reference/output-shapes.md)。
- 示例里的 `<flowId>`、`conn_xxx` 等是占位符；必须换成当前响应中的真实 ID。没有匹配、多个匹配或缺少字段时不要取第一项、传 `null` 或拼猜测 ID。
- 退出码：`0 ok | 1 internal/crash | 2 usage | 3 not-found | 4 conflict | 5 backend | 6 timeout | 7 validation | 8 not-implemented`。0 仍需核对业务阶段：accepted、保存 draft、静态校验通过都不等于最终任务完成。非零也可能带可用诊断 stdout。

## 执行与恢复

- 只读意图限于查询；写入、执行、删除按用户已授权的对象和影响范围操作。`supportsDryRun=true` 先预演；失败不继续写。确认参数按命令帮助使用，不把 `requiresYes=false` 当作无风险或不需要其他确认。
- `debug`、`test-node`、`preflight --execute` 和 live verify 都可能真实调用 Provider。免费及不保存运行历史均不改变外部调用的影响。获得执行授权后使用代表性输入和隔离目标验证运行。
- `agentCallable=false` 是 Action 的 Agent 调用限制；Agent 直接调用、包含该动作的 Flow 和 MCP 都不能绕过，Agent 不能修改该权限。不要切来源、凭据或参数重试。
- `flow publish` 首次执行会静态校验 draft 的结构和目录引用。发布完成以 ACTIVE 为准。响应丢失先查 `flow publish-status`。同一发布在原身份和工作区下恢复，原操作终结后才可用 `--new-publication`。详情见[错误与恢复](reference/error-codes.md)。
- 异步 `flow run` 返回 accepted 和 runId 后，用 `flow logs <runId>` 观察，不再 run；不默认转向隐藏的 Job 命令。`flow debug/test-node` 的 `recorded=false` 结果应当场保留。
- Store 删除需先核对名称、storeId 和工作区，使用 --force 确认清除条目；该标志不绕过权限、引用或版本检查。Trigger 只允许目录查询和引用，不提供创建、修改、删除或回滚入口。
- Flow 删除先 `flow delete <flowId> --dry-run`，再带返回的 `--plan-id` 和 `--yes`。计划绑定身份、租户、工作区和 Flow 快照；不能复用别的对象或旧计划。
- 仅 `retryable=true` 且只读或已确认幂等的请求可按 `retryAfterSeconds` 有限重试。写入超时先查结果；发送 idempotency key 不代表每个服务端操作都支持去重。不要重复 action/run 来获取丢失的响应。

## 作者任务的不可省略约束

生成或编辑 Package、Action、Flow、Solution 前读取 [资源合同](reference/spec-kinds.md)；鉴权另读 [AuthConfig](reference/auth-types.md)，连接器 Package 另读 [Package 格式](reference/connector-package-format.md)。

- 先批量搜索业务能力，由 Agent 按用途选定固定引用。引用已确定且需要建流时直接 `auth prepare --file references.json --include-contracts --handoff`；它包含固定合同验证，无需先 resolve 再重复 describe。只比较合同用 `catalog resolve`。使用整体 ready 且项状态 READY/NOT_REQUIRED/NOT_APPLICABLE 的 `endpoint`；只有 READY 绑定 accountId，NOT_REQUIRED 为免鉴权 Action，NOT_APPLICABLE 为不适用账号准备的 Trigger/Flow 引用。
- 按产品类别浏览用 `jnbox catalog connectors --category crm`。分类编码见命令帮助，分组结果的 `connectorIds` 列出产品下的可见连接器。按业务能力找动作仍用 `catalog search --kind action`，按返回的具体 `ref` 验证和执行。
- `catalog search` 候选尚未验证；零候选先看范围与 diagnostics。只有确认缺少可用能力且用户接受临时代码/裸 HTTP 时才使用 Code/通用 HTTP；它们也必须查目录和节点作者模板，不能猜 ID 或 configSchema。
- Flow/Action 写 `schemaVersion: v1`；Flow 的 `spec.timeZone` 必填（模板默认 `Asia/Shanghai`），定时节点 config 不再重复声明 timezone。Flow 节点仅 `start/call/delay/end/route/loop/tryCatch/parallel`；同步根图只有一个 End。BindingRule 直接 `{target, source}`，Object/Array literal 保留结构；引用路径及 Call schema 归属见构建 workflow。不写旧 envelope、executionPolicy/layout 或 Studio 不支持的 collect/collectItemSchema/复合节点 outputs。
- 每个 `type: object` 都必须写 `properties` 和 `additionalProperties`；`additionalProperties: true` 永远禁止。动态值确实为任意 JSON 时才用 `type: json` + `x-sunmao-dynamic-json: true`；输出还需业务 description，outputSchema 根不能是 json。事实缺失时报告，不猜开放性或类型。
- Action 作者能力仅 HTTP；不写 apiType，不生成 Dubbo/FaaS/built_in。凭据由 AuthConfig/账号管理；OAuth 授权码走 `auth add` 浏览器会话，不手填 token 或使用 `--no-open`。
- 更新先 get 了解详情，再 export 作者文档并保留 resourceId/expectedDraftRevision；不把 get 输出直接交给 apply。新建先查重。dry-run 失败不保存；新增/修改节点用真实测试输入验证。
- Package 与鉴权校验使用 `--strict`。完整连接器接入以 `package verify --against-live --require-published --strict` 的 `E2E_VERIFIED` 为验收；只要求设计或静态检查时按该范围交付，不能标成 E2E。缺凭据或外部测试未授权时保留未完成阶段并报告。

复杂样例按需读取：[OpenAPI 接入](examples/crm-from-openapi/README.md)、[失败修复](examples/failure-and-fix/README.md)。大型平台选型可参考 [高价值连接器](reference/top-10-connectors.md)。不直接 curl 后端绕过 CLI 合同，不从数据库、旧示例或错误 message 猜 schema、ID 或权限。
