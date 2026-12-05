# Review RFQ part numbers before preparing a quote

An agent uses `jnbox` to compare structured request-for-quotation (RFQ) lines with an approved catalog snapshot. The sales reviewer sees the original part number, quantity and source row alongside each catalog candidate. The review record also carries the original message ID and the catalog version.

[Try your own BOM and catalog CSVs in the browser](https://liangyouyiji.com/help/email-attachment-automation?utm_source=github&utm_medium=owned_repository&utm_campaign=bom_review#bom-review). The preview lists matches and exceptions by row. Your files are processed on the page. You can download the structured input for an agent or request help setting up intake.

## Five example lines

| Source row | Requested part | Quantity | Review result |
| --- | --- | --- | --- |
| 2 | `DX-220-R` | 12 | Exact catalog entry `DX-220-R` |
| 3 | `BX-ALT` | 6 | Approved alias for `BX-100` |
| 4 | `PS-LEGACY` | 10 | Two catalog candidates, `PS-014-A` and `PS-014-B` |
| 5 | `DX220R` | 8 | No approved match. The exact catalog number includes hyphens. |
| 6 | `DX-220-R` | `TBD` | Part matched. Quantity needs confirmation. |

[Synthetic input](rfq-part-number-input.json) · [Verified output](rfq-part-number-result.json)

The five-row trial uses structured sample lines and a synthetic catalog. It produces a review list with three exceptions. In this trial, an open exception keeps the request in review. This stage has no connector for sending emails, computing a quote or writing to an ERP. Scanned documents, cross-manufacturer matching and ERP integration need their own acceptance checks.

## Try the quotation review in your workspace

[Sign up and open the quotation-review simulation](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_UoopsnubziO95u4ZFcIhSP&utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_self_serve). Install and initialize version 1.0.0, open the entry Flow, and use `{"exercise":"review"}` in debug mode. The workbench shows a draft reply awaiting review and a simulated ticket. This exercise uses a built-in synthetic email and needs no mailbox connection.

## Try it on one request with us

Start with a redacted RFQ or a synthetic example and a narrow, approved catalog export, such as one manufacturer's line card. We can map your columns and approved aliases, set up intake for the feed you select, and help a salesperson compare the results with the source. During handoff, we show the reviewer where to find the original lines, how to handle an ambiguous part number, and how to pause intake. Once you can repeat the review, we can scope document extraction or the ERP handoff separately using your acceptance criteria.

[Open the product's RFQ preview](https://liangyouyiji.com/help/email-attachment-automation?utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_part_review#rfq-preview) · [Request help with a one-request pilot](https://liangyouyiji.com/contact?service=export-inquiry&utm_source=github&utm_medium=owned_repository&utm_campaign=rfq_part_review)
