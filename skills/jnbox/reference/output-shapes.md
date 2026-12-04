# Reference: Agent 调用与机器输出

当前命令事实源是 `command-manifest`。`stdoutSchemaRef` 是 CLI 仓库内的输出 schema 路径，不是 `contract schema <schemaId>` 的服务端资源 ID；安装环境没有源码时，先读命令帮助和实际响应，不向服务端传这个文件路径。

```bash
jnbox command-manifest --format json \
  --jq '.commands[] | select(.path == "flow run") | {inputShape,outputShape,risk,sideEffects,idempotency}'
```

## 调用层

- 优先使用 argv 数组调用进程；复杂 JSON 放受保护的本地文件，再传 `--input @input.json`，不把用户内容拼成 shell 命令。
- 显式传 `--format json`，分别收集 exit code、stdout、stderr；不要使用 `2>&1` 后对合并文本做 JSON 解析。
- stdout 可能是对象、数组、标量，或在 artifact/no-output 模式下为空。`--output` 等旗标可能改变输出去向，读取该命令帮助。`package --out` 保存结果对象；`flow export --output` 写完整 YAML 且 stdout 为空；`flow template render --output` 写 YAML，机器格式仍返回含 content 的结果对象。
- 非零退出不意味着 stdout 一定为空：批量引用解析、账号准备、验证等命令可能先输出诊断结果再失败。保留两条流和退出码，禁止仅凭 stdout 存在继续写入。
- stderr 可能有进度文本、quota notice 或结构化错误；不要假定整个 stderr 永远恰好是一个 JSON。失败时读取错误的 code/path/hint/details；未找到结构化错误时保留原文并按退出码处理，不猜成功或重试。成功时 warning 不当作失败。
- 调用层 timeout、进程取消或网络超时不证明服务端回滚。写入结果未确定时按[错误与恢复](error-codes.md)查询，不自动重跑。

## 输入约束

manifest 的 `inputShape.flags[]` 提供类型、默认值及 `required/oneRequired/requiredTogether/mutuallyExclusive`；约束组是以空格分隔的 flag 名称。条件约束、位置参数与 flag 的关系仍以帮助为准。`-f` 是 format；仅部分命令支持 `-F` 为 file，集成时优先写全名。

| 输入类型 | 正确用法 | 边界 |
|---|---|---|
| JSON 字面量或文件 | `--input '{"key":"value"}'` / `--input @input.json` | `--input input.json` 是字符串内容，不是读文件；`@-` 也不自动代表 stdin |
| 作者或请求文件 | `--file document.yaml` / `--file body.json` | `--file` 通常直接接路径，不加 @；文件格式由命令决定 |
| 明确支持 stdin 的文件命令 | `package lint --file -`、`catalog resolve --file -`、`auth lint --file -` | 检查 acceptsStdin 和具体 flag 说明；不能推广到 flow/action apply 或表单/数据表命令 |
| 环境内容 stdin | `env set <name> --content @-` | `--content -` 同样支持；--content/--kv/--clear 互斥 |
| 登录 stdin | `login --pat-stdin`；`login --email <email> --password-stdin` | 密码模式必须提供 email；PAT 与密码登录互斥 |
| 可重复键值 | `--kv 'message=hello,world' --kv 'region=cn'` | 每次一个键值；值是字符串。typed JSON 使用内容文件 |

`form update --file` 是完整替换：先读取当前表单，保留 name/flowId/schema 及仍需使用的 theme/captcha 等字段，省略可选字段可能重置配置；不要把局部字段当作 PATCH。

JSON 对象输入必须构造为单个对象，不传 null、数组、重复字段或尾随第二个 JSON。所有 `<...>` 都是需替换的说明占位符，不能直接执行；业务字段和 ID 来自当前合同或用户提供的事实。

## jq 与 raw

内置 `--jq` 的聚合语义与外部 jq 的逐行输出不同：

- 一个结果：直接输出该值；多个结果：输出一个数组；零个结果：输出 null。
- 列表查询优先 `map(...)` 或 `[.[] | ...]`，使 0/1/N 条都保持数组。
- `--format raw` 对单个字符串不加 JSON 引号；对象和数组仍是一份 JSON，不是每项一行。多 Flow 循环应先保存数组，再用外部 `jq -r` 展开。
- `--jq '.items[0].runId'` 在无记录时可能成功输出 null；集成层必须先检查列表，或用 `if ... then ... else error(...) end` 明确拒绝缺失值。不把 null/空串当资源 ID。
- `--jq` 只是本地投影，不是服务端过滤或分页；即使 jq 表达式失败，前面的远程写入也可能已成功。写命令优先保留完整 JSON，再从保存结果提取 ID。

## 常用输出

