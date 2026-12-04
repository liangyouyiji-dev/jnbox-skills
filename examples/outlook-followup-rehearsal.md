# 让 Agent 整理 Outlook 待跟进邮件

把一批已获准使用的邮件元数据交给 Agent。它通过 jnbox 生成一份待审清单，按逾期、今天到期、未来到期、无截止日期和时区待核对分组。你可以核对主题、原信链接和建议的下一步。

## 用两页合成邮件试做

[下载合成样例](outlook-followup-sample.json)。样例只包含邮件标识、主题、跟进标记、到期时区和示例原信链接。使用 Python 3.10 或更新版本及系统时区数据库，运行下面的本地核对。

```sh
python3 examples/outlook_followup.py examples/outlook-followup-sample.json
```

锦囊匣正式测试工作区用 jnbox 调试了同一份合成输入。9 条输入中有 1 条重复，共得到 5 条待跟进邮件，五组各 1 条。已完成、未标记和标记缺失的邮件各 1 条。到期时间为 UTC 12 月 4 日 16:00 的样例按北京时间归入 12 月 5 日。缺少截止日期的邮件保留在清单中，未知时区请人工核对。

## 换成自己的场景

先和 Agent 一起约定要使用哪个邮箱、需要核对哪些字段以及由谁处理日报，再用一小批脱敏元数据比较人工清单。样例中的下一步来自分组规则。真实 Outlook 授权、自动读取和定时提醒仍需用获准的测试邮箱验证。

[联系锦囊匣试做](https://liangyouyiji.com/contact?utm_source=github&utm_medium=owned_repository&utm_campaign=outlook_followup_trial) · [Microsoft Graph 邮件与跟进标记说明](https://learn.microsoft.com/en-us/graph/api/resources/message?view=graph-rest-1.0)
