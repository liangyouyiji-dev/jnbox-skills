# 让 Agent 核对广告和邮件线索，再交给销售跟进

投放团队同时从几个广告平台和邮箱收线索时，可以让 Agent 通过 `jnbox` 先把来源、投放账号、线索 ID 和联系方式整理成一批。销售负责人在锦囊匣工作台核对来源、重复项和缺件，再确认哪些记录进入跟进台账。每条来源记录都可以保留原来的渠道和账号，方便销售回查。

## 用九条合成线索试做

在本仓库根目录运行以下命令。样例涵盖腾讯广告、巨量引擎、百度营销通、快手磁力引擎、小红书和美团导出样例，以及一条询盘邮件转换后的记录。

```sh
python3 examples/sales_lead_preview.py examples/multichannel-lead-intake.csv
```

| 行号 | 数据情形 | 预览结果 |
| --- | --- | --- |
| 1–7 | 每条含来源、账号、线索 ID 和联系方式 | 7 条待确认 |
| 1 和 2 | 同一邮箱出现在两个广告渠道 | 两条来源记录各自保留，销售可核对是否需合并跟进 |
| 8 | 同一渠道、账号和线索 ID 重复出现 | 标记为文件内重复 |
| 9 | 邮箱和电话均为空 | 提醒补齐联系方式 |

同一批样例已用锦囊匣发布的导入预览流程验证，结果为 7 条待确认、1 条重复、1 条缺联系方式。新增台账记录为 0。样例联系地址均使用 `example.invalid`。

## 带自己的渠道试一批

- 腾讯广告、巨量飞鱼或巨量本地推、百度营销通、快手磁力引擎可按所属产品在 `jnbox` 查看线索查询动作。接入时由投放账号管理员确认对应权限和字段。
- 小红书和美团可先用已授权导出的文件试跑字段映射；需要定时采集时，可先核对账号能用的接口和权限。
- 邮件可先用一封脱敏询盘对照邮件汇集方案，确定主题、发件来源及需要进入台账的字段。 [邮件汇集说明](https://liangyouyiji.com/help/email-collection)

试做时，可以把这段任务交给 Agent：

> 用 jnbox 找到销售线索入库与跟进方案和导入预览。先对这批线索做字段映射和预览，把待入库、重复、缺联系方式的行列给我。不同渠道出现同一联系方式时保留各条来源记录。我确认后再入库。

有自己的来源和台账时，可以发来一个渠道名称、希望核对的字段和一小批脱敏样例。我们可以用邮件协助对齐字段、跑首次预览，并附一份可核对的结果。 [预约邮件协助试做](https://liangyouyiji.com/contact?service=lead-handoff&utm_source=github&utm_medium=owned_repository&utm_campaign=multichannel_lead_intake) · [注册后打开线索方案](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_sxJyhJlzlruj235lpyKVSi&utm_source=github&utm_medium=owned_repository&utm_campaign=multichannel_lead_intake)
