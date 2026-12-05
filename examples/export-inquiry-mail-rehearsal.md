# 用一封外贸询盘核对待审结果

让 Agent 通过 jnbox 把转发过来的询盘整理成报价前的待审结果。业务员可以在工作台核对来源邮件、附件名称、缺少的报价条件和英文回复草案。

## 先用样例约定结果

先[在线预览一封工业件询盘](https://liangyouyiji.com/help/email-attachment-automation?utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_browser_preview#rfq-preview)。填写或粘贴带字段名的脱敏文字，核对数量冲突和待补资料，复制业务员要审阅的英文补问草稿。内容在页面内处理。

[下载合成样例邮件](export-inquiry-sample.eml)。这封邮件询问 240 件绝缘角件，附有 `rfq-lines.csv`。预期结果是提取正文里的品名和数量，列出图纸或外形、变压器电压等级、安装位置和送货目的地四项缺失信息，并拟好一份英文补问草稿供业务员核对。

2026 年 12 月 5 日，锦囊匣在官方测试工作区通过正式邮件网关投递这封合成询盘。同一封邮件投递两次，网关分别确认接收，随后用 jnbox 回查到一条成功运行。记录包含邮件标识、附件名称和大小、四项缺失条件和英文草案。试做共发出 0 封回复。此例用固定规则读取正文，并核对了附件元数据。

[用自己的 BOM 和目录核对料号](https://liangyouyiji.com/help/email-attachment-automation?utm_source=github&utm_medium=owned_repository&utm_campaign=bom_review#bom-review)。选两份 CSV 即可查看目录候选和待审行，文件在页面内处理。核对后可下载 JSON 交给 Agent，或预约协助接入邮箱。

### 核对一封设备询价

复制[设备询价样例文本](equipment-rfq-sample.txt)，粘贴到[免注册预览](https://liangyouyiji.com/help/email-attachment-automation?utm_source=equipment_rfq_demo&utm_medium=owned_trial&utm_campaign=rfq_pilot#rfq-preview)。两个数量 12 台和 18 台会同时显示为待核对。英文草稿请客户确认数量并补充图纸和收货地，业务员可把确认后的规格带回报价流程。

## 先看数量冲突怎样进入报价前复核

这段动图录自官网，用的是一封合成风机询价。数量只写 12 台时，销售看到两项待补资料。出现第二处「18 台」后，两种数量会同时列在核对清单里，英文草稿也会请买家确认数量及单位。销售仍能查到电压和安装位置，先问清缺项，再进入报价。

![官网询盘预览。加入第二个数量后，12 台和 18 台都进入人工核对。](inquiry-quantity-review.gif)

[免注册试填询盘](https://liangyouyiji.com/help/email-attachment-automation?utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_quantity_demo#rfq-preview) · [预约协助配置收件和核对规则](https://liangyouyiji.com/contact?service=export-inquiry&utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_quantity_demo)

## 换成自己的一封邮件

1. [注册后打开「外贸询盘与报价协同（模拟演示）」](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_UoopsnubziO95u4ZFcIhSP&utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_self_serve)。安装并初始化 1.0.0，打开入口 Flow，用 `{"exercise":"review"}` 调试。工作台会显示待审核回复和模拟工单。这个练习使用固定合成邮件，无需接入业务邮箱。
2. 选一封获准用于试做的询盘，或准备一封脱敏样例。让 Agent 通过 jnbox 为你的流程配置专属入站地址，并约定品名、数量及报价前的必填信息。
3. 转发样例后，让 Agent 查回运行记录。由业务员核对邮件来源、附件名称、缺项和回复草案，再决定如何回复。

[预约试做一封](https://liangyouyiji.com/contact?service=export-inquiry) · [查看邮件入站说明](https://liangyouyiji.com/help/email-attachment-automation#inquiry-trial)

## 建站服务商怎样验收询盘交接

独立站已经把询盘发到销售邮箱时，用一封合成询盘跑通交接。让 Agent 通过 jnbox 读取这封邮件，并把待确认的信息留在同一条工作台运行记录里。建站团队和业务员可以一起核对三项结果。

| 验收项 | 锦囊匣官方测试工作区的样例结果 |
| --- | --- |
| 询盘进来后能查到什么 | 回查来源邮件、询价数量 240 件，以及附件名称 `rfq-lines.csv` 和大小 119 字节。 |
| 重复来信会不会重复安排 | 网关收到两次具有同一 Message-ID、内容完全相同的合成邮件。工作台回查到一条成功运行。 |
| 业务员拿到什么 | 四项待补资料和一封英文补问草稿。销售核对后决定怎样回复，本次试做发出 0 封邮件。 |

[下载样例验收结果 JSON](export-inquiry-acceptance-result.json)并对照[合成原邮件](export-inquiry-sample.eml)。本次结果覆盖附件名称和大小。若项目还需要读取附件正文，试做时应拿一份获准使用的文件另行验收。对同一询盘换过 Message-ID 的转发，按项目实际发信方式另试。

[和建站交付团队试做一封询盘](https://liangyouyiji.com/contact?service=export-inquiry&utm_source=github&utm_medium=owned_repository&utm_campaign=agency_rfq_handoff)

## 展后客户补发图纸时，怎样核对询盘修订

把同一条询盘的两封来信交给 Agent。它通过 jnbox 按邮件里明确写出的询盘号整理每封来信。销售在工作台按询盘号查到两条运行，核对目的港和附件版本，再把成套配置交技术同事确认。

| 合成来信 | 销售核对结果 |
| --- | --- |
| [R1 初版询盘](trade-show-rfq-r1.eml) | 同一编号 `SIM-2401` 下收到钻机、泵、搅拌站和钻具的需求，附件 `site-layout-r1.txt`，待补目的港。 |
| [R2 修订来信](trade-show-rfq-r2.eml) | 同一编号回查到第二条来信，目的港补为 Hai Phong，附件换为 `site-layout-r2.txt`，配置仍交技术同事审核。 |

2026 年 12 月 5 日，以上两封合成邮件经锦囊匣真实入站网关投递，分别产生一条成功运行。两条记录中的原邮件标识、附件名和大小都已回查，向买家发出 0 封邮件。示例以邮件主题中的询盘号关联，销售可分别查阅两个版本的附件记录。

[预约试做一条展后询盘](https://liangyouyiji.com/contact?service=export-inquiry&utm_source=github&utm_medium=example&utm_campaign=trade_show_rfq_revision)

类似的收件流程还可以从[取件邮件的调度核对](pickup-mail-handoff.md)试做，检查缺地址和两个建议时间怎样交给调度员。

[看带图纸或明确需求的询盘怎样交给销售](inquiry-screening-handoff.md)
