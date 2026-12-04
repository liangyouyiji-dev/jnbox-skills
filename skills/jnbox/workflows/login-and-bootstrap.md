# Workflow: 登录、身份、环境与工作区

已有可用身份且目标未变时直接执行任务，不重复登录。用户要求先检查身份或实际收到认证错误时，按下面的步骤处理。

## 先确认目标

```bash
jnbox config get endpoint --format raw
jnbox whoami --format json
jnbox workspace current --format json
```

公开发行版连接 https://liangyouyiji.com。连接错误时可用 status 查看 server.up、serverIdentity.authenticated 和 localCredential。whoami 成功时返回服务端 userId 和 tenantId。

使用 `jnbox workspace list --format json` 获取可访问的工作区。临时选择用 `--workspace-id <workspaceId>`，持久选择用 `jnbox workspace use <workspaceId>`。

## 需要登录时

在锦囊匣工作台右上角头像菜单选择「个人访问令牌（PAT）」创建令牌。[打开个人访问令牌页面](https://jnbox.liangyouyiji.com/profile/api-tokens)

有可用 PAT 时从 stdin 登录；密码登录必须显式给邮箱：

```bash
printf '%s' "$PAT" | jnbox login --pat-stdin

printf '%s' "$PASSWORD" | jnbox login --email <email> --password-stdin
```

两种方式选一种。不要让 Agent 在无 TTY 的子进程中启动交互式 login 并等待输入；人工终端可直接 jnbox login。不要要求用户把凭据写进聊天、作者文件或示例；使用当前环境已提供的凭据渠道，缺凭据时报告登录所需信息。

登录后执行一次 whoami，确认 tenantId/userId 与任务目标一致。`login` 是凭据写入命令，没有 `login status` 子命令。

## 排查分流

| 现象 | 下一步 |
|---|---|
| 连接失败 | 核对 endpoint；按项目实际启动方式或服务状态排查，不猜后端启动命令 |
| 401 / 未认证 | 检查当前身份与凭据来源，必要时重新登录 |
| 403 / 无资源权限 | 核对租户、工作区和资源权限；不靠重登或伪装来源绕过 |
| 工作区不可见 | workspace list 重新取得可访问 ID，不复用别的租户 ID |
| 合同锁不一致 | 核对 version/buildId 与服务端 contract status，升级或修正事实源 |

之后回到原始任务；仅登录/查询请求不创建业务资源。合同检查按作者任务需要加载，不把所有初始化命令当作每次调用的前置步骤。

## 独立登录态

多个 Agent 或验收任务需要分别登录时，给子进程设置 `JNBOX_CONFIG_DIR` 为专用绝对目录；相对路径会报错。所有后续命令（包括 logout）沿用同一目录，避免覆盖个人登录态。默认仍使用 ~/.jnbox。

该目录保存 config.yaml、credentials.yaml 和凭据锁；不隔离合同缓存、技能安装目录或服务端资源，也不改变 Agent 来源和权限。不要改 HOME 或来源变量实现隔离。独立目录从空配置开始，不复制旧 token 配置；登录凭据不存在时，旧配置中的 token 仍可能被用作身份来源。

登录后工作区默认选择 0；用 workspace list 获取可访问工作区，再逐条携带 --workspace-id。不要把新目录当作自动继承原登录态或原工作区。
