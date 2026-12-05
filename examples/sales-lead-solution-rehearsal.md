# 让 Agent 先预览一批销售线索

把一份来自表单、展会或已有业务系统的授权 CSV 交给 Agent。它用 jnbox 核对新增、文件内重复、台账已有和缺字段的行，等你确认后再写入工作台的销售线索台账。

## 用合成样例先核对

先[在浏览器预览 CSV](https://liangyouyiji.com/product/workbench?utm_source=github&utm_medium=owned_repository&utm_campaign=sales_lead_csv_preview#lead-csv-preview)。可使用预填的合成样例，也可粘贴最多 50 行自己的脱敏数据。页面会标出文件内重复、缺字段和待核对台账的行，CSV 内容在当前页面处理。

在仓库根目录运行下面的命令。脚本在本地读取样例并返回计数和行号。预期 5 行中有 2 行可新增、1 行文件内重复、2 行缺字段。你也可以直接下载 [样例 CSV](sales-lead-first.csv) 和 [预览脚本](sales_lead_preview.py)。

```sh
python3 examples/sales_lead_preview.py examples/sales-lead-first.csv
```

锦囊匣市场的「销售线索入库与跟进」1.0.0 已发布。官方安装验收用合成数据核对过首次预览零写入、确认后新增 2 条、同批重放新增 0 条，以及下一批保留历史记录的负责人和跟进状态。复核时用同一份样例预览已入库的测试台账，识别出 2 条台账已有。

## 给 HubSpot 准备联系人导入文件

用[浏览器预览和导出](https://liangyouyiji.com/product/workbench?utm_source=github&utm_medium=owned_repository&utm_campaign=hubspot_csv_handoff#hubspot-import)核对获准处理的线索。页面会合并重复邮箱，保留冲突行供人工核对。下载文件后，在 HubSpot 高级导入选择「联系人」和「仅创建新联系人」，把 Email 映射到同名属性。页面在浏览器内处理 CSV，导入由有权限的操作人在 HubSpot 完成。 [HubSpot 导入说明](https://knowledge.hubspot.com/import-and-export/import-records-for-a-single-object)

## 表单和邮箱的询盘怎样交给 CRM

客户在网站提交了一次工单，又用同一个邮箱发来一封询问。两次需求都要能回查，CRM 可以共用一条联系人记录。把表单和收件箱的清单交给 Agent，它通过 jnbox 核对每条来源及其原始编号，展示重复投递和待补字段，再由运营确认交接。

1. 打开[线索交接预览](https://liangyouyiji.com/product/workbench?utm_source=github&utm_medium=owned_repository&utm_campaign=form_inbox_handoff#lead-csv-preview)，把[四条合成记录](form-inbox-handoff.csv)粘到「销售线索 CSV」，点击「预览去重结果」。
2. 核对两条独立来源记录、一条重复投递和一条缺联系方式的记录。「整理 HubSpot 联系人导入文件」应显示可导出一个邮箱。
3. 给第四条数据的 `email` 填入 `second-request@example.invalid`，重新预览。结果应显示三条独立来源记录、两位联系人和零条待补。可下载两行邮箱的 CSV。真实导入时，由有权限的操作人在 CRM 核对导入结果。

要试接自己的表单和共享邮箱，可以把两个来源的表头或合成样例[发给锦囊匣团队](mailto:support@liangyouyiji.com?subject=Form%20and%20inbox%20handoff%20pilot)。我们可以一起定来源编号、必填字段和复核规则，协助配置，陪业务同事验收一次重复投递和一次补齐缺项。 [注册并打开线索入库方案](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_sxJyhJlzlruj235lpyKVSi&utm_source=github&utm_medium=owned_repository&utm_campaign=form_inbox_handoff)

### Rehearse a form and inbox handoff

Give your agent one export from a website form and one from a shared inbox. It can use jnbox to prepare a ledger with source IDs for review. The browser preview shows the two deduplication decisions separately. A replay is flagged using the source record ID. Two separate inquiries from the same email can share one contact in the import file.

Paste the [four synthetic rows](form-inbox-handoff.csv) into the [browser preview](https://liangyouyiji.com/product/workbench?utm_source=github&utm_medium=owned_repository&utm_campaign=form_inbox_handoff#lead-csv-preview) and choose 「预览去重结果」. Expect two distinct source records, one replay, one row for review and one exportable email. Add `second-request@example.invalid` as the email in the fourth data row and run the preview again. The download now contains both contacts. A CRM operator can verify the real import in the destination account.

For an assisted pilot, [send the jnbox team the two exports’ column headers](mailto:support@liangyouyiji.com?subject=Form%20and%20inbox%20handoff%20pilot). We can help map the fields, configure the sources, and walk your team through replay and missing-contact checks.

## 在自己的工作区试做

1. [注册并打开销售线索方案](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_sxJyhJlzlruj235lpyKVSi&utm_source=github&utm_medium=owned_repository&utm_campaign=sales_lead_solution_trial)，安装后绑定或新建一张专用台账。
2. 给 Agent 一份 CSV，表头包括 `source`、`account_id`、`lead_id`，并提供 `email` 或 `phone`。同一来源账户的原始线索 ID 应保持一致。每批最多 50 行。
3. 把下面的任务交给 Agent。适用的授权由工作区管理员确认。

> 请用 jnbox 查到我安装的「销售线索入库与跟进」和默认预览流程。先用这份 CSV 预览，告诉我新增、文件内重复、台账已有和缺字段的行数。在我确认后再调用入库流程，并把新增数和运行回执给我。

[查看线索归集案例](https://liangyouyiji.com/help/data-aggregation-guide#verified-multichannel-ledger)
