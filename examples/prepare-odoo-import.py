"""Prepare a single Odoo CRM import row from a reviewed Jnbox result."""

import argparse
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re


FIELDS = ('requestReference', 'customerName', 'contactEmail', 'projectName', 'dueDate')
SETTLED = {'matched', 'one_source'}
UNRESOLVED = {'missing', 'conflict', 'invalid_date'}


def safe_text(value, label, max_length):
    if not isinstance(value, str) or not value.strip() or len(value) > max_length:
        raise ValueError(f'{label} must contain 1–{max_length} characters')
    value = value.strip()
    if value.startswith(('=', '+', '-', '@')) or any(ord(char) < 32 for char in value):
        raise ValueError(f'{label} contains characters unsafe in an import cell')
    return value


def prepare(review_bytes, approval):
    if approval.get('reviewSha256') != sha256(review_bytes).hexdigest():
        raise ValueError('Approval must refer to this exact review result')
    review = json.loads(review_bytes)
    if review.get('status') not in ('READY_FOR_REVIEW', 'NEEDS_REVIEW'):
        raise ValueError('Review status is unavailable')
    if not review.get('sourceMessageId') or not review.get('attachmentName'):
        raise ValueError('Retain the original message and attachment references before import')
    namespace = approval.get('sourceNamespace', '')
    if not isinstance(namespace, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{2,63}', namespace):
        raise ValueError('Choose a stable lowercase source namespace of 3–64 characters')

    review_fields = {field['field']: field for field in review['fields']}
    decisions = approval['fields']
    if len(review['fields']) != len(FIELDS) or set(review_fields) != set(FIELDS) or set(decisions) != set(FIELDS):
        raise ValueError('Provide a decision for each of the five reviewed fields')
    approved = {}
    for key in FIELDS:
        field = review_fields[key]
        decision = decisions[key]
        value = safe_text(decision.get('value'), key, 200)
        status = field['status']
        if status in SETTLED:
            if value != field['candidate']:
                raise ValueError(f'{key} differs from the reviewed candidate')
        elif status in UNRESOLVED:
            safe_text(decision.get('reason'), f'{key} resolution', 200)
        else:
            raise ValueError(f'{key} has an unsupported review status')
        approved[key] = value

    reference = approved['requestReference']
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._/-]{0,79}', reference):
        raise ValueError('Use a stable enquiry reference with 1–80 letters, digits or ._/-')
    due_date = approved['dueDate']
    if date.fromisoformat(due_date).isoformat() != due_date:
        raise ValueError('Use YYYY-MM-DD for the approved enquiry deadline')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', approved['contactEmail']):
        raise ValueError('Confirm a single contact email address')

    key = sha256(f'{namespace}\0{reference}'.encode()).hexdigest()[:32]
    return {
        'id': f'__import__.jnbox_enquiry_{key}',
        'name': approved['projectName'],
        'type': 'opportunity',
        'partner_name': approved['customerName'],
        'email_from': approved['contactEmail'],
        'description': f'Enquiry reference {reference}\nBid submission deadline {due_date}',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    parser.add_argument('approval', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        row = prepare(args.review.read_bytes(), json.loads(args.approval.read_bytes()))
        with args.output.open('x', encoding='utf-8', newline='') as output:
            writer = csv.DictWriter(output, fieldnames=list(row))
            writer.writeheader()
            writer.writerow(row)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
