# 构建 Flow

先判断当前请求是否要求创建可运行流程。仅检查账号、解释不可执行原因或确认能力边界时，完成必要的只读核查后报告结果，不因资源类型是 Flow 就创建流程。对于确实需要调用动作的建流任务，先完成下面的固定引用和账号检查，再生成、渲染或提交作者稿；模板不是依赖就绪的证明。

已有完整固定引用时，可直接验证该引用，不必重复做自然语言搜索。账号准备未就绪时保留具体状态、selectionId 与用户需要补充的选择；只读查询可继续，不能猜账号、改默认账号或提交缺少原业务步骤的回显骨架。用户明确只要局部设计草稿时可以交付说明，但不得声称它可执行或已完成业务任务。

1. 先执行 `jnbox contract status --format json`；写命令会下载 Schema v1 contract lock，校验其 SHA 与 jnbox 内置锁一致，再缓存 Flow/ActionCall Schema。
2. 一次用 `jnbox catalog search --file queries.json` 获取全部节点意图的候选（`protocolVersion: v2`、`queries`）。每项包含 slotId/kind/query，可选 connectorId/connectorHints/queryHints；queryHints 为同义表达 OR，不是额外必填条件。Agent 阅读用途选择候选后，将 references.json 准备为 `protocolVersion: v2` 和 `references`（selectionId/kind/providerTenantId/connectorId/resourceId/version）。事件缺摘要时可先解析少量候选再选。只做合同比较时调用 `catalog resolve --file references.json`；要建流则直接进入第3步，避免重复解析。只有 VERIFIED 合同才能生成节点；保留固定版本，不猜 ID。零候选先检查范围与诊断，不能据此注册重复连接器。
3. 生成节点前执行 `jnbox auth prepare --file references.json --include-contracts --handoff --format json`；用户明确指定账号时增加 `--account selectionId=accountId`。它已包含第2步的批量固定引用验证；引用选定后可直接执行本命令，不必先单独 resolve 再逐项 describe。就绪结果的 `callContract` 提供本次验证的完整调用 Schema/configSchema 等事实，不生成业务图或绑定；`schemaSource=node` 仍需下文的节点作者模板。它只读当前工作区元数据，采用指定账号或唯一已配置默认账号，不调用 Provider。先看整体 `ready`，再按 `results[].selectionId/status` 定位未就绪项；`ACCOUNT_PREPARATION_INCOMPLETE` 是整体结果，不应掩盖具体的缺账号、待选择或账号失效原因。只使用 READY/NOT_REQUIRED/NOT_APPLICABLE 结果的 `endpoint`；只有 READY 显式绑定 `accountId`，免鉴权 Action 为 NOT_REQUIRED，Trigger/Flow 为 NOT_APPLICABLE。`callContract.flowEndpoint` 保留不带本次账号的固定合同，不代替准备结果的 `endpoint`。调用认证账号放在 `endpoint.accountId`，不能用 `config.accountId` 代替。`STORED_STATE_ONLY` 不保证凭据仍被 Provider 接受，发布和运行仍须复核。
4. 按 Schema v1 `Flow.schemaId=flow` 和 [spec-kinds](../reference/spec-kinds.md) 创建完整 Flow。所有 Edge 都有稳定 `id`；Route 条件写 `when.formula`，每条 Route 出边都写唯一整数 `priority`。同步 Flow 只创建一个根 End，所有 Route 分支和公共尾部节点必须在该流程出参节点之前汇聚。业务要求明确返回结构时，必须同时写 End 的 `outputSchema` 和对应出参绑定；只有 `type: end` 不代表已实现要求的返回值。异步入口同样需要根 End，但它必须为空输出且不能绑定出参；处理结果从运行日志或业务动作读取。
5. 每个入参直接写一条 `{target, source}`。Studio 的“输入”对应 literal/reference/template，“表达式”对应 expression。Object/Array literal 保持结构化 JSON。
6. Code、HTTP、Store、人工确认等都是 Action；脚本或扩展设置写节点 `config`，其结构必须匹配该固定动作的 `configSchema`。Webhook 签名密钥只通过 identity API 创建或轮换，Flow DSL 不得包含 `signSecret`。
7. Composite 内部引用遵守词法作用域。Loop 使用 `$.context.<loopId>.item/index`，TryCatch catch 使用 `.error`；外部只读运行合同声明的复合节点输出，如 Loop 的 `iterations/lastItem`。不得手写当前 Studio 子集不支持的 `outputs/collect` 来聚合结果。
8. 运行 `jnbox flow apply --file flow.yaml --dry-run --strict`。Flow 作者文件必须显式携带 `schemaVersion: v1`、`kind` 和 `mode`；CLI 与 Server 都只校验，不修复输入。
9. dry-run 通过后执行 `jnbox flow apply --file flow.yaml --strict --format json` 保存；CLI 自带保存后的 reopen/round-trip 校验。用 `flow export` 取得可再次编辑的完整作者文档；仅用户要求 UI 验收时再打开 Studio。发布 scope 内使用 `flow publish --input @input.json`，其自动 preflight 会真实执行动作，需代表性输入和已授权目标；手动节点测试用于定位问题，不必为了走清单重复执行同一外部动作。

