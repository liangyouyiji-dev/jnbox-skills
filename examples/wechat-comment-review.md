# 公众号留言待审清单

让 Agent 阅读一批公众号留言和你确认过的活动资料，通过 jnbox 生成编辑待审清单。编辑可以逐条核对原留言、回复草案和材料依据，再决定回复、转人工或无需回复。

这个社区阅读室样例使用 6 条合成留言。在锦囊匣调试时，流程返回了 2 条待审回复、3 条待人工核实和 1 条无需回复建议。练习产生 0 条对外回复。

| 读者留言 | 待审结果 | 编辑核对的内容 |
| --- | --- | --- |
| 几点可以进来？ | 您好，阅读室周六上午 10 点开放。 | 活动资料明确周六 10:00 开放 |
| 我想带孩子来，需要预约吗？ | 您好，活动无需预约，当天到场登记即可。 | 活动资料注明到场登记 |
| 能不能帮我查一下上周的报名情况？ | 转人工 | 工作人员需要核对报名记录 |
| 谢谢，期待活动！ | 建议无需回复 | 一般致谢留言 |
| 这次还有停车券吗？ | 转人工 | 没有已确认的停车资料，待审清单里没有回复草案 |
| 我有一项现场安排要和工作人员确认。 | 转人工 | 编辑需要进一步核实 |

## 在自己的工作区跑一遍

[注册后打开「公众号留言待审清单」方案](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_dnDcRNuE0IwxeBtBdpvUKR)，已有账号可在注册页选择返回登录。安装并初始化 1.0.0，下载[合成留言输入文件](wechat-comment-review-sample.json)，再把它交给 Agent。

> 先通过 jnbox 核对当前工作区和刚安装的「公众号留言待审清单」入口。用样例检查输入与可用额度。我确认执行后运行一次，把原留言、资料依据、待审结果和对应运行记录带回来。试做无需绑定公众号，结果供编辑核对。

[查看两批合成留言的月报样例](wechat-comment-monthly-review.md)。

### 给 Agent 的试用任务

> 请根据我提供的已核对活动资料整理这批脱敏留言。每条拟回复列出支持它的资料编号。需要专人核实或资料缺失的留言转人工。请保留原留言，生成编辑待审清单，等我核对拟回复和依据。

