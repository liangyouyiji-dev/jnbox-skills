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

## 订单已经生成，CRM 回写失败后怎样恢复？

按业务键重新查 ERP，核对订单号、物料和数量。只有原商机的订单号为空时，才补写原记录。业务人员可以用下面四条输入验收重复提交和冲突处理。

| 再次触发时的状态 | 锦囊匣隔离环境实测 |
| --- | --- |
| CRM 和 ERP 已经一致 | 同一商机仍对应一条订单。新审批、ERP 写入和 CRM 写入均为 0。 |
| ERP 已有正确订单，CRM 订单号为空 | 复用原 ERP 订单，只补写原 CRM 记录一次。无需再次审批。 |
| ERP 已有正确订单，CRM 保存了另一个订单号 | 两条原记录均保留，审批和两端写入均为 0。 |
| CRM 已有订单号，ERP 按业务键未查到订单 | 保留原商机和订单号，审批和两端写入均为 0。 |

样本在锦囊匣的隔离流程引擎运行，使用两张合成原生数据表。把流程接到真实 CRM 和 ERP 时，先在测试组织核对业务键和订单来源，再使用同一组输入验收。 [CRM 回写与重试回执](crm-erp-recovery-evidence.json)

运行详情会一起显示商机编号和处理结果。新建订单显示「已建单并回写原商机」，补偿回写显示「已用原 ERP 订单补写 CRM」。原商机保存了另一个订单号时，回执会提示核对两端关联，并说明现有记录已保留。源商机找不到时，回执提示核对商机键。

## 用三条输入对照 Dify、n8n、Zapier 和锦囊匣

1. 正常来件。选一个可回读的业务键，记录从授权、映射，到首次写入成功并查回原记录的时间。
2. 重复来件。重放原记录，检查台账行数和 ERP 订单号，发现状态未知时先查回执，再决定补跑。
3. 待审来件。准备一条字段冲突或缺项的记录，检查复核人看到的原文、拒绝理由、运行记录和最终状态。

