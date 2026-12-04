# Workflow: 发布、安装和维护 Solution

Solution 是可安装的 Flow 集合。发布者提交当前租户真实 Flow 的快照；安装者先创建安装记录，再绑定本租户已有账号、表和环境变量并克隆 Flow。不要使用已移除的 `blueprint` 命令。

如果 Solution 依赖新接入的 OpenAPI 连接器，先完整执行 [onboard-connector-from-doc.md](onboard-connector-from-doc.md) 的 `package compile/lint/dry-run/apply/verify` 链路，再验证并发布 Flow。Solution 发布不会替代连接器接入。

## 0. 发现当前命令契约

```bash
jnbox status
jnbox whoami
jnbox command-manifest --format json --jq '[.commands[] | select(.path | startswith("solution"))]'
jnbox solution --help
```

执行前根据 manifest 的 `risk`、`sideEffects`、`inputShape` 和 `deprecated/replacement` 决定是否需要 dry-run 或显式风险确认。不要凭旧文档补参数。

jnbox 没有 `--tenant` 或 `--user` 切租户能力。跨租户操作必须分别使用对应租户的登录态或 PAT，并在发布者侧、安装者侧各执行一次 `jnbox whoami` 核对租户身份；没有目标租户凭据时停止，不得复用源租户身份或资源 ID。

## 1. 发布者：准备并检查 Flow

只引用当前租户真实存在的 Flow ID。逐个读取并验证，不能把名称或历史示例 ID 当作 Flow ID：

```bash
jnbox flow list --format json
jnbox flow get <flowId> --format json
jnbox flow preflight <flowId> --strict --format json
```

`preflight` 默认校验 schema/catalog 并真实执行节点测试、整流 debug。它不扣正式运行 FlowPoint，也不写正式运行历史，但外部动作仍可能写入或删除数据；执行前使用代表性输入和已授权目标。只要求方案结构检查时不自动运行它；运行未验收不能报告可用。Flow 需要输入时增加 --input @input.json。

最小 Solution spec：

```yaml
kind: Solution
metadata:
  name: customer-ops
  description: 客户运营自动化方案
  tags: [customer-ops]
spec:
  version: 1.0.0
  flowIds:
    - <flowId>
  category: customer-ops
```

- `flowIds` 至少一个；第一个默认成为安装后的入口 Flow。
- `scope` 只能是 `public`，省略时由 CLI 补齐。
- `executionPolicy` 只能是 `runAsInstaller`，省略时由 CLI 补齐。
- 公开方案依赖私有连接器时，必须在 `spec.packageManifest.connectors` 声明分发方式，否则发布报
  `public solution depends on private connector ...; declare distribution=solution_grant or packaged`：

  ```yaml
  spec:
    packageManifest:
      connectors:
        - connectorId: conn_xxx
          distribution: solution_grant   # 或 packaged
  ```

  `Solution` 的版本由 `Schema v1` 冻结；`packageManifest` 内禁止再写
  `apiVersion` 或 `kind`。也不要写在 `spec.connectors`、`spec.dependencies` 等未知位置。
- 首次发布不写 `solutionId`；后续版本复用服务端返回的 `solutionId`。
- `solution.md` 和 `SOLUTION.md` 都是公开发布必需说明，各至少 80 个 Unicode 字符；`SOLUTION.md` 正文必须明确入口并包含英文单词 `Flow`，纯中文“入口流程”不能通过当前 CLI 校验。

按“检查 → 编译预览 → 发布”执行：

```bash
jnbox solution check -F ./solution.yaml --readme-file ./solution.md --instruction-file ./SOLUTION.md --strict --format json
jnbox solution publish -F ./solution.yaml --readme-file ./solution.md --instruction-file ./SOLUTION.md --dry-run --strict --format json
jnbox solution publish -F ./solution.yaml --readme-file ./solution.md --instruction-file ./SOLUTION.md --strict --format json
```

