"""Prepare a draft payload and compare the same draft's returned article locally."""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit


class ArticleMarkup(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = set()
        self.image_urls = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        if tag == 'img':
            self.image_urls.append(dict(attrs).get('src', ''))


def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))


def prepare(args):
    html = args.html.read_text()
    if not args.title.strip() or not args.cover.strip() or not html.strip():
        raise ValueError('需要标题、非空 HTML 正文和同一公众号的封面素材 ID。')
    article = {'title': args.title, 'content': html, 'thumb_media_id': args.cover}
    if args.source_url is not None:
        url = urlsplit(args.source_url)
        port = url.port
        if (url.scheme not in ('http', 'https') or not url.hostname
                or url.username is not None or port == 0
                or any(char.isspace() or char == '\\' for char in args.source_url)):
            raise ValueError('阅读原文需要一个完整的 http 或 https 链接。')
        article['content_source_url'] = args.source_url
    emit({'Body': {'articles': [article]}})
    return 0


def compare(args):
    ordered = json.loads(args.input.read_text())['Body']['articles']
    envelope = json.loads(args.readback.read_text())
    response = envelope.get('result', {}).get('Body', {})
    returned = response.get('news_item', [])
    if envelope.get('success') is not True or response.get('errcode', 0) != 0 or len(ordered) != 1 or len(returned) != 1:
        raise ValueError('需要一次成功的单篇草稿详情回读，以及创建时用的单篇请求。')
    before = ordered[0]
    after = returned[0]
    before_html = before['content']
    after_html = after.get('content')
    if not isinstance(after_html, str) or not after_html.strip():
        raise ValueError('详情结果中没有可比对的正文 HTML。请在已获授权的公众号草稿箱继续核对。')
    before_markup = ArticleMarkup(before_html)
    after_markup = ArticleMarkup(after_html)
    fields = {key: before[key] == after.get(key) for key in ('title', 'thumb_media_id', 'content')}
    if 'content_source_url' in before:
        fields['content_source_url'] = before['content_source_url'] == after.get('content_source_url')
    emit({'fieldsUnchanged': fields,
          'beforeHtmlSha256': sha256(before_html.encode()).hexdigest(),
          'afterHtmlSha256': sha256(after_html.encode()).hexdigest(),
          'tagsAbsentAfterReadback': sorted(before_markup.tags - after_markup.tags),
          'imageUrlsUnchanged': before_markup.image_urls == after_markup.image_urls})
    return 0 if all(fields.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    write = modes.add_parser('prepare')
    write.add_argument('html', type=Path)
    write.add_argument('--title', required=True)
    write.add_argument('--cover', required=True)
    write.add_argument('--source-url', help='公众号稿件底部的「阅读原文」链接')
    write.set_defaults(run=prepare)
    read = modes.add_parser('compare')
    read.add_argument('input', type=Path)
    read.add_argument('readback', type=Path)
    read.set_defaults(run=compare)
    args = parser.parse_args()
    try:
        return args.run(args)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.exit(2, f'{error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
