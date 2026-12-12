#!/usr/bin/env python3
"""Build the static site with Python 3 and Pandoc 3.8+."""
import argparse, datetime, html, json, re, shutil, subprocess, sys, email.utils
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

def page(path, title, description, content, template='index', kind='website', structured=None):
    url = BASE + ('/' if path == 'index.html' else '/' + path.replace('index.html', ''))
    values = {'title': E(title + ' | Harshad Karle'), 'description': E(description, quote=True), 'canonical': E(url, quote=True), 'ogtype': kind}
    head = read('_partials/head.html')
    for k, v in values.items(): head = head.replace('{{' + k + '}}', v)
    head += '<script type="application/ld+json">' + json.dumps({'@context':'https://schema.org','@type':'Person','name':'Harshad Karle','url':BASE,'sameAs':[data('profile')['github'],data('profile')['linkedin']]}) .replace('<','\\u003c') + '</script>'
    if structured: head += '<script type="application/ld+json">'+json.dumps(structured,ensure_ascii=False).replace('<','\\u003c')+'</script>'
    header = read('_partials/header.html').replace('{{navigation}}', read('_partials/navigation.html'))
    active = '/' if path == 'index.html' else ('/'+path.split('/')[0]+'/' if '/' in path else '')
    if active == '/':
        header = header.replace('<nav aria-label="Main navigation"><a href="/">','<nav aria-label="Main navigation"><a href="/" aria-current="page">')
    elif active:
        header = header.replace('href="'+active+'">', 'href="'+active+'" aria-current="page">', 1)
    result = read(template + '_template.html')
    for k, v in {'head':head,'header':header,'footer':read('_partials/footer.html'),'content':content}.items(): result = result.replace('{{' + k + '}}', v)
    write(path, result)

def projects(items):
    return ''.join('<article class="project"><div class="meta">' + E(p['category']) + '</div><div><h3><a href="' + E('/projects/'+p['slug']+'/' if (ROOT/'projects'/ (p['slug']+'.md')).exists() else p['url'], quote=True) + '">' + E(p['title']) + ' ↗</a></h3><p>' + E(p['summary']) + '</p></div></article>' for p in items)

def section(title, body, link='', label='View all', id=''):
    return '<section class="section"'+(' id="'+E(id,quote=True)+'"' if id else '')+'><div class="section-head"><h2>' + E(title) + '</h2>' + ('<a href="' + link + '">' + E(label) + '</a>' if link else '') + '</div>' + body + '</section>'

