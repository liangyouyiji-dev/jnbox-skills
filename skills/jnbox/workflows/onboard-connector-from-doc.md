# Workflow: 从 API 文档接入新连接器 ★

目标是把文档事实整理为Schema v1 的 `ConnectorPackage`，再走固定流水线：

```text
parse -> compile -> lint -> dry-run -> apply -> verify
```

jnbox 是编排器，lianjie-server 是 Package/Auth/Action/Flow canonical 编译事实源。只生成统一作者 envelope，不生成旧多 Kind 目录，也不使用已经删除的生成/迁移入口。

## 1. 检查服务与合同

```bash
jnbox status
jnbox whoami --format json
jnbox contract status --format json
jnbox contract guidance --format json
jnbox contract schema connector-package --format json
jnbox contract templates --format json
```

contract 不支持或 strict 拉取失败就停止，不退回本地复杂编译。

## 2. 从文档提取事实

用户给 URL、Markdown 或 OpenAPI 时，由 Agent 阅读原始文档并生成 Package。URL 抓取和 OpenAPI 语义理解不属于 jnbox 命令。

按服务端创作指导填写名称和描述：连接器说明实际接入范围；动作名称使用“行为 + 对象 + 必要限定”，描述说明输入、行为、结果及限制。可加入有文档依据的“适用于……”场景，不堆砌同义词或夸大能力。compile/lint 返回的 `DISCOVERABILITY_*` 是非阻断建议；结合文档确认后改进原资源，不因建议创建重复动作。只写当前 Schema 允许的字段，不自行添加搜索别名或给事件生成不支持的写入包。

读取前必须做文档源预检：

1. 先确认专用文档源/企业文档连接器是否已认证；未认证时不得发起正文搜索并等待超时。
2. 对公开开放平台文档，专用源未认证或返回 `not_authenticated` 时立即回退到同一厂商的公开官方 URL。
3. 公开官方页面不可读时停止并报告缺少的文档事实；不得用博客、搜索摘要或第三方转载补鉴权、URL、字段和成功码。
4. 记录实际使用的 source URL、访问方式（专用源/公开官方页）以及回退原因，写入 `metadata.source` 和验收报告。
5. 页面需要登录且不存在公开官方替代源时，状态只能是 `SOURCE_AUTH_REQUIRED`，不能继续生成或 apply Package。

Package 至少包含：

```yaml
kind: ConnectorPackage
metadata:
  name: my-api
  description: 来自原始文档的描述
  source: {type: openapi, uri: ./openapi.yaml}
spec:
  connector:
    name: my-api
    baseUrl: https://api.example.com
  actions: []
```

完整字段只参考Schema v1 contract lock 发布的 `connector-package` schema。

硬规则：

- 文档没有的 method、URL、字段、成功码、鉴权规则不能猜。
- HTTP action 必须有文档给出的 `successStatusCodes`；业务 `successRule` 不替代 HTTP 状态码。
- `$ref/$defs/definitions` 必须展开或报告不支持，不能原样落库。
- 所有 `type: object` 都必须显式写 `properties` 和 `additionalProperties`：固定字段对象写 `false`；动态键对象写明确的值 schema；禁止 `additionalProperties: true`。OpenAPI 的 `additionalProperties: true` 或空 schema 不能原样复制，只有官方文档明确其值为任意 JSON 时才转换为带业务 `description` 的 `type: json` + `x-sunmao-dynamic-json: true`；动态值类型不明时报告不支持。
- Auth 新写入只允许 Schema v1 contract lock 中的 canonical `type` 与 `steps.*`，不得填写独立版本字段。
- TOKEN/OAUTH 的 token 先 capture 到 `storedCredential`，`applyAuth` 只读 `storedCredential`。
- SIGNATURE 按文档区分 stringToSign、HMAC mode 和编码；先用 `auth signature-template` 获取骨架。
- action 中不得重复写 AuthConfig 已负责注入的 token/signature Header、Query、Body 或 Path。
- `ConnectorPackage` 和 `CanonicalPackage` 均为封闭合同；Package 结构由 `Schema v1` 统一冻结，未知字段（例如
  `tokenUrll`、`headres`）必须直接修正，不能依赖编译器忽略。Action path 的 `{name}` 与
  `request.pathParams.name` 必须一一对应。
