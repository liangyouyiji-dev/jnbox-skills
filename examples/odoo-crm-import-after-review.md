# Prepare one reviewed enquiry for Odoo CRM import

An agent uses `jnbox` to prepare a review record from the email and its attachment. The sales reviewer confirms the values and resolves discrepancies. This example turns that accepted record into one CSV row your team can open in Odoo's import tester.

Use the [verified sample review](odoo-opportunity-conflict-result.json), the [example approval](odoo-approval-example.json), and the [CSV preparation script](prepare-odoo-import.py). The sample approval supplies the missing contact email and selects December 19 after a simulated buyer confirmation. For a live enquiry, use the date and email your reviewer actually confirms.

    python3 prepare-odoo-import.py odoo-opportunity-conflict-result.json odoo-approval-example.json enquiry-import.csv

The [generated sample](odoo-opportunity-import-preview.csv) uses the CRM fields listed below. The script reads two local files and creates a new CSV. It checks that the approval refers to the exact review result and requires a reason wherever the review found a missing, invalid, or conflicting value.

| CSV column | Odoo CRM field |
| --- | --- |
| `id` | External ID |
| `name` | Opportunity |
| `type` | Type, Opportunity |
| `partner_name` | Company Name |
| `email_from` | Email |
| `description` | Notes, including the enquiry reference and buyer's bid deadline |

Open the CRM list in your Odoo test environment, select **Import records**, map the columns, and click **Test**. The existing contact and company can be matched in that environment before using the accepted values in a quotation. Odoo uses **Expected Closing** for the sales forecast, so the sample keeps the buyer's bid deadline in **Notes**. If your team has a dedicated deadline field, review that mapping together.

Keep the same source namespace and approved enquiry reference when correcting an existing enquiry. The same inputs produce the same External ID. Test the import and any repeat in your own Odoo environment before confirming the import. We verified the same approved CSV with the native Import Records module in an isolated Odoo 19 Community database. The preview matched all six columns. **Test** left zero opportunities. The first import created one. A committed replay resolved the same External ID to the original opportunity, preserving sales-managed Expected Closing and Expected Revenue. The bid deadline remained in Notes.

## Odoo 19 社区版导入实测

把锦囊匣的复核结果交给销售确认，再从原样例生成 CSV。Odoo 预览匹配了全部六列，测试导入后留下零条商机，正式导入生成一条，重复导入仍回到同一条商机。销售已经填写的预计成交日和预计收入保持，询盘截止日期留在备注。本次使用本机隔离数据库和合成来件，真实邮箱、Odoo 客户实例权限及提案生成需各自验收。 [Odoo 19 实测回执](odoo-crm-import-verification.json)

We can help you map one redacted email and attachment, choose how your team confirms unknown details, and run the first import test together. [Request help with the first enquiry](https://liangyouyiji.com/contact?service=export-inquiry&utm_source=github&utm_medium=odoo_import&utm_campaign=odoo_enquiry_review) · [Odoo import documentation](https://www.odoo.com/documentation/19.0/applications/essentials/export_import_data.html)