| 命令 | 形态与关键字段 |
|---|---|
| `login` / `logout` | loggedIn/method/tenantId/userId/credentialsPath；注销为 success/loggedOut，不返回 token |
| `whoami` | 当前服务端身份 tenantId/userId；未认证返回非零，不检查不存在的 authenticated 字段 |
| `status` | schemaVersion 2、endpoint、server.up、serverIdentity.authenticated、localCredential、quota |
| `version` | 构建身份 version/buildId/contractFamilies；--check/--update 返回更新信息 |
| `contract templates` | **{items,fieldDescriptions}**；模板标识在 items[].templateId，不是 templates[].id；读取实际条目后再按用途选择 |
| `catalog search <query>` | 候选数组；搜索不等于固定合同已验证 |
| `catalog search --file` | protocolVersion/searchId/results；每项 candidates/page/diagnostics |
| `catalog resolve --file` | results[].selectionId/status/ref/callContract；只有 VERIFIED 可用；未完全就绪时非零 |
| `auth prepare --include-contracts` | ready/results；READY/NOT_REQUIRED/NOT_APPLICABLE 项返回 endpoint/callContract；READY 的 endpoint 显式绑定账号，后两者不添加 accountId |
| `package dry-run` | planId/canonicalHash/operations/diagnostics |
| `package apply` | status/connectorId/actions/flows/applyId |
| `connector verify` | ok/checks；每个检查为 name/status/message?，status 为 PASS/FAIL/SKIP |
| `package verify` | valid/checks/verificationStatus；live 成功需 E2E_VERIFIED |
| `flow list` | 数组，元素含 flowId/name/status/published |
| `flow get` | 详情对象，DAG 在 **flowSchema.graph / flowSchema.bindings** |
| `flow export` | 作者文档，DAG 在 **spec.graph / spec.bindings**；还含 schemaVersion/kind/mode/resourceId/expectedDraftRevision/metadata |
| `flow template render` | 模板结果对象，文档文本在 content；raw + --jq .content 可取 YAML |
| `flow apply` | 保存时 flowId/action/version；dry-run/diff 是不同结果分支，见帮助和 schema |
| `flow publish` / `publish-status` | 发布状态和 operation 信息；仅 ACTIVE 表示发布生效 |
| `flow run` | 同步终态结果，或异步 accepted + runId；accepted 不表示执行完成 |
| `flow debug` / `test-node` | recorded=false，本次响应中的 context 或 input/output；保留响应，不按正式运行日志查询 |
| `flow resume` | pause 受理后观察原 runId；retry/rerun 返回新的 runId/sourceRunId/status/replayed。终态失败返回非零且保留 stdout 中的运行 ID |
| `flow runs` | **{items,page:{hasMore,limit,nextCursor}}**，--cursor 续页 |
| `flow logs` | 完整运行；节点 result.payload 包装声明的输出，输出 Schema 本身含 payload 时会出现两层 payload；--node 返回单节点结果，--field 为 raw 投影，不能与 --node/--jq 混用 |
| `flow diagnose` | runId 查询为 healthy/failures；traceId 查询为 runCount/rootCauses/runs |
| `auth list` | 当前页的账号数组；有 --page/--page-size，不意味着全量账号 |
| `form/interface/data-table/issue/work-item list` | **{list,totalCount,...}**；分页字段与可用分页参数按各命令区分 |
| `action describe` | inputSchema/outputSchema/examples；--authoring 才返回作者详情与 draftRevision |
| `action run` | success/result/inputValue/outputValue 等执行结果；失败返回非零 |
| `test run-all` | {total,passed,failed,results} 对象；不是结果数组，逐项结果在 results |
| `solution publish` | solutionId/version/status/reviewStatus；pending_review 表示已提交审核，不能直接安装 |
| `test get` | 测试用例对象，输入在 content.input，绑定版本在 content.version；test run 使用该版本，flow run --case 只取输入并运行当前正式版本 |

`jnbox status --format json` 的已知到期时间使用带时区的 ISO 8601 时间。以 `quota.availableFp` 为服务端计算的实际可用余额，`quota.remainingBySource` 分列试用、套餐和加购余额。领取入口由 `quota.acquisition.freeClaimEnabled` 表示。网络探活失败写到 stderr，DNS 失败使用 `dns_error`，未收到 HTTP 响应时省略 `httpStatus`。旧脚本可加 `--verbose` 读取原输出。详细诊断可能包含本机路径和内部身份信息。

ID、版本、planId 必须来自本次响应。`flow get` 的详情不是 apply 输入；修改 Flow 应从 export 开始，保留 resourceId 和 expectedDraftRevision 防止意外创建或覆盖。

## 完成条件

- 查询空列表是正常结果：检查租户、工作区、过滤条件和分页，不据此断言资源永不存在。
- run accepted 后用 runId 观察；debug/test-node 当场核对输出；不为了拿日志再次执行。
- `ACTION_AGENT_INVOCATION_FORBIDDEN` / `FLOW_CONTAINS_AGENT_FORBIDDEN_ACTION` 不可重试或绕过。
- `ACCOUNT_PREPARATION_INCOMPLETE` 与目录批量解析失败保留每项 status/reason；不能丢掉未完成业务步骤后宣称整体可执行。
- 搜索 urlConflictExcluded/urlInvalidExcluded 表示 URL 搜索材料存在问题；不从被排除 URL 猜执行配置。

独立登录态使用 `JINNANGXIA_CONFIG_DIR`，配置方法与隔离范围见[登录与环境](../workflows/login-and-bootstrap.md#独立登录态)。
