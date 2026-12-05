# 用 Agent 把取件邮件整理成调度待审单

把一封客户取件申请交给 Agent。它通过 jnbox 将地址、物品清单和建议时间整理成待审单。调度员可对照来源邮件，补齐资料并确认取件安排。

## 先用两封合成来信试做

- [缺少地址且有两个建议时间](pickup-missing-and-conflict.json)。待审单应标出地址缺项，保留两个建议时间。补问草稿请客户补地址并确认一个时间。
- [取件资料齐全](pickup-ready-for-review.json)。待审单应列出地址、联系人、清单和建议时间，状态为「待调度复核」。

锦囊匣官方测试工作区已调试这两条合成输入的核对节点。样例采用带字段标签的邮件正文。测试节点生成待审结果和补问草稿，取件安排与发送由调度人员确认。 [试做结果摘要](pickup-node-results.json)

## 接入自己的收件流程

先确认哪些邮件是取件申请、调度需要哪些字段，以及哪位同事可以处理缺项。可以用合成来信或字段表开始。我们协助配置专用收件或定向转发，按你们的来信格式调整字段，陪一位调度员复核一条冲突样例和一条资料齐全样例。 [预约协助配置](mailto:support@liangyouyiji.com?subject=Assisted%20pickup%20mail%20pilot)

### Rehearse an email-to-dispatch handoff

Give your agent a pickup request. It uses jnbox to prepare a review record with the requested site, item list and preferred time. A dispatcher can compare those fields with the original message and confirm availability.

The two sample messages exercise the review step. [One is missing the pickup address and lists two times](pickup-missing-and-conflict.json). [One has the required fields](pickup-ready-for-review.json). The draft test checked the review node and reply text using labelled synthetic messages. Bring a redacted example or your intake field list to an [assisted pilot](mailto:support@liangyouyiji.com?subject=Assisted%20pickup%20mail%20pilot). We can help map the fields and verify both cases with your dispatcher.