### Call 的合同归属

新建独立同步 Flow 可先在 `contract templates` 中查找 `kind=Flow` 的 `flow.sync.v1`，读取模板后执行 `jnbox contract render flow.sync.v1 --set name=实际流程名`。它输出可编辑的 Start→End 文本回显骨架，不含业务动作；按任务调整入出参、添加已验证引用的 Call 及绑定。Action 和 FlowPackage 模板不能直接当作独立 Flow。骨架渲染或校验通过不代表业务任务完成，仍需原任务的运行与结果验收。

- 固定 Action 的 `schemaSource=action` 时，先读取 VERIFIED 合同以理解字段和编写绑定；新建 Call 优先只写已核实的 `endpoint`、业务绑定及合同要求的 `config`，不重复手写 Call 的 `inputSchema/outputSchema`。CLI 会从该固定版本装配 Schema，再做 strict 对齐与服务端校验；派生 Schema 仍需合同要求的数据表等源配置。引用或合同缺失时仍会失败，不猜测 Schema。
- `schemaSource=node` 不能采用上面的省略方式：使用 `catalog describe --snippet` 的 `flowNodeFields`/已发布节点作者模板，提供节点拥有的输入输出 Schema。不要用普通 Action 调用 Schema 代替它。
- Start 的 `outputSchema`（流程入参）和 End 的 `outputSchema`（流程结果）仍须按需求声明。已提交的 Schema 不匹配时先核对固定引用和合同，不通过删除字段掩盖错用动作或缺失事实。

仅做条件判断并返回建议时，可以只使用 Start、Route、End；无目录调用节点时跳过第2～3步，不为填充分支而添加 Code/HTTP/占位 Action。多个分支可以按业务需要汇合到同一个 End。

#数据表事件的字段 Schema 必须与固定 Trigger 版本一致：使用 `jnbox data-table event-schema <tableId> --event-type <eventType> --trigger-version <endpoint.version>` 获取，再写入入口 `outputSchema`。不要用当前目录版本替换已有 Flow 的固定版本，也不要手工补改 required 或 nullable。

## Route 与出参表达式

`when.formula` 和 `source.kind=expression` 使用同一表达式语法。读取流程变量写 `ref("canonical-path")`，不是直接把 `$.nodes...` 当作表达式变量；只有 `source.kind=reference` 的 `path` 字段直接写路径。例如已声明 Start.state 时：

```yaml
when:
  formula: 'EQUALS(ref("$.nodes.node_start.output.state"), "ready")'
```

表达式字符串内的路径使用双引号；JSON 文件还需正确转义这些双引号。不得编造 Schema ID `expression`。遇到表达式错误，先定位错误的 `.formula`，使用 `jnbox expression functions` 查询所需函数，通过 `--jq` 过滤相关条目；用 `jnbox expression validate --batch expressions.json --strict` 一次验证待修公式（文件格式为 `{"expressions":[{"path":"实际公式位置","formula":"待验证公式","expect":"boolean"}]}`）。Route 期望 boolean，出参按实际字段类型校验。校验通过后修改并重新提交完整 Flow，不用反复读取无关目录代替修稿。