[查看官网留言待审样例](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=comment_review#comment-review) · [预约用一批脱敏留言试做](https://liangyouyiji.com/contact?service=wechat-comment-review&utm_source=github&utm_medium=agent_skill&utm_campaign=comment_review)

## 代运营交付时怎样核对

用一篇稿件和一批脱敏留言试做。编辑把本次稿件、目标公众号、客户确认过的资料和交付日期交给 Agent。Agent 通过 `jnbox` 回查草稿、已发表文章和留言处理结果，运营负责人在工作台核对后再交给客户。

| 客户要核对什么 | 交付记录填什么 |
| --- | --- |
| 草稿是否准备好 | 公众号、稿件标题、封面和同一条草稿的回查记录。 |
| 文章是否已经发表 | 确认后再提交发表。只有在公众号回查到已发表结果时才填文章链接。仍在处理中就写待回查。 |
| 留言还有哪些待处理 | 按稿件拆分待审回复、转人工和建议无需回复三类。每条待审回复保留资料依据，转人工事项由运营负责人分配。 |

上面的 6 条留言可以直接用作这次交接练习。编辑应收到 2 条待审回复、3 条待人工核实和 1 条无需回复建议。练习阶段对外已回复数为 0，未提供发表回查结果的文章链接留空。

> 请先核对本次试做的目标公众号和稿件。用 jnbox 回查已经获准查看的草稿和发表状态，再按已确认的活动资料整理这批留言。输出一份交付记录，列出草稿回执、已回查到的发表链接、待审回复和转人工事项。结果缺失写待核实，生成记录后等我确认。

[预览一篇样稿](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=operator_handoff#draft-preview) · [预约协助试做一篇](https://liangyouyiji.com/contact?service=wechat-draft&utm_source=github&utm_medium=agent_skill&utm_campaign=operator_handoff)

### 四到五人的团队怎么开始试做

让 Agent 通过 jnbox 整理一批脱敏留言，编辑在工作台核对拟回复及其原文依据，运营负责人复核转人工事项。试做时请按这次交接核对三项结果。

1. 管理员确认工作区和参与人员，编辑交给 Agent 一批脱敏留言和已确认的资料。
2. 编辑核对回复草案及资料依据，复核人检查需要转人工的事项和对应运行记录。
3. 项目负责人根据同一份清单确认交接结果。需要回复时，再由获准操作的人员确认。

可以先用 3 个成员名额跑一遍，管理员也占 1 个名额。新用户验证邮箱并创建组织后，符合条件时一次性领取 5,000 points，有效期为 90 天。需要给第 4 或第 5 位同事开通独立工作台账号时，可选基础版，每月 ¥49，每期 10,000 points，每个租户、每个工作区最多 5 名成员（含管理员）。已有组织的管理员可在工作台打开「额度管理」查看套餐。

[注册后试做留言待审](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_dnDcRNuE0IwxeBtBdpvUKR) · [查看最新套餐和价格](https://liangyouyiji.com/pricing?utm_source=github&utm_medium=agent_skill&utm_campaign=wechat_team_trial)

### 已有渠道推广码时怎样转发试做

让 Agent 通过 jnbox 整理一批脱敏留言，客户在工作台核对拟回复、资料依据和转人工清单。已经开通渠道链接的合作方，可以把自己的推广码和这个试用任务放进同一个注册链接。

将下方的 `YOUR_CODE` 换成渠道中心提供的推广码，保留 `redirect_path` 后面的内容。

```text
https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_dnDcRNuE0IwxeBtBdpvUKR&ref=YOUR_CODE
```

客户用邮箱注册时，可以核对预填的推广码并自行勾选确认。跳过确认也能正常注册并继续试做。微信扫码首登也可进入同一试用，当前扫码创建工作台的表单没有推广码确认入口。有推荐归因需求的合作方，可以把邮箱注册入口说明给客户，由客户自行选择。

第一次交付可以用上面的 6 条合成留言。请客户核对 2 条待审回复、3 条待人工核实和 1 条无需回复建议。合作方应向客户说明所分享链接包含推广码。

## 两个公众号怎样核对目标账号

同一团队同时做品牌稿和教学稿时，先让 Agent 用 jnbox 把两篇稿件分别对应到指定公众号的授权账号。编辑在工作台核对账号、稿件与草稿回执，确认后再决定是否发表。

| 稿件 | 试做目标 | 编辑核对 |
| --- | --- | --- |
| 本月活动回顾 | 品牌服务号 | 确认工作区与授权账号。用新的草稿回查标题和封面。 |
| 本周课程导读 | 教学订阅号 | 使用该号的授权账号。账号缺失或不可见时，把稿件留在待确认清单。 |

> 请在这个工作区分别核对「品牌服务号」和「教学订阅号」。先列出两个目标的授权状态，从目录确认草稿创建和回查动作，并把两项动作都绑定到我确认的同一个账号。任一账号缺失或不可见时先列出待确认事项。等我确认后，只为我选定的一篇稿创建草稿，按同一账号回查标题和封面，把结果交给我。

实际试做可以先从一篇公开稿或合成稿开始。账号由公众号管理员授权。编辑确认的是这一次创建草稿的目标，发表仍需另行确认。

### Agent 核对动作和绑定

在选定工作区，先用 `jnbox catalog search` 找到草稿创建和回查，再将这次查询选中的固定版本引用保存为计划。[草稿引用样例](wechat-draft-account-references.json)里的两个 `selectionId` 分别为 `draft-create` 和 `draft-read`。从该工作区的 `jnbox auth list` 获取账号，由编辑根据公众号确认目标。用编辑确认的工作区和账号填写下方变量。

```sh
jnbox auth prepare --workspace-id "$workspace_id" \
  --file wechat-draft-account-references.json --include-contracts \
  --account "draft-create=$account_id" --account "draft-read=$account_id"
```

两项都返回 `READY` 时，再核对返回的两个 `endpoint.accountId` 都是本次确认的账号。账号不可用、不可见或任一结果缺失时，保留预检状态并等编辑确认。正式目录已验证两项草稿动作。本次只读验收中，指定的候选账号不可见，两项均被拦下，创建草稿数为 0。

[打开公众号草稿预览](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=two_wechat_accounts#draft-preview) · [预约协助试做](https://liangyouyiji.com/contact?service=wechat-draft&utm_source=github&utm_medium=agent_skill&utm_campaign=two_wechat_accounts)
