# Review email and attachment details before creating an Odoo opportunity

Give an agent one standardized enquiry. It uses `jnbox` to assemble a review record with the email and attachment references and the source of each value. The sales reviewer can see missing fields and conflicting values before approving anything for the CRM.

The guide includes a [sample enquiry](odoo-opportunity-conflict-input.json), the [verified review output](odoo-opportunity-conflict-result.json), and the [draft Flow](odoo-opportunity-review.flow.json).

| Trial case | What the reviewer sees |
| --- | --- |
| Complete enquiry | Five field candidates, each with its email or attachment evidence. Ready for review. |
| Date disagreement | December 18 from the email and December 19 from the attachment. The contact email also needs filling in. |
| Incomplete intake | A missing attachment reference, a missing project name and an invalid date. |

## Rehearse in your workspace

1. [Open a Jnbox workspace](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fflow%3FagentTask%3Dodoo-opportunity-review&utm_source=github&utm_medium=owned_repository&utm_campaign=odoo_enquiry_review) and download the Flow and sample enquiry. Let your agent inspect the files and use `jnbox flow apply --file odoo-opportunity-review.flow.json --dry-run --strict` in that workspace.
2. Save the validated draft with `jnbox flow apply --file odoo-opportunity-review.flow.json --strict`. Use its returned Flow ID with `jnbox flow debug <flowId> --version draft --input @odoo-opportunity-conflict-input.json`. The result should show both source dates and the missing contact email.
3. Open the draft in the workbench, inspect the comparison node, and decide which fields your reviewer must confirm before the next step.

The rehearsal reads labelled email text and a structured JSON example of the attachment. Its only action is a Jnbox Python comparison node. It creates no CRM records and sends no email.

## Prepare the Odoo import after review

[Turn the approved fields into one CSV row for Odoo CRM import testing](odoo-crm-import-after-review.md). The worked example preserves the enquiry reference and the buyer deadline, and shows what the sales reviewer confirms.

## Try your own intake format with us

Use one redacted email and one standardized attachment. We can map both sources, configure intake for the feed you select, and help your sales reviewer accept the first sample. For an Odoo connection, first confirm your instance version, plan and access rights. Validate exact customer and opportunity fields in your instance with a read-only lookup, then agree on approval, a stable enquiry reference, and a sandbox test for duplicate prevention before enabling a write.

[Request help with the first enquiry](https://liangyouyiji.com/contact?service=export-inquiry&utm_source=github&utm_medium=owned_repository&utm_campaign=odoo_enquiry_review) · [Odoo 19's external API documentation](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
