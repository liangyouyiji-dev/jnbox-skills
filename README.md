# 锦囊匣 Agent Skill

让 AI Agent 通过 `jnbox` 准备公众号草稿、汇总邮件和销售线索。在锦囊匣工作台核对结果，发布前由运营人员确认。

[免注册预览公众号草稿](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=jnbox_skills#draft-preview) · [CLI 安装及签名校验](https://liangyouyiji.com/help/jnbox-install)

## 安装技能

在支持从 GitHub 导入 Agent Skills 的客户端中导入：

```text
https://github.com/liangyouyiji-dev/jnbox-skills/tree/main/skills/jnbox
```

也可以运行下面的命令并选择你的 Agent。真实调用需要在相同运行环境安装 `jnbox`。已通过官方 CLI 安装并启用技能的客户端可直接使用。

```bash
npx skills add liangyouyiji-dev/jnbox-skills --skill jnbox
```

首次使用可以告诉 Agent：

> 先用 jnbox 查看有哪种微信公众号草稿动作，以及需要哪些账号权限。请给我一份可确认的计划，等我选定公众号和稿件，再准备草稿并回读结果。

支持 WorkBuddy 本地导入的 ZIP 和步骤见 [WorkBuddy 公众号草稿指南](https://liangyouyiji.com/help/workbuddy-wechat)。

## 版本来源

[`skills/jnbox`](skills/jnbox) 中的文件由 [签名发行 jnbox v7.0.5](https://github.com/liangyouyiji-dev/jnbox/releases/tag/v7.0.5) 的 `install-skill` 命令导出。启用后可用 `jnbox version` 核对本机 CLI 版本。
