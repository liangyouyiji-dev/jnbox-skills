import json
from datetime import datetime
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


OUTLOOK_HOSTS = {'outlook.office.com', 'outlook.office365.com', 'outlook.live.com'}
WINDOWS_ZONES = {'China Standard Time': 'Asia/Shanghai', 'UTC': 'UTC'}
STEPS = {
    'overdue': '打开原邮件核对进展，决定今天需要联系谁。',
    'today': '打开原邮件，核对今天要交付的内容和负责的人。',
    'upcoming': '核对负责人和截止日，决定何时安排处理。',
    'noDueDate': '从原邮件核对下一步，并补一个跟进日期。',
    'reviewDueDate': '打开原邮件确认原始截止时间和时区。',
}


def normalise_datetime(value, assumed_zone=None):
    value = re.sub(r'\.(\d+)(?=$|Z$|[+-]\d{2}:\d{2}$)', lambda match: '.' + (match[1] + '000000')[:6], value)
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.utcoffset() is not None:
        return stamp
    if assumed_zone:
        zone = ZoneInfo(WINDOWS_ZONES.get(assumed_zone, assumed_zone))
        return stamp.replace(tzinfo=zone)
    raise ValueError('No UTC offset or time zone provided')


def verified_link(raw):
    try:
        url = urlsplit(raw)
        if url.scheme == 'https' and url.hostname in OUTLOOK_HOSTS and not (url.username or url.password or url.port not in (None, 443)):
            return raw
    except ValueError:
        pass
    return ''


def due_day(flag, local_zone):
    due = flag.get('dueDateTime')
    if due is None:
        return '', 'noDueDate'
    try:
        return normalise_datetime(due['dateTime'], due['timeZone']).astimezone(local_zone).date().isoformat(), ''
    except (TypeError, ValueError, KeyError, ZoneInfoNotFoundError):
        return '', 'reviewDueDate'


def build_digest(request):
    local_zone = ZoneInfo(WINDOWS_ZONES.get(request['timeZone'], request['timeZone']))
    today = normalise_datetime(request['asOf']).astimezone(local_zone).date().isoformat()
    messages = [message for page in request['pages'] for message in page['value']]
    unique = {}
    for message in messages:
        identifier = message['id']
        if identifier in unique and unique[identifier] != message:
            raise ValueError('Conflicting copies of the same message in the supplied pages')
        unique[identifier] = message

    groups = {name: [] for name in STEPS}
    skipped = {'complete': 0, 'notFlagged': 0, 'missingOrUnknownFlag': 0}
    for message in unique.values():
        flag = message.get('flag') or {}
        state = flag.get('flagStatus')
        if state != 'flagged':
            skipped[state if state in ('complete', 'notFlagged') else 'missingOrUnknownFlag'] += 1
            continue
        date, group = due_day(flag, local_zone)
        if not group:
            group = 'overdue' if date < today else 'today' if date == today else 'upcoming'
        groups[group].append({'id': message['id'], 'subject': message.get('subject') or '（无主题）',
                              'dueDate': date, 'outlookLink': verified_link(message.get('webLink') or ''),
                              'suggestion': STEPS[group]})
    for rows in groups.values():
        rows.sort(key=lambda item: (item['dueDate'], item['id']))
    return {'date': today, 'scanned': len(messages), 'duplicates': len(messages) - len(unique),
            'flagged': sum(len(rows) for rows in groups.values()), 'skipped': skipped, 'groups': groups}


if __name__ == '__main__':
    from pathlib import Path
    import sys
    sample = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    print(json.dumps(build_digest(sample), ensure_ascii=False, indent=2))