- 不在 Package 中定义 Trigger。当前 jnbox 只允许从 catalog 发现并在 Flow 中引用已有 trigger。
- 不使用 Code/通用 HTTP 兜底已有官方动作。

大型平台只选 3–8 个高频动作做最小闭环；文件/multipart、特殊签名或缺响应 schema 的接口无法建模时明确标为 unsupported，不生成假动作。

### 访问凭证的获取和续期

从官方文档确认账号需要提供的原始凭据、访问令牌的签发方式、有效期、续取方式和明确的失效信号。业务请求示例里的 Access Token 是签发结果；文档定义了应用换取或用户授权时，用发布合同建模完整流程。厂商规定的固定 API Key、邮件应用授权码等可按固定凭据保存。

对 OAuth 2.0 客户端凭证，将厂商规定的 ID 和密钥作为账号字段，用 `TOKEN` 的 `steps.fetchToken` 生成访问令牌。按文档配置 `steps.refreshToken` 或同一换取接口重签，并在静态验收单记录签发与续期的来源。引入官方目录前核对真实表单和固定动作的鉴权绑定。若厂商要求回调、网关发现或专用签名而平台尚无支持，将缺口登记为作者配置待完成。

### OAuth 授权码

如果官方文档要求浏览器授权、回调授权码和换取令牌，`spec.auth.type` 必须是 `OAUTH`。业务接口携带 Access Token 是授权后的请求步骤，不能据此改用 `TOKEN`。发起新的写入前，核对编译结果的 AuthConfig 类型及授权、换令牌、刷新步骤，应用后再用 `jnbox auth fields <connectorId> --format json` 核对实际鉴权类型。

