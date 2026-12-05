# 用一封外贸询盘核对待审结果

让 Agent 通过 jnbox 把转发过来的询盘整理成报价前的待审结果。业务员可以在工作台核对来源邮件、附件名称、缺少的报价条件和英文回复草案。

## 先用样例约定结果

先[在线预览一封工业件询盘](https://liangyouyiji.com/help/email-attachment-automation?utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_browser_preview#rfq-preview)。填写或粘贴带字段名的脱敏文字，核对数量冲突和待补资料，复制业务员要审阅的英文补问草稿。内容在页面内处理。

[下载合成样例邮件](export-inquiry-sample.eml)。这封邮件询问 240 件绝缘角件，附有 `rfq-lines.csv`。预期结果是提取正文里的品名和数量，列出图纸或外形、变压器电压等级、安装位置和送货目的地四项缺失信息，并拟好一份英文补问草稿供业务员核对。

2026 年 12 月 5 日，锦囊匣在官方测试工作区通过正式邮件网关投递这封合成询盘。同一封邮件投递两次，网关分别确认接收，随后用 jnbox 回查到一条成功运行。记录包含邮件标识、附件名称和大小、四项缺失条件和英文草案。试做共发出 0 封回复。此例用固定规则读取正文，并核对了附件元数据。

### 核对一封设备询价

复制[设备询价样例文本](equipment-rfq-sample.txt)，粘贴到[免注册预览](https://liangyouyiji.com/help/email-attachment-automation?utm_source=equipment_rfq_demo&utm_medium=owned_trial&utm_campaign=rfq_pilot#rfq-preview)。两个数量 12 台和 18 台会同时显示为待核对。英文草稿请客户确认数量并补充图纸和收货地，业务员可把确认后的规格带回报价流程。

## 换成自己的一封邮件

1. [注册并打开询盘演示](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_UoopsnubziO95u4ZFcIhSP)，先核对样例结果。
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