`check`、dry-run 和 publish 都会先校验 Schema v1 contract lock，并用其中的 `Solution`
Schema 校验编译结果。失败时修复 Flow、依赖声明或说明文件，不要绕过检查发布。发布会按
`flowIds` 拉取内容生成快照，不要手写 `flowBundle`。

`publish` 成功表示提交审核：保存返回的 solutionId/version，检查 status/reviewStatus。`pending_review` 只能报告“已提交审核”；公开安装要求 Solution 及目标版本均为 `published`。审核由 Ops Server / Admin Console 完成，不能通过租户 CLI 自审，也不能用数据库改状态跳过审核。

## 2. 安装者：解析依赖并初始化

先读取 Solution 和目标版本详情；确认两者均为 `published`，再读取安装要求并创建安装记录：

```bash
jnbox solution get <solutionId> --format json
jnbox solution get <solutionId> --version <version> --format json
jnbox solution requirements <solutionId> --version <version> --format json
jnbox solution install <solutionId> --version <version> --idempotency-key <installKey> --format json
```

`requirements` 成功只证明依赖信息可读取，不代表已通过审核或可安装。待审核/驳回时保留该阶段，等待审核结果，不循环调用 install。

从 `requirements` 读取真实的 connector/account/table/store/env key，映射到本租户已有资源。不要猜 binding key，也不要复用发布租户的资源 ID。然后用 install 返回的 `installationId` 初始化：

```bash
jnbox solution init <installationId> --bindings-file ./bindings.json --idempotency-key <initKey> --format json
jnbox solution flows <installationId> --format json
jnbox solution smoke-test <installationId> --strict --format json
```

`bindings.json` 是 `{ "account.key": "resourceId", "table.key": "resourceId", "env.key": "resourceId" }`。installKey/initKey 对应两个不同操作；只在恢复同一操作时保留该操作原 key。绑定值是计划要求的资源 ID，不把环境值当环境资源 ID。缺少依赖时停止并补齐事实源；不要绑定默认账号或空值兜底。

只有用户要求实际调试且接受消耗 FlowPoint 时才运行入口 Flow：

```bash
jnbox solution run <installationId> --input @input.json --format json
jnbox solution runs <installationId> --format json
```

发布方查看分润时使用只读命令：

```bash
jnbox solution commission-policy <solutionId> --format json
jnbox solution commission <solutionId> --since-days 30 --format json
```

分润比例修改和公开方案审核属于平台运营权限，继续由独立 Ops Server / Admin Console 执行；
租户 jnbox 不提供自审或修改比例能力。`solution list --mine` 可查看当前租户的待审核、已通过和驳回发布记录。

## 3. 升级、停用和回滚

升级前检查目标版本要求与当前实例，升级后再次 smoke-test：

```bash
jnbox solution requirements <solutionId> --version <targetVersion> --format json
jnbox solution smoke-test <installationId> --strict --format json
jnbox solution upgrade <installationId> --target-version <targetVersion> --format json
jnbox solution smoke-test <installationId> --strict --format json
```

升级失败先保留诊断输出。需要回退时明确它只回退版本和 Flow 映射，不回滚业务数据，再执行风险确认：

```bash
jnbox solution rollback <installationId> --confirm-risk-token <installationId> --format json
jnbox solution smoke-test <installationId> --strict --format json
```

停用不会删除 Flow；重新启用会先做 smoke-test：

```bash
jnbox solution disable <installationId> --format json
jnbox solution enable <installationId> --format json
```

## 4. 边界

- Solution 负责分发和安装，不替代 Connector Package 或 Flow authoring。
- Connector/OpenAPI 接入走 `package compile/lint/dry-run/apply/verify`。
- Flow 修改走 `flow get/export/apply/test-node/preflight/publish`。
- 只读查询优先 `solution list/get/installations/show-installation/flows/runs/stats/quota`。
- `publish/install/init/upgrade/disable/enable/offline/rollback` 都会写服务端；按 manifest 风险执行。