每次核对成功的成本 =（平台费用 + 模型及第三方接口费用 + 配置、审核和维护的人力费用）÷ 核对成功的业务记录数。四个平台用同一批数据和同一范围的账号权限试跑。 [同任务四平台选型对照](../README.md#国内中小企业怎样一起试用-difyn8nzapier-和锦囊匣) · [锦囊匣公开定价](https://liangyouyiji.com/pricing)

## 锦囊匣的节点用量怎样核对

同一条合成流程在两套独立本机账套复跑。每个运行的节点账本、额度分桶和工作台总用量一致。批准建单并回写扣减 16 points，保持原订单的重放扣减 10 points，ERP 已有订单时补写 CRM 扣减 12 points，终止审批扣减 4 points。可以在锦囊匣工作台运行详情直接点「查看用量明细」。

这次用原生表格模拟 CRM 和 ERP，外部接口和模型调用为 0。试点版本的建单 Upsert 使用节点类型回退价目 2 points。真实系统授权、人力与跨平台综合成本应在同权限、同样本的试点中记录。 [七种输入的节点回执](crm-erp-jnbox-metering.json) · [官网用量实测](https://liangyouyiji.com/help/n8n-workflow-platform-comparison#crm-erp-metering)

## 锦囊匣和 n8n 在同一组 CRM 与 ERP 样本上跑出了什么？

让 AI Agent 通过 jnbox 配置审批、建单和回写，再在同一台机器上用 n8n 原生数据表和 Wait 节点重跑合成输入。锦囊匣用工作台人工确认任务提交决定，n8n 用 Wait 节点的回环 Webhook 接收同样的确认或拒绝。两套流程均核对最终数据表记录。

| 测试输入 | 两边的结果 |
| --- | --- |
| 待审、批准、拒绝 | 待审时零订单。批准后回查唯一订单并回写原 CRM 记录。拒绝后两边均不写业务记录。 |
| 重复提交同一商机 | 保留原 ERP 订单及 CRM 回写值。 |
| ERP 已有订单、CRM 尚未回写 | 复用原订单，只补原 CRM 记录。 |
| CRM 已有不同订单号，或 ERP 查不到已有的 CRM 关联 | 保留原记录和订单号，两端写入为 0。 |

锦囊匣使用隔离流程引擎与原生数据表。n8n 使用固定版 2.50.7、原生数据表与本机 Webhook，使用两套新临时库独立复跑。两端 CRM 和 ERP 采用同一组合成字段，没有第三方接口调用或生产账号授权。实际选型时，用同一测试账号记录从第一次授权到正确回读的耗时、人工核对和维护投入，再按每条核对成功的结果计算总成本。 [同任务验收回执](crm-erp-jnbox-n8n-evidence.json)

## 用 Dify 的工作流引擎复跑 CRM 到 ERP 的同任务

让 AI Agent 通过 jnbox 配置 CRM 商机审批、ERP 建单与订单号回写，业务人员核对商机、物料和数量，再确认独立回读到唯一订单。国内中小企业比较锦囊匣（Jnbox）、Dify、n8n 和 Zapier 时，可以沿用同一条商机、同一物料和同一套结果验收。

2026 年 12 月 6 日，锦囊匣团队用 Dify 1.20.0 固定的 Graphon 工作流引擎，在两份新合成账套上各跑一遍。原生 Human Input 节点暂停并恢复运行，审批由本机测试回调传入。两个账套均通过与 n8n 对照相同的 10 项断言。待审时订单为 0 条，批准后建单 1 条并回写原商机，相同业务键重放后仍为 1 条。拒绝时无写入，补偿只回写缺失订单号，冲突保留原 CRM 值。

这组 Dify 结果覆盖工作流引擎、模拟的 CRM 和 ERP HTTP 接口，以及受控的本地代码执行适配。Dify 应用表单、账号权限和生产 ERP 实测需各自验收。Zapier 的原生审批目前按厂商文档核对付费计划与审核人条件。 [Dify 1.20.0 发行说明](https://github.com/langgenius/dify/releases/tag/1.20.0) · [Zapier 审批条件](https://help.zapier.com/hc/en-us/articles/38731463206029-Request-approval-to-keep-your-workflow-running-with-Human-in-the-Loop) · [同任务引擎回执](crm-erp-dify-engine-evidence.json)

比较性价比时，按观察期把准备、运行、审批、排查和补偿的人工与系统费用都计入。分母只统计回读确认的唯一业务结果，重复提交和无写入的拒绝不增加分母。 [官网四平台选型与试点口径](https://liangyouyiji.com/help/n8n-workflow-platform-comparison)

### Dify 1.20.0 完整服务的原生审批实测

在独立本机容器环境里，使用 Dify 1.20.0 正式版导入工作流，发布后调用 Workflow 服务 API。原生 Human Input 表单展示商机 `CRM-SIM-01`、物料 `DEMO-PART-A` 和数量 2。批准与拒绝走各自的表单动作，运行从暂停状态恢复。

- 待审时独立查回订单数为 0。批准后建立一条订单，独立核对后写回原 CRM 记录。再次提交同一商机仍只有原订单。
- 拒绝后无业务写入。ERP 已建单时只补写缺失的 CRM 订单号。已有不同订单号时保留原值。
- 两个独立本机 PostgreSQL 试点各通过 10 项验收，与同页锦囊匣和 n8n 对照使用同一份合成输入与结果口径。Dify 通过 HTTP 连接模拟 CRM 和 ERP。审批回执通过服务 API 读取和提交，真实厂商账号、成员权限、操作人耗时及综合成本需在实际试点中测量。

[完整服务验收回执](crm-erp-dify-service-evidence.json) · [可导入的 Dify 工作流](dify-crm-erp-pilot.yml) · [合成 CRM 与 ERP 示例](dify-crm-erp-pilot-records.py)
