# Run: python3 src/build.py  -> rebuilds ../index.html from template.html, anim.svg, snips.json, tldr.html, abstract.html
import json,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t=open('template.html').read()
tldr=open('tldr.html').read()
a=open('abstract.html').read()
t=t.replace('%%ANIM%%',open('anim.svg').read()).replace('%%SNIPS%%',json.dumps(json.load(open('snips.json')),ensure_ascii=False)).replace('%%TLDR%%',tldr).replace('%%ABSTRACT%%',a)
assert '%%' not in t
open('../index.html','w').write(t)
