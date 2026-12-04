# 用一封外贸询盘核对待审结果

让 Agent 通过 jnbox 把转发过来的询盘整理成报价前的待审结果。业务员可以在工作台核对来源邮件、附件名称、缺少的报价条件和英文回复草案。

## 先用样例约定结果

[下载合成样例邮件](export-inquiry-sample.eml)。这封邮件询问 240 件绝缘角件，附有 `rfq-lines.csv`。预期结果是提取正文里的品名和数量，列出图纸或外形、变压器电压等级、安装位置和送货目的地四项缺失信息，并拟好一份英文补问草稿供业务员核对。

2026 年 12 月 5 日，锦囊匣在官方测试工作区通过正式邮件网关投递这封合成询盘。同一封邮件投递两次，网关分别确认接收，随后用 jnbox 回查到一条成功运行。记录包含邮件标识、附件名称和大小、四项缺失条件和英文草案。试做共发出 0 封回复。此例用固定规则读取正文，并核对了附件元数据。

## 换成自己的一封邮件

1. [注册并打开询盘演示](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_UoopsnubziO95u4ZFcIhSP)，先核对样例结果。
2. 选一封获准用于试做的询盘，或准备一封脱敏样例。让 Agent 通过 jnbox 为你的流程配置专属入站地址，并约定品名、数量及报价前的必填信息。
3. 转发样例后，让 Agent 查回运行记录。由业务员核对邮件来源、附件名称、缺项和回复草案，再决定如何回复。

[预约试做一封](https://liangyouyiji.com/contact?service=export-inquiry) · [查看邮件入站说明](https://liangyouyiji.com/help/email-attachment-automation#inquiry-trial)