def profile_icon(label, url, shape):
    return '<a class="profile-icon" href="'+E(url,quote=True)+'" aria-label="'+E(label,quote=True)+'" title="'+E(label,quote=True)+'"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+shape+'</svg></a>'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview-example', action='store_true', help='Show the unpublished example article locally')
    args = parser.parse_args()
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
    cvlinks = '<a class="profile-link primary" href="/cv.pdf">CV</a>' if (OUT/'cv.pdf').exists() else ''
    icons = profile_icon('Email','mailto:'+profile['email'],'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>')
    icons += profile_icon('GitHub',profile['github'],'<path d="M9 19c-4 1-4-2-5-2m10 4v-3c0-1 .2-1.6.8-2-3.5-.4-6-1.8-6-5a5 5 0 0 1 1.3-3.4 4.8 4.8 0 0 1 0-3s1-.3 3 1a10 10 0 0 1 5 0c2-1.3 3-1 3-1a5 5 0 0 1 0 3 5 5 0 0 1 1.2 3.4c0 3.2-2.5 4.6-6 5 .6.4.8 1 .8 2v3" transform="translate(-3 0)"/>')
    icons += profile_icon('LinkedIn',profile['linkedin'],'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 10v7M7 7v.1M11 17v-7m0 3c0-4 6-4 6 0v4"/>')
    icons += profile_icon('X',profile['x'],'<path d="M5 4l14 16M19 4 5 20"/>')
    intro = '<section class="intro" id="about"><img class="portrait" src="/assets/images/profile/harshad.jpg" alt="Harshad Karle" width="136" height="136"><div class="intro-text"><div><h1>Harshad Karle</h1><p class="role">AI systems and engineering</p><p class="affiliation">Pune Institute of Computer Technology</p></div><div class="profile-links">'+cvlinks+icons+'</div></div></section><div class="prose"><p>I work on AI systems, LLM inference, GPU computing and embedded intelligence, with an interest in how models run on hardware. My projects include <a href="/projects/spark/">SPARK</a>, a C++ and CUDA inference runtime for a laptop GPU, and <a href="/projects/groundwork/">Groundwork AI</a>, a multi-agent research system. I am also interested in computer vision, hardware–software integration and tools that make engineering systems easier to understand.</p><p>I am studying Electronics and Computer Engineering at PICT. I have worked at Forage AI and Thelios AI, and on multimodal semantic alignment research under Dr. Sheetal Sonawane. Outside engineering, I enjoy tabla, Hindustani classical music, history and reading.</p></div>'
    researchshort = '<article class="paper"><div class="meta">Unpublished research · PICT</div><h3>Multimodal semantic alignment</h3><p>Research on aligning visual and textual representations, supervised by Dr. Sheetal Sonawane.</p></article>'
    kmap = next(r for r in research if r['title'].startswith('Kmap Solver:'))
    researchshort += '<article class="paper"><div class="meta">'+E(kmap['status'])+'</div><h3>'+E(kmap['title'])+'</h3><p>'+E(kmap['abstract'])+'</p><div class="links">'+''.join('<a href="'+E(link['url'],quote=True)+'">'+E(link['label'])+' ↗</a>' for link in kmap['links'])+'</div></article>'
    timeline = '<ul class="timeline">'+''.join('<li><time>'+E(n['date'])+'</time><span>'+E(n['text'])+(' <a href="'+E(n['url'],quote=True)+'">'+E(n.get('link_label','Read more'))+'</a>' if n.get('url') else '')+'</span></li>' for n in news)+'</ul>'
    experience = '<ul class="timeline">'+''.join('<li><time>'+E(x['date'])+'</time><span><strong>'+E(x['role'])+'</strong><br>'+E(x['place'])+'</span></li>' for x in data('experience'))+'</ul>'
    cards = '<div class="highlights">'+''.join('<a class="highlight" href="/projects/'+E(p['slug'])+'/"><div class="highlight-image"><img src="/assets/images/projects/'+E(p['slug'])+'-preview.svg" alt="" loading="lazy"></div><div class="highlight-body"><span class="highlight-kind">'+E(p['category'])+'</span><h3>'+E(p['title'])+'</h3><p>'+E(p.get('highlight',p['summary']))+'</p></div></a>' for p in ps[:3])+'</div>'
    sidebar = '<aside class="quicklinks" aria-label="Quick links"><h2>Quick links</h2><ol>'+''.join('<li><a href="#'+anchor+'">'+label+'</a></li>' for anchor,label in [('about','About me'),('recent','Recent work'),('news','News'),('research','Research'),('writing','Writing'),('projects','Projects'),('misc','Misc')])+'</ol></aside>'
    home = '<div class="home-layout"><div class="home-content">'+intro+section('Recent work',cards,id='recent')+section('News',timeline,id='news')+section('Research',researchshort,'/research/','All research',id='research')+'{{recent_writing}}'+section('Projects',projects(ps),'/projects/','All projects',id='projects')+section('Misc','<p>Outside engineering, I enjoy tabla, Hindustani classical music, history and reading. I welcome conversations about AI systems and research.</p>','/personal/','Personal',id='misc')+'</div>'+sidebar+'</div>'
    page('projects/index.html','Projects','Selected engineering projects.','<div class="eyebrow">Selected work</div><h1>Projects</h1><p class="page-intro">Systems, tools and experiments across inference, research and hardware.</p>'+projects(ps),'projects')
    blocks = ''
    for r in research:
        blocks += '<article class="paper"><div class="meta">'+E(r['status'])+'</div><h2>'+E(r['title'])+'</h2><p>'+E(r['authors'])+(' · '+E(r['affiliation']) if r.get('affiliation') else '')+'</p><p>'+E(r['abstract'])+'</p>'
        for key,label in [('question','Research question'),('methodology','Method'),('results','Results'),('reproducibility','Reproducibility')]:
            if r.get(key): blocks += '<p><strong>'+label+':</strong> '+E(r[key])+'</p>'
        if r.get('figure'): blocks += '<figure><img src="'+E(r['figure']['src'],quote=True)+'" alt="'+E(r['figure']['alt'],quote=True)+'"><figcaption>'+E(r['figure'].get('caption',''))+'</figcaption></figure>'
        blocks += '<div class="links">'+''.join('<a href="'+E(l['url'],quote=True)+'">'+E(l['label'])+' ↗</a>' for l in r.get('links',[]))+'</div></article>'
    page('research/index.html','Research','Research and publications.','<div class="eyebrow">Questions & evidence</div><h1>Research</h1><p class="page-intro">Work on multimodal representations and tools for reasoning about digital logic.</p>'+blocks,'research')
    for p in ps:
        source = ROOT/'projects'/(p['slug']+'.md')
        if source.exists():
            page('projects/'+p['slug']+'/index.html',p['title'],p['summary'],'<article class="article"><div class="eyebrow">Project · '+E(p['category'])+'</div>'+markdown(source)+'</article>','project')
    reading = ''.join('<article class="paper"><h3>'+E(item['title'])+'</h3><p>'+E(item.get('note',''))+'</p></article>' for item in data('reading'))
    page('personal/index.html','Personal','Music, reading and curiosity.','<div class="eyebrow">Beyond the workbench</div><h1>Personal</h1><p class="page-intro">A few things I return to when I’m away from a screen.</p>'+section('Music','<p>Tabla and Hindustani classical music are part of my life outside engineering.</p>')+section('Reading & history','<p>I enjoy reading, history and following a question wherever it leads.</p>'+reading),'personal')
    page('lab/index.html','Lab','Small tools for understanding systems.',read('_partials/lab.html'),'lab')
    posts = []
    for f in sorted((ROOT/'blog').glob('*.md')):
        text = f.read_text(encoding='utf-8')
        if not text.startswith('---\n'): raise ValueError('Missing frontmatter: '+str(f))
        meta = subprocess.run(['pandoc','-f','markdown','-t','json',str(f)],capture_output=True,text=True,encoding='utf-8',check=True)
        m = json.loads(meta.stdout)['meta']
        def unpack(v):
            typ=v.get('t'); c=v.get('c','')
            if typ in ('MetaString','MetaBool','Str'): return c
            if typ=='Space': return ' '
            if typ in ('MetaInlines','MetaBlocks','Para','Plain'): return ''.join(str(unpack(x)) for x in c)
            if typ=='MetaList': return [unpack(x) for x in c]
            return ''
        def val(k,default=''): return unpack(m[k]) if k in m else default
        if val('draft',False): continue
        title, desc, date = val('title'), val('description'), val('date')
        if not title or not date: raise ValueError('Post needs title and date: '+str(f))
        datetime.date.fromisoformat(date)
        updated=val('updated',date); datetime.date.fromisoformat(updated)
        author=val('author','Harshad Karle'); tags=val('tags',[]); tags=tags if isinstance(tags,list) else [s.strip() for s in tags.split(',') if s.strip()]
        slug=f.stem; minutes=max(1,round(len(text.split())/220)); body=markdown(f)
        headings=re.findall(r'<h([23]) id="([^"]+)">(.*?)</h[23]>',body,re.S)
        toc='<nav class="toc" aria-label="Article contents"><strong>Contents</strong><ul>'+''.join('<li><a href="#'+E(id,quote=True)+'">'+label+'</a></li>' for level,id,label in headings)+'</ul></nav>' if headings else ''
        cover=val('cover',''); coverhtml='<figure><img src="'+E(cover,quote=True)+'" alt="'+E(val('cover_alt',''),quote=True)+'"></figure>' if cover else ''
        related=val('related',[]); related=related if isinstance(related,list) else [related] if related else []
        relatedhtml='<h2>Related writing</h2><ul>'+''.join('<li><a href="/writing/'+E(s,quote=True)+'/">'+E(s.replace('-',' ').title())+'</a></li>' for s in related)+'</ul>' if related else ''
        metadata=E(date)+' · Updated '+E(updated)+' · '+E(author)+' · '+str(minutes)+' min read'+(' · '+E(', '.join(tags)) if tags else '')
        structured={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'datePublished':date,'dateModified':updated,'author':{'@type':'Person','name':author},'mainEntityOfPage':BASE+'/writing/'+slug+'/'}
        page('writing/'+slug+'/index.html',title,desc,'<article class="article"><div class="meta">'+metadata+'</div><h1>'+E(title)+'</h1><p class="page-intro">'+E(desc)+'</p>'+coverhtml+toc+body+relatedhtml+'</article>','blog_post','article',structured)
        posts.append((date,title,desc,slug))
    posts.sort(reverse=True)
    recent=''.join('<article class="paper"><div class="meta">'+E(d)+'</div><h3><a href="/writing/'+E(s)+'/">'+E(t)+'</a></h3><p>'+E(desc)+'</p></article>' for d,t,desc,s in posts[:3])
    page('index.html','About','AI systems, research and engineering notes.',home.replace('{{recent_writing}}',section('Writing',recent,'/writing/','All posts',id='writing')))
    listing=''.join('<article class="paper"><div class="meta">'+E(d)+'</div><h2><a href="/writing/'+E(s)+'/">'+E(t)+'</a></h2><p>'+E(desc)+'</p></article>' for d,t,desc,s in posts)
    if args.preview_example:
        page('writing/example/index.html','Example article','A local-only example.','<article class="article"><div class="meta">Local preview · example</div><h1>Example article</h1>'+markdown(ROOT/'blog/drafts/example.md')+'</article>','blog_post')
        listing += '<article class="paper"><div class="meta">Local preview · example</div><h2><a href="/writing/example/">Example article</a></h2><p>An editable example of an article.</p></article>'
    page('writing/index.html','Writing','Technical notes and investigations.','<h1>Writing</h1>'+listing,'blog')
    page('404.html','Page not found','Page not found.','<h1>Page not found</h1><p>That address doesn’t lead anywhere here. <a href="/">Return home</a>.</p>','404')
    urls=['/','/projects/','/research/','/writing/','/lab/','/personal/']+['/projects/'+p['slug']+'/' for p in ps if (ROOT/'projects'/(p['slug']+'.md')).exists()]+['/writing/'+p[3]+'/' for p in posts]
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+u+'</loc></url>' for u in urls)+'</urlset>')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
    write('feed.xml','<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Harshad Karle</title><link>'+BASE+'/writing/</link><description>Technical writing</description>'+''.join('<item><title>'+escape(t)+'</title><link>'+BASE+'/writing/'+escape(s)+'/</link><guid>'+BASE+'/writing/'+escape(s)+'/</guid><pubDate>'+email.utils.format_datetime(datetime.datetime.fromisoformat(d).replace(tzinfo=datetime.timezone.utc))+'</pubDate><description>'+escape(desc)+'</description></item>' for d,t,desc,s in posts)+'</channel></rss>')
    write('.nojekyll','')
    subprocess.run([sys.executable,str(ROOT/'scripts/validate.py')],check=True)
    print('Built',len(urls),'pages with',version)

if __name__ == '__main__': main()
