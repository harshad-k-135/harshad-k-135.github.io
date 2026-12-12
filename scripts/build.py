#!/usr/bin/env python3
"""Build the static site with Python 3 and Pandoc 3.8+."""
import datetime, html, json, re, shutil, subprocess, sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_site'
BASE = 'https://harshad-k-135.github.io'
E = html.escape

def read(path):
    return (ROOT / path).read_text(encoding='utf-8')

def data(name):
    return json.loads(read('data/' + name + '.json'))

def write(path, text):
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding='utf-8')

def markdown(path):
    return subprocess.run(['pandoc', '--from=markdown+yaml_metadata_block+tex_math_dollars+footnotes', '--to=html5', '--mathml', '--highlight-style=pygments', '--citeproc', str(path)], check=True, text=True, encoding='utf-8', capture_output=True).stdout

def page(path, title, description, content, template='index', kind='website'):
    url = BASE + ('/' if path == 'index.html' else '/' + path.replace('index.html', ''))
    values = {'title': E(title + ' | Harshad Karle'), 'description': E(description, quote=True), 'canonical': E(url, quote=True), 'ogtype': kind}
    head = read('_partials/head.html')
    for k, v in values.items(): head = head.replace('{{' + k + '}}', v)
    head += '<script type="application/ld+json">' + json.dumps({'@context':'https://schema.org','@type':'Person','name':'Harshad Karle','url':BASE,'sameAs':[data('profile')['github'],data('profile')['linkedin']]}) .replace('<','\\u003c') + '</script>'
    header = read('_partials/header.html').replace('{{navigation}}', read('_partials/navigation.html'))
    result = read(template + '_template.html')
    for k, v in {'head':head,'header':header,'footer':read('_partials/footer.html'),'content':content}.items(): result = result.replace('{{' + k + '}}', v)
    write(path, result)

def projects(items):
    return ''.join('<article class="project"><div class="meta">' + E(p['category']) + '</div><div><h3><a href="' + E('/projects/spark/' if p['slug']=='spark' else p['url'], quote=True) + '">' + E(p['title']) + ' ↗</a></h3><p>' + E(p['summary']) + '</p></div></article>' for p in items)

def section(title, body, link='', label='View all'):
    return '<section class="section"><div class="section-head"><h2>' + E(title) + '</h2>' + ('<a href="' + link + '">' + E(label) + ' →</a>' if link else '') + '</div>' + body + '</section>'

