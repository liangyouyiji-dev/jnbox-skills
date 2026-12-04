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

## 在自己的工作区试做

1. [注册并打开销售线索方案](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_sxJyhJlzlruj235lpyKVSi&utm_source=github&utm_medium=owned_repository&utm_campaign=sales_lead_solution_trial)，安装后绑定或新建一张专用台账。
2. 给 Agent 一份 CSV，表头包括 `source`、`account_id`、`lead_id`，并提供 `email` 或 `phone`。同一来源账户的原始线索 ID 应保持一致。每批最多 50 行。
3. 把下面的任务交给 Agent。适用的授权由工作区管理员确认。

> 请用 jnbox 查到我安装的「销售线索入库与跟进」和默认预览流程。先用这份 CSV 预览，告诉我新增、文件内重复、台账已有和缺字段的行数。在我确认后再调用入库流程，并把新增数和运行回执给我。

[查看线索归集案例](https://liangyouyiji.com/help/data-aggregation-guide#verified-multichannel-ledger)
