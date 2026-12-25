# Run: python3 src/build.py  -> rebuilds ../index.html from template.html + featured.json (+ the paper's abstract, frozen into abstract.html)
import json,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t=open('template.html').read()
tldr=open('tldr.html').read()
a=open('abstract.html').read()
t=t.replace('%%TLDR%%',tldr).replace('%%ABSTRACT%%',a).replace('%%FEATURED%%',json.dumps(json.load(open('featured.json')),ensure_ascii=False))
assert '%%' not in t
open('../index.html','w').write(t)