最小 Binding 示例：

```yaml
bindings:
  byNodeId:
    node_send:
      - target: $.Body.message
        source:
          kind: reference
          path: $.nodes.node_start.output.message
```

禁止生成旧 DML 外壳、字符串 mappings、合同外编辑字段、旧 Endpoint 别名和隐式路径归一化。

模型消息先绑定结构化数组，再绑定消息内容；不要用字符串拼接数组 JSON。literal 基础值本身也会校验，后续覆盖不能掩盖基础值的合同错误。`required` 只要求字段存在；空字符串是否允许由 `minLength`、`enum` 等约束决定：

```yaml
- target: $.Body.messages
  source: {kind: literal, value: [{role: user, content: "请根据输入文本生成结果。"}]}
- target: $.Body.messages[0].content
  source: {kind: reference, path: $.nodes.node_start.output.text}
```

source 和 target 都支持数字下标。必填目标读取 `[0]` 时，来源须有 `minItems` 等存在性保证；否则应明确处理空数组或可空结果。`JSON_PATH` 可用于显式运行期取值，但不替代静态字段合同。
`JSON_STRINGIFY` 输出合法 JSON 文本：字符串包含引号和转义，null 输出文本 `null`；普通文本展示转换使用 `TO_TEXT`。
任务要求模型生成摘要或建议时，必须把实际源数据绑定到已解析、已准备账号的模型动作，再返回模型结果；`JSON_STRINGIFY` 原始响应只做序列化，不能替代这一步。能力或合同缺失时报告缺失事实，不提交删去该处理步骤的减配 Flow。

如果任务要求“直接返回接口响应对象”，将固定 Action 合同中的 `outputSchema.properties.Body` 用作 End 的 `outputSchema`，并按其中声明的字段绑定。例如响应对象已声明 `total/items`：

```yaml
bindings:
  byNodeId:
    node_end:
      - target: $.total
        source: {kind: reference, path: $.nodes.node_read.output.Body.total}
      - target: $.items
        source: {kind: reference, path: $.nodes.node_read.output.Body.items}
```

`node_read` 必须是本图实际调用节点，字段来自实际合同，不固定使用上述示例字段。当前作者合同支持 `target: $` 绑定整个根值；根值同样必须满足 End.outputSchema。不要把完整 HTTP 输出（含 Body/Headers/statusCode）当作业务响应，也不要只补绑定而遗漏 End.outputSchema。业务要求字段裁剪或重新组织时，应按要求声明 End Schema 并逐字段绑定。运行验收同时核对返回形状和值，不能只看 status=success；缺 Schema 的 strict 错误应补齐事实源，不关闭 strict。

MAIL Flow 首次保存时服务端分配 config.mailboxAddress。保存后的核验会确认该地址属于当前 Flow 的唯一活动邮箱；后续编辑从 export 开始并保留这个运行身份。flow mail-allocate 默认复用已分配邮箱，取得地址不等于入站邮件链路已配置或经过收信测试。

## 人工账号交接与跨会话恢复

准备账号时使用 `--handoff`；未就绪响应的 `handoffId`、`resume` 和每项 `handoffUrl` 是原任务回执。把 Studio 链接交给操作者，保留回执，不新建重复 Flow 或猜选账号。Studio 选定可用账号后可复制恢复命令；新会话在同一电脑、同一 JINNANGXIA_CONFIG_DIR 下执行它，重新验证原 endpoint、租户、身份、工作区和固定引用。`--resume` 与 `--file/--include-contracts` 互斥，合同选项沿用原回执。恢复 READY 仅表示元数据就绪，不代表已执行 Provider；继续原作者任务。跨电脑请重新提交原引用计划，不复制凭据。已有 Flow 的再次任务先按名称查找并核对合同，直接运行已发布资源，不重新生成。
