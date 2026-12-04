# ConnectorPackage 作者格式

Agent 必须直接生成 Schema v1 Package 文档，并以 Server 发布的 `connector-package`
Schema 为唯一字段事实源。

入参选择一种来源：完整分组 `inputSchema`，或文档导入字段 `request.body/query/pathParams/headers`；二者不能同时出现。
出参选择完整分组 `outputSchema`，或原始响应体 `response`；二者不能同时出现。导入 `response` 会显式包入 Body，
即使 Provider 的业务字段也叫 Body，也不要自行消掉这一层。数组响应同样放在 Body 内。
`inputSchemaMapping/outputSchemaMapping` 是编译器派生投影，不应作为第二份可编辑定义填写。
文档明确无入参时，不声明 `request.body/query/pathParams/headers`，或提供封闭的空根 `inputSchema`；示例输入为 `{}`。无请求体与显式空对象请求体不同，不为通过校验凭空补 `Body`。
规范 `inputSchema/outputSchema` 的 null 表达使用单一 `type` 与布尔 `nullable: true`，详见 [Value Schema](spec-kinds.md#value-schema)。原始文档在 `request` 分组或 `response` 中声明“一个基础类型加 null”的类型数组时，由导入适配器转换；不要把该数组原样复制到规范 Schema，也不要用 `json` 代替已知的 nullable 类型。

先读取 `jnbox contract guidance`，让连接器描述覆盖实际接入范围，动作名称只描述一个行为，描述说明输入、结果和限制。compile/lint 的 DISCOVERABILITY_* 使用既有 WARN/hint 诊断格式；独立资源保存的 discoverability.warnings 使用 WARNING/suggestion，两者均不阻断。建议按文档事实改进，不向 Schema 填入尚未支持的搜索字段。

固定校验链路：

```bash
jnbox contract sync --format json
jnbox package compile -F connector.package.yaml --strict --format json
jnbox package lint -F connector.package.yaml --strict --format json
jnbox package dry-run -F connector.package.yaml --strict --format json
jnbox package apply -F connector.package.yaml --plan-id <planId> --strict --format json
jnbox package verify -F connector.package.yaml --connector-id <connectorId> \
  --against-live --require-published --strict --format json
```

严格 live verify 会真实运行每个 Action 的首个 example；认证连接器必须先配置 ready 默认账号。
命令只有在所有 Action 都执行成功且输入/输出符合已发布 Schema 时才返回 `E2E_VERIFIED`。
`CREDENTIAL_REQUIRED` 必须非零退出，不能作为连接器完成状态。

## Object Schema 构造规则

不要使用标准 JSON Schema 的隐式默认值。每个 `type: object` 都必须显式写 `properties` 和
`additionalProperties`，并按动态键的值语义选择：

```json
{
  "type": "object",
  "properties": {"id": {"type": "string"}},
  "additionalProperties": false
}
```

固定字段对象写 `false`。允许任意字段名但所有值都是字符串时，写明确的值 schema：

```json
{
  "type": "object",
  "properties": {},
  "additionalProperties": {"type": "string"}
}
```

动态字段值本身是固定对象时，该值 schema 也必须封闭：

```json
{
  "type": "object",
  "properties": {},
  "additionalProperties": {
    "type": "object",
    "properties": {"id": {"type": "string"}},
    "additionalProperties": false
  }
}
```

只有文档明确表示动态字段值可以是任意 JSON 时，才使用运行时扩展类型：

```json
{
  "type": "object",
  "properties": {},
  "additionalProperties": {
    "type": "json",
    "description": "动态字段值的业务含义",
    "x-sunmao-dynamic-json": true
  }
}
```

`additionalProperties: true` 永远禁止。OpenAPI 中的 `additionalProperties: true` 或空 schema
不能原样复制；只有其语义确实是任意 JSON 且能从官方文档得到业务说明时，才转换为上述
`type: json` 值 schema。文档未说明是否允许动态键、动态值类型或业务含义时停止生成并报告缺失事实。

完整 Package 示例：

```json
{
  "kind": "ConnectorPackage",
  "metadata": {
    "name": "feishu-example",
    "description": "飞书只读用户查询示例"
  },
  "spec": {
    "connector": {
      "name": "feishu-example",
      "description": "飞书只读用户查询示例",
      "baseUrl": "https://open.feishu.cn"
    },
    "actions": [
      {
        "name": "get-user",
        "description": "读取用户",
        "request": {"method": "GET", "path": "/open-apis/contact/v3/users/{user_id}"},
        "response": {
          "type": "object",
          "properties": {
            "data": {
              "type": "object",
              "properties": {
                "userId": {"type": "string"},
                "name": {"type": "string"}
              },
              "additionalProperties": false
            }
          },
          "additionalProperties": false
        },
        "successStatusCodes": [200]
      }
    ]
  }
}
```

未知字段、无法从官方文档确认的鉴权语义、端点、成功码和响应 Schema 都必须报错，不能猜测。
