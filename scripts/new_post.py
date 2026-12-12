#!/usr/bin/env python3
import argparse, datetime, re
from pathlib import Path
p=argparse.ArgumentParser(description='Create a draft article')
p.add_argument('title'); a=p.parse_args()
slug=re.sub(r'[^a-z0-9]+','-',a.title.lower()).strip('-')
if not slug: p.error('Title must contain letters or digits')
path=Path(__file__).resolve().parent.parent/'blog'/'drafts'/(slug+'.md')
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists(): p.error('Draft already exists')
import json
date=datetime.date.today().isoformat()
path.write_text('---\ntitle: '+json.dumps(a.title)+'\ndescription: ""\nauthor: Harshad Karle\ndate: '+date+'\nupdated: '+date+'\ntags: []\ndraft: true\n---\n\n',encoding='utf-8')
print(path)
