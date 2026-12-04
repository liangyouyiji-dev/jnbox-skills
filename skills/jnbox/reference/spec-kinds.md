# jnbox 资源合同

## Flow

Flow/Action 作者请求只使用固定的 `schemaVersion: v1`；`spec` 的 schemaId 由
Server Schema v1 contract lock 冻结：

```yaml
schemaVersion: v1
kind: Flow
mode: draft
metadata:
  name: example
  description: 示例流程
spec:
  timeZone: Asia/Shanghai
  graph:
    nodes:
      - id: node_start
        type: start
        name: 开始
        endpoint: {kind: sync}
        outputSchema:
          type: object
          properties: {}
          required: []
          additionalProperties: false
      - id: node_end
        type: end
        name: 结束
    edges:
      - id: edge_start_end
        from: node_start
        to: node_end
  bindings:
    byNodeId: {}
```

`spec.timeZone` 必填，可用 `jnbox time-zone list` 查看地区ID；固定偏移使用 `+08:00` 等规范形式。模板新建默认 Asia/Shanghai，已有文件缺值必须修正后提交。Cron和日期表达式使用当前Flow版本的时区，子Flow使用自身版本；定时节点config不再填写timezone。独立试算使用 `jnbox expression evaluate --time-zone America/New_York`，该参数不能与 `--auth` 同用，也不是运行时覆盖Flow配置的开关。

以上仅为无业务出参的最小骨架。要求返回特定结果时，为 End 显式声明 `outputSchema` 并在 `bindings.byNodeId` 中绑定出参；End 的绑定目标由 `outputSchema` 校验，不是 `inputSchema`。直接返回 HTTP Body 的写法见[构建 Flow](../workflows/build-flow.md)。

Schema v1 Flow 不承载 `executionPolicy` 和 `layout`。Action 不声明安全语义，创建和发布后默认可用；
AI Agent 是否可用只由 `agentCallable` 控制。布局来自读取期 overlay；Flow 作者文件携带
`executionPolicy/layout` 会被严格拒绝。

节点类型只允许 `start/call/delay/end/route/loop/tryCatch/parallel`。`start` 必须显式使用 `endpoint.kind=sync|trigger`，并始终携带明确的 `outputSchema` 作为流程入参事实源；无入参时也必须写关闭的空对象 Schema，禁止省略或写 `{}`。`call` 必须显式使用 `endpoint.kind=action|flow`。同步 Flow 根图必须且只能有一个 `end`；它是唯一流程出参节点和根图唯一结构终点。Route 等所有根图分支必须在它之前汇聚，不能在各分支分别生成 End。复合节点嵌套图里的局部 End 不计入该数量。所有目录引用都固定版本：

```yaml
endpoint: {kind: sync}
endpoint: {kind: action, connectorId: conn_x, actionId: act_x, version: v1}
endpoint: {kind: trigger, connectorId: conn_x, triggerId: trig_x, version: v1, subscribeMode: WEBHOOK}
endpoint: {kind: flow, flowId: flow_x, version: v1}
```

动作、触发器和子流程的 `endpoint.version` 要照抄目录详情或 `jnbox catalog resolve` 返回的固定发布版本，例如 `v1`。编辑已有流程时保留原引用，只有明确升级该依赖时才更换。Flow Schema 将这个字段定义为非空字符串，资源是否真实存在仍由目录和服务端校验。请使用目录确认的版本，不要用 `latest`、`draft`、`1`、`V1` 或 `v01` 猜测版本。目录返回的展示字段不能复制进 Endpoint。动作扩展设置只能放节点 `config`，并严格匹配目录 `configSchema`。

