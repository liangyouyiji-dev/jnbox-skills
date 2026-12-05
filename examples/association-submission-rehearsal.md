# 让 Agent 整理会员投稿，交给公众号编辑预审

把一封脱敏投稿交给 Agent。它通过 jnbox 核对邮件主题里的单位和稿件标题、Word 附件和投稿人声明的刊发授权，根据邮件里的导语生成一段预览。编辑核对邮件来源和待补信息，决定这篇稿件能否继续走审稿流程。

[打开三封合成投稿的预审结果](association-submission-results.json)

| 合成投稿 | 编辑拿到的结果 |
| --- | --- |
| 标题、Word 附件信息、授权和导语齐全 | 一条待审记录，带安全转义后的标题和导语预览 |
| 缺 Word 文件 | 一条待补项，提示核对 Word 稿件 |
| 同一封来信同时写着同意和暂不授权 | 一条待补项，提示核对刊发授权 |

三封合成邮件的输入均通过 jnbox 在锦囊匣官方测试工作区调试了预审节点。样例使用邮件正文及附件名称和大小，未读取 Word 正文。试做期间没有发出邮件、写入微信草稿箱或发布文章。

实际试做可以先选一封自己能授权使用的投稿，说明你们邮件主题怎么写、需要几份附件、谁确认刊发授权。让 Agent 按你们的规则给出一份记录和预览，再由编辑决定是否入公众号草稿箱。

[预约用一封投稿试做](https://liangyouyiji.com/contact?service=wechat-draft&utm_source=github&utm_medium=agent_skill&utm_campaign=association_submission_intake) · [查看公众号草稿案例](https://liangyouyiji.com/cases/wechat-official-account#draft-preview)