def main():
    version = subprocess.run(['pandoc','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0]
    match = re.search(r'(\d+)\.(\d+)',version)
    if not match or tuple(map(int,match.groups())) < (3,8): raise SystemExit('Pandoc 3.8 or newer required')
    profile, ps, research, news = (data(x) for x in ('profile','projects','research','news'))
    for x in ('experience','interests','reading'): data(x)
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT/'assets',OUT/'assets')
    for pdf in ('cv.pdf','resume.pdf'):
        if (ROOT/'cv'/pdf).exists(): shutil.copy2(ROOT/'cv'/pdf,OUT/pdf)
    cvlinks = ''.join(' <a href="/'+p+'">'+label+'</a>' for p,label in [('cv.pdf','CV'),('resume.pdf','Resume')] if (OUT/p).exists())
    intro = '<div class="intro"><div><div class="eyebrow">Engineering · Research · Notes</div><h1>Harshad Karle</h1><p class="lede">I build AI systems and study what happens between a model and the hardware that runs it.</p><p>I’m an Electronics and Computer Engineering undergraduate at PICT, interested in inference, GPU computing, agentic systems and embedded intelligence. My work spans C++, CUDA, computer vision and multimodal research.</p><div class="links"><a href="'+profile['github']+'">GitHub ↗</a><a href="'+profile['linkedin']+'">LinkedIn ↗</a><a href="'+profile['x']+'">X ↗</a><a href="mailto:'+profile['email']+'">Email ↗</a>'+cvlinks+'</div></div><img class="portrait" src="/assets/images/profile/harshad.jpg" alt="Harshad Karle" width="180" height="210"></div>'
    status = '<div class="status">' + ''.join('<div><div class="section-label">'+k+'</div><p>'+E(v)+'</p></div>' for k,v in data('interests').items() if isinstance(v,str)) + '</div>'
    researchshort = '<article class="paper"><div class="meta">Unpublished research · PICT</div><h3>Multimodal semantic alignment</h3><p>Research on aligning visual and textual representations, supervised by Dr. Sheetal Sonawane.</p></article>'
    timeline = '<ul class="timeline">'+''.join('<li><time>'+E(n['date'])+'</time><span>'+E(n['text'])+'</span></li>' for n in news)+'</ul>'
    experience = '<ul class="timeline">'+''.join('<li><time>'+E(x['date'])+'</time><span><strong>'+E(x['role'])+'</strong><br>'+E(x['place'])+'</span></li>' for x in data('experience'))+'</ul>'
    home = intro+status+section('Selected projects',projects(ps[:3]),'/projects/')+section('Research',researchshort,'/research/')+section('Experience',experience)+section('Writing','<p>Notes on systems, experiments and the questions behind the work are in preparation.</p>','/writing/')+section('News',timeline)+section('A little beyond engineering','<p>Outside engineering, I’m interested in tabla, Hindustani classical music, history and reading. I welcome conversations about AI systems, GPU computing and research tools.</p>','/personal/','More about me')
    page('index.html','About','AI systems, research and engineering notes.',home)
    page('projects/index.html','Projects','Selected engineering projects.','<div class="eyebrow">Selected work</div><h1>Projects</h1><p class="page-intro">Systems, tools and experiments across inference, research and hardware.</p>'+projects(ps),'projects')
    blocks = ''
    for r in research:
        blocks += '<article class="paper"><div class="meta">'+E(r['status'])+'</div><h2>'+E(r['title'])+'</h2><p>'+E(r['authors'])+'</p><p>'+E(r['abstract'])+'</p><p>'+E(r.get('methodology',''))+'</p>'+''.join('<a href="'+E(l['url'],quote=True)+'">'+E(l['label'])+' ↗</a>' for l in r['links'])+'</article>'
    page('research/index.html','Research','Research and publications.','<div class="eyebrow">Questions & evidence</div><h1>Research</h1><p class="page-intro">Work on multimodal representations and tools for reasoning about digital logic.</p>'+blocks,'research')
    page('projects/spark/index.html','SPARK','A native inference runtime for a laptop GPU.','<article class="article"><div class="eyebrow">Project · Inference systems</div>'+markdown(ROOT/'projects/spark.md')+'</article>','project')
    page('personal/index.html','Personal','Music, reading and curiosity.','<div class="eyebrow">Beyond the workbench</div><h1>Personal</h1><p class="page-intro">A few things I return to when I’m away from a screen.</p>'+section('Music','<p>Tabla and Hindustani classical music are part of my life outside engineering.</p>')+section('Reading & history','<p>I enjoy reading, history and following a question wherever it leads.</p>'),'personal')
    page('lab/index.html','Lab','Small tools for understanding systems.','<div class="eyebrow">Interactive notes</div><h1>Lab</h1><p class="page-intro">Small models for thinking through engineering. These are estimates, not benchmark results.</p><section class="section"><h2>KV-cache estimate</h2><div class="viz" data-kv><p>Illustrative decoder: 32 layers, 8 KV heads, head width 128, two tensors, FP16. Real models can differ.</p><label>Context tokens <input type="number" min="1" max="131072" value="2048"></label> <output aria-live="polite"></output></div><p>Memory = tokens × layers × KV heads × head width × 2 (keys and values) × bytes per element. This ignores overhead and non-attention state.</p></section>','lab')
    posts = []
    for f in sorted((ROOT/'blog').glob('*.md')):
        text = f.read_text(encoding='utf-8')
        if not text.startswith('---\n'): raise ValueError('Missing frontmatter: '+str(f))
        meta = subprocess.run(['pandoc','-f','markdown','-t','json',str(f)],capture_output=True,text=True,encoding='utf-8',check=True)
        m = json.loads(meta.stdout)['meta']
        def val(k,default=''):
            v=m.get(k,{}); return v.get('c',default) if v.get('t') in ('MetaString','MetaBool') else ''.join(x.get('c',' ') for x in v.get('c',[]) if x.get('t') in ('Str','Space'))
        if val('draft',False): continue
        title, desc, date = val('title'), val('description'), val('date')
        if not title or not date: raise ValueError('Post needs title and date: '+str(f))
        datetime.date.fromisoformat(date)
        slug=f.stem; minutes=max(1,round(len(text.split())/220))
        page('writing/'+slug+'/index.html',title,desc,'<article class="article"><div class="meta">'+E(date)+' · '+str(minutes)+' min read</div><h1>'+E(title)+'</h1><p class="page-intro">'+E(desc)+'</p>'+markdown(f)+'</article>','blog_post','article')
        posts.append((date,title,desc,slug))
    posts.sort(reverse=True)
    listing=''.join('<article class="paper"><div class="meta">'+E(d)+'</div><h2><a href="/writing/'+E(s)+'/">'+E(t)+'</a></h2><p>'+E(desc)+'</p></article>' for d,t,desc,s in posts) or '<p>Long-form notes are in preparation. Drafts will appear here when ready.</p>'
    page('writing/index.html','Writing','Technical notes and investigations.','<div class="eyebrow">Technical notebook</div><h1>Writing</h1><p class="page-intro">Experiments, implementation notes and open questions.</p>'+listing,'blog')
    page('404.html','Page not found','Page not found.','<h1>Page not found</h1><p>That address doesn’t lead anywhere here. <a href="/">Return home</a>.</p>','404')
    urls=['/','/projects/','/projects/spark/','/research/','/writing/','/lab/','/personal/']+['/writing/'+p[3]+'/' for p in posts]
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+u+'</loc></url>' for u in urls)+'</urlset>')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
    write('feed.xml','<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Harshad Karle</title><link>'+BASE+'/writing/</link><description>Technical writing</description>'+''.join('<item><title>'+escape(t)+'</title><link>'+BASE+'/writing/'+escape(s)+'/</link><guid>'+BASE+'/writing/'+escape(s)+'/</guid><description>'+escape(desc)+'</description></item>' for d,t,desc,s in posts)+'</channel></rss>')
    write('.nojekyll','')
    subprocess.run([sys.executable,str(ROOT/'scripts/validate.py')],check=True)
    print('Built',len(urls),'pages with',version)

if __name__ == '__main__': main()
