# 让 Agent 整理会议征集来件

把一批合成来件和会议征集要求交给 Agent。它通过 `jnbox` 核对 Word 附件、已填写的摘要和单位资料，识别同一单位的两封来件。会务老师在工作台按原邮件标识回查，确认补件或采用哪一个版本。

[官网免注册查看样例与实跑结果](https://liangyouyiji.com/examples/workflow-guides/conference-intake.html?utm_source=github&utm_medium=agent_skill&utm_campaign=github_trial_conference_intake)

[合成输入](conference-intake-input.json)跑出[四条复核记录](conference-intake-result.json)。一条齐件，一条缺 Word 附件、摘要和联系人职务，两条属于同一单位的不同来件。完全相同的重复投递只留一份。原邮件标识相同而内容不同的情况单列。样例根据附件元数据及已填写的字段检查，适合在邮件入口接通前一起核对规则。

把[流程草稿](conference-intake-review.flow.json)与合成输入发给自己的 Agent，请它先预演，再在测试工作区保存草稿并调试。`subjectSuffix` 填本次征集的邮件主题后缀。请 Agent 解释从每条结果怎样查回原件，以及哪两封需要会务老师确认版本。

如果需要实施协助，可以先提供一份空白汇总表或一项常见缺件。我们陪收件同事对照一批样例，再一起验收授权的定向转发和交接方法。 [联系锦囊匣](https://liangyouyiji.com/contact?utm_source=github&utm_medium=agent_skill&utm_campaign=github_trial_conference_intake)