对于使用 PKCE S256 的标准授权码协议，先读取并渲染 `auth.oauth.authorization-code.v1`。把生成的 canonical AuthConfig 放在 `ConnectorPackage.spec.auth`，根据官方文档核对 token 端点认证、刷新 URL、capture、失效信号和只读 validate。账号授权按 [OAuth](../reference/auth-types.md#oauth) 进行。

巨量飞鱼使用巨量引擎的 `app_id`、`secret`、`auth_code` 协议。用 `jnbox contract render auth.oauth.oceanengine.v1 --format json` 获取固定 OAuth 模板，再把结果原样放在 `spec.auth`。飞鱼动作由该模板注入 `Access-Token`。其他 Provider 须按已发布合同选择模板。若服务端缺少对应协议，报告具体缺口并停在 OAuth 配置阶段，不得改成静态 Token。

## 3. 编译、校验和计划

```bash
jnbox package compile -F ./my-api.package.yaml --strict --format json \
  --out /tmp/my-api.compiled.json

jnbox package lint -F ./my-api.package.yaml --strict --format json \
  --out /tmp/my-api.lint.json

jnbox package dry-run -F ./my-api.package.yaml --strict --format json \
  --out /tmp/my-api.plan.json
```

任一步非零都停止并按 stderr 的 `code/path/message/hint` 修 Package。不要修改 canonical 输出绕过源 Package 问题。

## 4. 应用

`package apply` 会写入服务端，必须绑定刚生成的 plan：

```bash
PLAN_ID=$(jq -er '.planId | select(type == "string" and length > 0)' /tmp/my-api.plan.json) || exit $?
jnbox package apply -F ./my-api.package.yaml --plan-id "$PLAN_ID" \
  --strict --format json --out /tmp/my-api.apply.json

CONNECTOR_ID=$(jq -er '.connectorId | select(type == "string" and length > 0)' /tmp/my-api.apply.json) || exit $?
```

`package dry-run/apply` 固定使用 `publish=true`：Action 会生成正式版本并发布连接器。需要分阶段编辑
draft 时使用独立的 Action 作者文档并设置 `mode: draft`；
更新已有连接器时加 `--connector-id "$CONNECTOR_ID"`。只要 Action 存在用户必填入参，`examples[]` 就必须至少包含一条 schema-valid、静态且可直接运行的输入；否则本地生成校验和服务端发布都会拒绝。示例值取自官方文档并去除凭据，路径/业务标识使用安全测试值，不得把 token、secret 等真实敏感值写入示例。examples 应显式写 `id`（`ex_` 前缀），未写时服务端按 name+input 生成确定性 id。

Connector Package 只创建 HTTP Action，作者文档不携带 `apiType`；Dubbo、FaaS、包装 Action
和 `built_in` 不属于当前作者产品面；
Agent 必须直接生成Schema v1 的 ConnectorPackage。

verify 的静态检查、simulate 或 round-trip 只要失败，就不能把连接器标为完成。真实外部 smoke 被明确跳过时只能报告为未验证，不能冒充通过。
apply 成功后的自动门禁会重新读取正式 Action call contract，并用 canonical Package 精确比对
Connector、AuthConfig 以及 Action 的 schema/examples；任一资源缺失或漂移都按 apply 失败处理。

## 5. 配置账号并执行严格 E2E 验收

```bash
jnbox auth fields "$CONNECTOR_ID" --format json
jnbox auth add --connector "$CONNECTOR_ID" --name integration-test --field key=value --format json
jnbox auth list --connector "$CONNECTOR_ID" --format json
jnbox catalog actions "$CONNECTOR_ID" --format json
jnbox catalog describe <actionId> --kind action --connector "$CONNECTOR_ID" --format json
jnbox package verify -F ./my-api.package.yaml --connector-id "$CONNECTOR_ID" \
  --against-live --require-published --strict --format json
```

上述命令按阶段执行，不整段盲跑：免鉴权连接器跳过账号创建；认证连接器先核对已保存账号。新建账号不自动成为默认账号，live verify 使用当前连接器的 ready 默认账号；新连接器的集成范围内可用 auth set-default 显式设置，复用已有连接器时不能为验收悄悄切换共享默认账号。

`--against-live --require-published --strict` 会逐个执行 Action 的第一个 example；没有 example 的
Action 使用遵守 `required/minimum/minLength/enum/minItems` 的最小输入模板。TOKEN/BASIC/OAUTH/SIGNATURE
连接器没有 ready 默认账号时稳定返回非零，状态为 `CREDENTIAL_REQUIRED`，不能跳过后继续交付。
任一 Action 的外部调用、鉴权或输入/输出 Schema 校验失败时，verify 非零退出并保留 action/runId/errorCode。
调用方必须确认 examples 指向隔离测试目标，因为该阶段会真实访问 Provider。

OAuth 授权码只走 `auth add` 的服务端 session/browser 流；CLI 只输出 `sessionId` 并轮询，provider URL/state 仅传给本机系统浏览器，Provider callback 在服务端完成 code exchange。当前不支持 `--no-open` 手动 URL 模式；不调用隐藏的 `auth oauth-*` 迁移命令，也不向 CLI 传 authorization code。

## 6. 完成口径

向用户报告：

- Schema v1、Package kind 和源文档。
- connectorId、actionId、正式版本和鉴权类型。
- compile/lint/dry-run/apply/verify 各阶段结果。
- 实际执行过的低风险 action fixture；没执行外部调用时明确写“未做外部 E2E”。
- 任何 `DISCOVERABLE_ONLY` / `UNSUPPORTED` 能力及缺失事实。

用户要求完整接入验收时，完成状态必须是 `E2E_VERIFIED`；`CREDENTIAL_REQUIRED/PUBLISHED/STATIC_VERIFIED` 不算该任务完成。用户仅要求生成 Package 或静态检查时到约定阶段交付，并写明尚未执行外部 E2E，不扩大任务。
不要报告历史示例 ID，不要把 catalog 能发现等同于可 strict apply。
