#!/usr/bin/env python3
"""Check generated local references and fragments."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import sys
root = Path(__file__).resolve().parent.parent / '_site'
errors=[]
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        for k in ('href','src'):
            if k in a: self.links.append(a[k])
pages={}
for path in root.rglob('*.html'):
    parser=Parser(); parser.feed(path.read_text(encoding='utf-8')); pages[path]=parser
for path,parser in pages.items():
    for link in parser.links:
        u=urlsplit(link)
        if u.scheme or u.netloc or link.startswith('//'): continue
        target=(root/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (path.parent/unquote(u.path) if u.path else path)
        if target.is_dir(): target=target/'index.html'
        target=target.resolve()
        if not target.is_relative_to(root.resolve()) or not target.exists(): errors.append(f'{path.relative_to(root)}: {link}')
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids: errors.append(f'{path.relative_to(root)}: missing fragment {link}')
if errors:
    print('\n'.join(errors)); sys.exit(1)
print(f'Validated local links in {len(pages)} HTML files')
