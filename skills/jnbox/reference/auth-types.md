# Reference: AuthConfig 鉴权类型

## 目录

- [结构](#结构)
- [SIGNATURE](#signature)
- [OAuth](#oauth)
- [账号检查](#账号检查)

新保存只允许 canonical 类型：`NO_AUTH`、`BASIC`、`TOKEN`、`OAUTH`、`SIGNATURE`。`BEARER` 和 `API_SECRET` 只能作为高层输入别名，服务端编译后必须归一为 TOKEN 或 SIGNATURE。

| canonical type | 典型用途 | 必需能力 |
|---|---|---|
| `NO_AUTH` | 无鉴权 API | 保留 `steps: {}`；无需 fields/applyAuth |
| `BASIC` | HTTP Basic | 必须声明 required `username:string` 与 required secret `password:password` fields；建议 validate |
| `TOKEN`（UI：固定 Token） | 固定 API Key/Bearer，或 client_credentials/账号换 token | fields；必要时 fetchToken/capture/detectExpiry；applyAuth |
| `OAUTH` | OAuth 2.0 session/browser | authorize/fetchToken/applyAuth/refreshToken/detectExpiry/autoRefresh |
| `SIGNATURE` | HMAC、Aliyun RPC 等请求签名 | fields、显式 applyAuth、phase、vars、simulate fixture |

## 结构

免鉴权配置的最小结构是 `{ "type": "NO_AUTH", "steps": {} }`。无需执行鉴权步骤，不等于可以省略合同必填的 `steps` 容器。

账号详情返回脱敏 `content`、`configuredSecrets` 和不透明 `revision`。更新命令读取 revision 后提交 `expectedRevision`；密钥通过 `secretUpdates` 显式替换或清除，未提交字段保持原值，不以星号猜测意图。

```bash
jnbox auth update acct_xxx --field app_secret=NEW_SECRET
jnbox auth update acct_xxx --clear-secret optional_secret
```

`ACCOUNT_REVISION_CONFLICT` 表示账号在读取/校验期间变化，应重新读取并确认更新内容，不能盲目重试旧提交。更新凭据不自动启用被禁用的账号，启用需显式执行 `auth enable`。

默认账号按 tenant/workspace/connector 唯一绑定。新增账号不自动成为默认账号；非 OAuth 创建可显式使用 `--default`，其他场景使用 `auth set-default`。禁用、删除默认账号或移动连接器后不会自动选取替补账号，需显式设置新的默认账号。已绑定 accountId 的 Flow 不随默认账号切换而更换身份。

```yaml
type: TOKEN
fields:
  - {dataId: app_id, title: App ID, type: string, required: true}
  - {dataId: app_secret, title: App Secret, type: password, required: true, secret: true}
steps:
  fetchToken:
    method: POST
    url: {value: https://api.example.com/token}
    body:
      app_id: {source: authField, path: app_id}
      app_secret: {source: authField, path: app_secret}
    capture:
      Authorization:
        compose: Bearer ${token}
        vars:
          token: {source: tokenResponse, path: $.Body.access_token}
  applyAuth:
    headers:
      Authorization: {source: storedCredential, path: Authorization}
  detectExpiry:
    when:
      all:
        - left: {source: lastResponse, path: $.statusCode}
          op: EQ
          right: 401
        - left: {source: lastResponse, path: $.Body.error}
          op: EQ
          right: token_expired
```

硬规则：

- `fetchToken.capture` 只读 `tokenResponse`；`refreshToken.capture` 只读 `refreshResponse`。
- `fields` 与 `customFields` 的 `dataId` 全局唯一，不能重名。
- `applyAuth` 只读 `storedCredential/authField` 等稳定来源，不直接依赖一次性 tokenResponse。
- 有 fetchToken 时必须配置 detectExpiry，或在文档确无失效信号时显式 `disableExpiryDetection: true`。
- 非 draft 配置只要有 fetchToken 就必须提供 `steps.validate`；validate URL 必须是完整固定 HTTP(S) URL。
- refreshToken 存在时不能禁用 expiry detection。
- TOKEN 只在显式声明 `refreshTokenUrl` 时使用 `steps.refreshToken`；否则过期后重新执行不依赖 OAuth callback 的 `steps.fetchToken`。
- `steps.detectExpiry.when` 必须且只能声明 `any` 或 `all` 一组，条件算子只允许 `EQ/NE/CONTAINS`；`CONTAINS` 两侧必须为字符串。
- password、client_secret、token、Authorization、Cookie、签名 secret 必须脱敏。
- validate URL 必须是完整固定 HTTP(S) URL，不能使用旧 `apiPrefix/domain` 变量。

## SIGNATURE

先读取服务端函数目录和模板：

```bash
jnbox expression functions --biz auth --format json
jnbox auth signature-template --format json
```

表达式变量必须在同一个 binding 的 `vars` 中声明；请求信息从 `currentRequest` 读取。timestamp/nonce 分别来自 Auth 请求级事实 `system.requestTimestampMillis` 和 `system.requestNonce`；写入请求后，签名字段从 `param.Headers` 或 `param.Query` 读取最终发送值。签名字段使用 `phase: signature`。Auth 不支持 Flow `ref()`，也不公开 `NOW()/UUID()`。

- 时间表达式：`TO_UNIX_SECONDS(FROM_TIMESTAMP_MILLIS(requestTimestampMillis))`，其中变量绑定 `{source: system, path: $.requestTimestampMillis}`
- nonce 绑定：`{source: system, path: $.requestNonce}`

- hex HMAC-SHA256：`HMAC_SHA256(secret, text)`
- raw digest base64：`HMAC_SHA256(secret, text, "base64")`
- `BASE64_ENCODE(HMAC_SHA256(...))` 是编码 hex 字符串，只在文档明确要求时使用。

调试顺序：

```bash
jnbox auth lint -F auth.yaml --strict --format json
jnbox auth explain -F auth.yaml --strict --format json
jnbox auth simulate -F auth.yaml --field client_id=x --field client_secret=y \
  --request-method GET --request-url https://api.example.com/resource --strict --format json
```

## OAuth

OAuth 授权码只走 `jnbox auth add` 的服务端 session/browser 流。不要手工注入 token，不调用隐藏的 `auth oauth-*` 迁移命令。

标准授权码配置可用 `jnbox contract render auth.oauth.authorization-code.v1` 渲染，再把结果放入 `ConnectorPackage.spec.auth`。该步骤生成 OAuth 定义，后续获得的 Access Token 由配置内的 `capture` 和 `applyAuth` 管理。服务端模板缺少 Provider 对应协议时，应报告缺口，保留用户要求的 OAuth。

Schema v1 AuthConfig 的标准 OAuth 使用 Authorization Code + PKCE S256：`response_type/code_challenge/code_challenge_method` 等授权参数固定放 `steps.authorize.query`，`grant_type/code/code_verifier` 固定放 `steps.fetchToken.body`，同名参数不能跨位置重复。`code_challenge` 读 `oauthEnv.codeChallenge`，`code_verifier` 读 `oauthEnv.codeVerifier`。password/implicit grant 直接拒绝；client_credentials 使用 canonical `TOKEN + steps.fetchToken`。

巨量飞鱼使用固定模板 `auth.oauth.oceanengine.v1`，由同一个浏览器会话处理 `auth_code` 回调、换令牌和刷新。先在巨量引擎应用中登记 jnbox 服务的 OAuth 回调地址，使用连接器 OAuth 配置页展示的完整 HTTPS URL。创建账号时使用 `app_id` 和 `app_secret`，若需要限定申请范围，则以 JSON 数组填写 `scope`。空 `scope` 会申请应用当前具备的全部权限点。

Token 端点的客户端认证默认 `client_secret_basic`（Authorization Basic）；只有 provider 文档明确要求时才改为 `client_secret_post` 或 `none`。

```bash
jnbox auth fields <connectorId> --format json
jnbox auth add --connector <connectorId> --name integration-test \
  --field client_id=<id> --field client_secret=<secret>

```

`auth add` 只输出 `sessionId` 并轮询 session；provider authorize URL/state 仅传给本机系统浏览器，authorization code 与 PKCE verifier 不进入 CLI。当前不支持 `--no-open` 手动 URL 模式；该参数会返回稳定的结构化安全错误。授权完成后必须确认账号 ready，再用于 Flow 的 `endpoint.accountId`。

## 账号检查

```bash
jnbox auth fields <connectorId> --format json
jnbox auth add --connector <connectorId> --name integration-test --field key=value
jnbox auth list --connector <connectorId> --format json
jnbox auth show <accountId> --format json
```

不要直接查询数据库判断账号类型或状态；以服务端接口和 jnbox 输出为准。