普通固定 Action 的 `schemaSource=action` 由 CLI 从已验证版本装配 Call 的输入输出 Schema，作者优先不重复抄写；`schemaSource=node` 仍要求节点作者 Schema。账号绑定与两种 Schema 归属的完整规则见[构建 Flow](../workflows/build-flow.md#call-的合同归属)。

BindingRule 没有外壳：

```yaml
bindings:
  byNodeId:
    node_send:
      - target: $.Body.name
        source: {kind: reference, path: $.nodes.node_start.output.name}
      - target: $.Body.title
        source:
          kind: template
          parts:
            - {kind: literal, value: "用户："}
            - {kind: reference, path: $.nodes.node_start.output.name}
      - target: $.Body.score
        source: {kind: expression, formula: 'MAX(ref("$.nodes.node_start.output.score"), 0)'}
```

`literal` 保留 Object/Array JSON 结构；不要 stringify。路径只允许：

- `$.nodes.<nodeId>.output.*`
- `$.context.<compositeId>.item|index|error`
- `$.env.*`
- `$.system.*`

Flow 的入口数据统一引用 `$.nodes.<startNodeId>.output.*`。`$.input.*` 是内部运行时
兼容路径，不属于 Studio 可编辑的作者合同，jnbox 写入前会直接拒绝。

Route 条件写在 Edge 的 `when.formula`；默认边写 `default: true` 且不能带 `when`。Route 的每条出边必须显式设置唯一整数 `priority`，运行时按 priority 从小到大采用第一条命中边。普通节点最多一条出边。

公式中的流程变量必须通过 `ref("canonical-path")` 读取，不能直接写 `$.nodes...` 参与运算；这与 Binding 的 `source.kind=reference` / `path` 是两种不同表示。Route 示例及定向校验见[构建 Flow：Route 与出参表达式](../workflows/build-flow.md#route-与出参表达式)。

Webhook 签名密钥属于 webhook identity 存储，不属于 Flow DSL。`start(kind=trigger).config` 只能声明 `signSwitch` 等非敏感配置，严禁写入 `signSecret`；密钥创建和轮换必须走 webhook identity API。

### Value Schema

规范 ValueSchema 的 `type` 是单一字符串。允许 null 的字符串字段写 `{ "type": "string", "nullable": true }`，不写 `type: ["string", "null"]` 或 `type: "null"`；`nullable` 必须是布尔值，不能是字符串。父对象的 `required` 控制字段是否必须出现，`nullable` 控制出现时能否为 null，两者互不替代；`enum` 等约束仍生效。HTTP 整体分组根和 Query/Path/Headers 容器不允许 null，Body 及业务字段按文档声明。

Flow 与 Action 中每个 `type: object` 都必须同时声明 `properties` 和 `additionalProperties`。固定字段对象写
`additionalProperties: false`；动态键对象把 `additionalProperties` 写成动态字段的明确值 schema，禁止写
`true`。该规则递归适用于 `properties`、`items` 和 `additionalProperties` 内的所有 object schema。

```yaml
# 固定对象
schema:
  type: object
  properties:
    id: {type: string}
  additionalProperties: false

# 动态键，值为固定类型
schema:
  type: object
  properties: {}
  additionalProperties: {type: string}

# 动态键，值为任意 JSON
schema:
  type: object
  properties: {}
  additionalProperties:
    type: json
    description: 动态字段值的业务含义
    x-sunmao-dynamic-json: true
```

只有结构或值类型在设计期确实不可知时才使用 `type: json`。输出动态 JSON 必须提供非空
`description`，并且 outputSchema 根节点不能是 `type: json`。如果事实源未说明对象是否开放，
或未说明动态字段值类型，不得猜测 `true`、空 schema 或 `json`，必须停止并报告缺失事实。

Parallel 固定 2–8 个分支、并发上限 8；禁止嵌套 Parallel、Loop 内 Parallel，以及 Parallel 分支内的 Delay 和 TryCatch finally。

jnbox 的 Flow 作者能力必须保持在 Studio 可编辑子集内。`collect`、`collectItemSchema` 和复合节点
`outputs/outputSchema` 不属于当前 Studio 作者子集；
jnbox 的 `flow apply`、Package 和复制入口必须拒绝这些隐藏结构。不要为了聚合内层循环结果而生成
`collect`（例如把内层 `results` 写到外层 `$.employees`）。

## Action 示例

独立 Action 的外壳由 `authoring-envelope` 定义：顶层写 `schemaVersion: v1`、`kind: Action`、`mode: draft|publish`、`metadata`、`spec`。连接器归属写在 **`metadata.connectorId`**，名称/说明写在 `metadata.name/description`；HTTP 设置写在 `spec`。不要写 `spec.connectorId`，也不要把整个外壳再放进 `spec`。
`contract schema action` 只描述内层 `spec`，没有 `metadata` 不表示外壳字段不存在；需要核对外壳时读取 `contract schema authoring-envelope`。优先渲染下列模板，保留它返回的完整外壳。

正式 Action 的 `inputSchema` / `outputSchema` 都是完整 HTTP 分组，而不是原始请求体/响应体：
入参根仅允许 `Body/Query/Path/Headers`，出参根显式声明 `Body`，可带 `Headers/statusCode`。
根节点为封闭 object；数组响应放在 `outputSchema.properties.Body`，不能把出参根改成 array。
省略派生的 `inputSchemaMapping/outputSchemaMapping`；非空投影必须与规范 Schema 一致，不能用它覆盖分组。

先读 `contract templates`，按场景选择并 `contract render`：

- `action.http.no-auth.v1`：免鉴权、无参数 GET。
- `action.http.query.v1`：GET Query 参数。
- `action.http.path.v1`：URL 路径参数。
- `action.http.required.v1`：POST 等请求体输入。
- `action.http.messages.v1`：结构化模型消息数组；模型标识须来自提供方文档。

模板是有类型的起点，不代表任意 Provider 都使用相同字段。需要发布或交付可调用动作时，将模板顶层 `mode` 明确设为 `publish`；只要求草稿时保留 `draft`。`action apply` 不会把 draft 自动升级为发布版本，也没有额外的 `action publish` 命令。依据 API 文档调整后，按任务要求执行 dry-run、发布与实跑。
`spec.endpoint.url` 使用文档给出的完整 Provider URL；只有已确认连接器配置了 `baseUrl` 时才使用相对路径。`connector get` 的 `extension` 是 JSON 字符串，基础地址位于其中的 `baseUrl`；文档中的 API origin 不代表连接器已保存相同配置，不确定时先读取该事实，不能猜前缀或地址。相对路径拼接保留基础地址的路径前缀及 `{pathParam}` 占位符。
URL 路径占位符保留字面 `{itemId}`，并与 `inputSchema.properties.Path.properties.itemId` 对应；不要预先把花括号变成 `%7B/%7D`。运行时负责对实际参数值编码；原本就是编码字面量的 URL 不改成占位符。

`action-example/v1` 的 `input` 只保存与固定动作 `inputSchema` 一致的静态业务 JSON。禁止 BindingRule、ValueSource、模板和表达式；HTTP 仍保留 `Body/Query/Headers/Path` 分组。
无参数示例使用实际输入 Schema 允许的空对象 `{}`；只有 Schema 声明了 Query 分组时才可写 `{ "Query": {} }`。不要凭空添加分组或业务参数。示例 `id` 可省略，由服务端生成；若填写则遵守当前 Schema 的 `ex_` 前缀及长度约束，不使用 `ex1` 这类无效 ID。

`Schema v1 Action` 只允许创建 HTTP Action，作者文档不携带 `apiType`。Dubbo、FaaS、包装 Action 和
`built_in` 不属于当前作者产品面；`built_in` 仅由平台维护。`action apply`
发布或保存草稿只由作者文档的 `mode=publish|draft` 决定，不使用第二个 CLI 开关覆盖。
每次保存都以 Server Schema v1 lock 的 `Action` 资源 Schema 为写合同，并通过 authoring
detail 重新打开校验；发布后按 `ActionCall` Schema 校验固定资源版本和 provider tenant。
Index、lock、资源 SHA 或 semantic fingerprint 任一不一致时，jnbox 必须停止写入。

可编辑字段必须一等建模，不能塞进 `attribute` 猜测透传：

- HTTP：`endpoint.method/url`、`contentType/authType`、`successStatusCodes`、输入输出 schema。
- 模型映射：`enableInputMapping/enableOutputMapping`、对应 mapping config、`outputFaasRule`。
- `spec.examplePresentationMode=FIXED_SCHEMA` 是动作级设置，与 `spec.examples` 同级。
- `spec.examples[]` 仅允许 `id/name/description/input`，其中 `name/input` 必填；不写 `output` 或 `examplePresentationMode`。响应形状写在 `spec.outputSchema`。

Action 作者文档不得携带 `username/password/apiSecret/auth/domain/content/attribute/executionPolicy/apiType`。
连接器凭据只能通过 Schema v1 AuthConfig 与账号管理，Action 仅声明非敏感 `authType` 语义。Action 创建和发布后
默认可用。AI Agent 是否可用只由平台资源策略 `agentCallable` 控制；该字段不属于 Action 或 ActionCall Schema。

未知 Action 字段直接拒绝。所有 Action 只走 `/authoring/resources:apply`，Server 与 Package
复用同一个 Action 作者编译器，不再维护 CLI 专用写入或 DAG 合成器。

## Package

`kind: FlowPackage` 的 `flows[]` 只接受 Schema v1 Flow，并锁定所有 Action、Trigger 和子流程资源版本。ConnectorPackage、FlowPackage 与 CanonicalPackage 不设独立版本，结构由 Schema v1 contract lock 冻结；写入前必须校验锁 SHA、资源 SHA 和语义指纹。

## Solution

`kind: Solution` 是 Schema v1 的一等资源，Schema ID 为 `solution`。作者文档顶层只写
`kind/metadata/spec`；`spec.packageManifest` 仅声明 Connector 分发，不携带
`apiVersion/kind`。`solution check` 与 `solution publish` 必须先下载并校验 Schema v1 contract lock，
再用其中的 Solution Schema 校验最终打包请求；未知字段、旧 `solution/v1` 标识和非规范
非 Schema v1 Flow 快照全部拒绝。
