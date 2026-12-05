# 让 Agent 用 jnbox 核对销售商机周报

[Read the English walkthrough](#english-walkthrough)

[官网免注册查看样例与实跑结果](https://liangyouyiji.com/examples/workflow-guides/crm-weekly-pipeline.html?utm_source=github&utm_medium=agent_skill&utm_campaign=github_trial_crm_weekly_pipeline#zh)

把周初和周末的两份 CRM 快照交给 Agent，告诉它哪些状态算在手、哪些字段计入金额。Agent 通过 jnbox 运行计算规则，输出商机变动、在手金额和需要人工核对的清单。销售在工作台看本次节点输出，按商机 ID 回到 CRM 查到原记录。

## 样例能看到什么

这组 [合成快照](crm-weekly-pipeline-input.json) 的 [实跑结果](crm-weekly-pipeline-result.json) 显示，在手 GBP £1,800，本周可确认由在手转为成交的 GBP £1,800。成交清单列出 `DEAL-02`，在手金额来自 `DEAL-01` 和 `DEAL-04`。

- `DEAL-06` 的最新两条记录金额不同，进入待核对清单。
- `DEAL-08` 只在周初出现，进入待核对清单。商机丢失状态以 CRM 的阶段记录为准。
- `DEAL-05` 缺金额、`DEAL-07` 使用 EUR。两条仍出现在在手清单，并列在 GBP 排除项里。
- 日期按 `Europe/London` 本地周一零点划分。成交和丢失统计覆盖两份快照中可确认的阶段变化。只在周末出现的商机单列。

## 让 Agent 带你试跑

在测试工作区登录 jnbox 后，把 [流程草稿](crm-weekly-pipeline-review.flow.json) 和 [合成快照](crm-weekly-pipeline-input.json) 交给 Agent，告诉它下面这段任务。

> 帮我用两份样例快照试跑销售周报。先预演，再建立草稿。向我列出在手和成交金额、对应商机 ID、要查的缺失或重复记录，并告诉我为什么会排除它们。

样例使用手动触发的草稿和合成数据。计算使用整数便士和可核对规则。Agent 可以解释周报，汇总数字来自计算结果。两份快照只能说明两次采集之间可见的变化。一周内多次变更需要接入 CRM 的实际阶段历史来判断。将自动发送用于实际业务前，先接好客户授权的只读数据源并验收快照、统计口径和收件安排。

可以带一周的脱敏数据来试。我们会协助核对字段映射、陪你对第一份周报，确认后再讨论定时读取和发给团队。 [联系锦囊匣](https://liangyouyiji.com/contact?utm_source=github&utm_medium=agent_skill&utm_campaign=weekly_pipeline_review)

## English walkthrough

Give your Agent an opening and closing CRM snapshot. The Agent runs a jnbox draft that calculates the Monday report. It returns the deal IDs behind the numbers and lists the rows you need to check in the workbench.

The [sample data](crm-weekly-pipeline-input.json) produces the [verified result](crm-weekly-pipeline-result.json). Open GBP pipeline is £1,800 from `DEAL-01` and `DEAL-04`. `DEAL-02` moved to won for £1,800. A conflicting amount for `DEAL-06` goes to review. `DEAL-08` is flagged because it disappeared from the closing snapshot. Deals with missing amounts or other currencies are listed with the GBP calculation so you can reconcile the total.

The [draft](crm-weekly-pipeline-review.flow.json) runs on synthetic snapshots and uses integer pence. Its week boundaries follow London local time. To report every stage change within a week, use the CRM stage history as well. [Contact Jnbox for help running a first week with redacted data](https://liangyouyiji.com/contact?utm_source=github&utm_medium=agent_skill&utm_campaign=weekly_pipeline_review).
