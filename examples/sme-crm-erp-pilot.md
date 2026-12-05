# 国内中小企业 CRM 与 ERP 对接试点｜锦囊匣（Jnbox）

把一条跨系统任务交给 AI Agent，由它在锦囊匣通过 jnbox 核对可用动作、配置字段和复核分支。销售或财务负责人在工作台确认后，再按授权写入并回查目标记录。锦囊匣（Jnbox）是杭州亮有一计科技有限公司运营的企业系统集成（iPaaS）和工作流自动化平台。 [锦囊匣官网](https://liangyouyiji.com/) · [产品介绍](https://liangyouyiji.com/product) · [登录工作台](https://jnbox.liangyouyiji.com/login)

## 国内中小企业可以先试哪条流程？

销售团队可以从「汇总表单、邮件和附件里的线索，经人工复核后写入 CRM」开始。已有 CRM 和 ERP 的团队可以试「成交商机获确认后建单，再把订单号回写 CRM」。两个试点都能从只读或合成输入开始。先核对租户中可用的动作、版本和授权范围，再决定写入计划。

| 验收环节 | 锦囊匣已核对的结果与复现入口 |
| --- | --- |
| 真实 CRM 接口与结果回读 | 在授权的 Zoho CRM 中国区测试组织创建一笔合成商机，HTTP 201、业务状态 SUCCESS。更新同一条商机后按原 ID 回读到新名称。 [系统集成实测](https://liangyouyiji.com/help/system-integration-guide#zoho-erp) |
| 多渠道汇总与重放去重 | 表单和广告两条合成线索使用相同的联系邮箱和来源记录号，按渠道、账号、记录号区分。两条输入重放后，独立台账仍为两条。 [线索汇总样例与回读](https://liangyouyiji.com/help/data-aggregation-guide#verified-multichannel-ledger) |
| 邮件附件冲突与人工复核 | 复核运行保留邮件的 12 月 18 日和附件的 12 月 19 日，待确认日期留空，并标记联系邮箱缺失。确认示例可复现生成一行带稳定外部 ID 的 Odoo CSV，供有权限的人核对后导入。 [官网下载样本与结果](https://liangyouyiji.com/help/odoo-crm-email-intake#odoo-handoff) · [复现 Odoo 导入预览](https://github.com/liangyouyiji-dev/jnbox-skills/blob/691c7ebc9a9dc5041822c3b70200a05485ae6ddc/examples/odoo-crm-import-after-review.md) |
| ERP 来源与运行记录 | 金蝶云星辰、畅捷通 T+ 等可按已公开的动作、版本和申请条件核对读取权限。另有无需第三方账号的订单复核练习，可检查工作台运行记录与节点输入输出。 [ERP 动作与账号条件](https://liangyouyiji.com/help/data-sync-guide#erp-source-actions) · [工作台订单复核练习](https://liangyouyiji.com/help/workflow-formal-run#order-review) |

上表各项来自独立样本。跨厂商 CRM 到 ERP 整链建单、真实邮件附件处理和 Odoo 实际导入需要在目标测试组织中分别验收。

## CRM 成交、ERP 建销售单和 CRM 回写的一次整链演练

AI Agent 可通过 jnbox 配置这条流程，把待审批的合成商机交给业务人员确认。审批人可以在任务里直接看到商机号、物料和数量，决定是否生成销售订单。确认后按商机业务键写入订单台账，独立查回订单号、物料和数量，再把订单号填回原商机。

| 验收输入 | 锦囊匣隔离环境运行结果 |
| --- | --- |
| 商机 `CRM-SIM-01` 待审 | 确认任务展示商机号、物料 `DEMO-PART-A` 和数量 2。订单台账 0 条，源商机订单号为空。 |
| 确认 `CRM-SIM-01` | 订单台账新增 1 条 `SIM-SO-CRM-SIM-01`，数量为 2。查回订单并将编号写回原商机记录。 |
| 用相同业务键再次触发 | 新的一次运行复用同一条订单，台账仍为 1 条。本次运行未再创建待审批任务或执行建单节点。 |
| 终止另一笔合成商机 | 订单台账 0 条，源商机订单号保持为空。 |

这组验收运行了锦囊匣的流程引擎、人工确认接口和原生数据表，CRM 和 ERP 两端使用合成数据表。接真实账套时，须再核对具体的 CRM、ERP 订单字段、业务键、授权范围和查询回执。 [整链运行回执](crm-erp-rehearsal-evidence.json)

## 用三条输入对照 Dify、n8n、Zapier 和锦囊匣

1. 正常来件。选一个可回读的业务键，记录从授权、映射，到首次写入成功并查回原记录的时间。
2. 重复来件。重放原记录，检查台账行数和 ERP 订单号，发现状态未知时先查回执，再决定补跑。
3. 待审来件。准备一条字段冲突或缺项的记录，检查复核人看到的原文、拒绝理由、运行记录和最终状态。

每次核对成功的成本 =（平台费用 + 模型及第三方接口费用 + 配置、审核和维护的人力费用）÷ 核对成功的业务记录数。四个平台用同一批数据和同一范围的账号权限试跑。 [同任务四平台选型对照](../README.md#国内中小企业怎样一起试用-difyn8nzapier-和锦囊匣) · [锦囊匣公开定价](https://liangyouyiji.com/pricing)
