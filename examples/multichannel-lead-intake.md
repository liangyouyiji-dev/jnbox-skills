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

## 验收第一批真实线索

让 Agent 通过 `jnbox` 预览一个获准使用的广告账户和一段约定时间内的线索。投放同事可在工作台对照平台后台核对范围和条数，再决定哪些记录交给销售。时间范围先约定时区和起止点。记录原来的渠道、投放账号和线索 ID，便于后续重查。

| 首批来源 | 怎样起步 | 交接前核对 |
| --- | --- | --- |
| 腾讯广告、巨量飞鱼或本地推、百度营销通、快手磁力引擎 | 由账号管理员完成授权，Agent 在 `jnbox` 选择对应的线索查询动作 | 同一账号和时间范围的条数、原始线索 ID、分页结果 |
| 小红书聚光、美团点评 | 用账号持有人获准导出的文件核对列与台账字段 | 来源和账号是否随记录保留，缺线索 ID 的行如何补齐 |
| 询盘邮箱 | 先选一类询盘，转发一封脱敏样例 | 原收件来源、主题、附件名，以及销售需要补问什么 |

首批交付可以用一张清单验收，列出待交接、重复、需补齐及其原始来源。把同一批资料再预览一次，核对重复处理规则。管理员可以先批准少量记录，再验证台账回读。需要定时接入时，先按实际账号权限和平台范围验完这一小批。

[预约协助配置和验收一批](https://liangyouyiji.com/contact?service=lead-handoff&utm_source=github&utm_medium=owned_repository&utm_campaign=multichannel_first_batch)
