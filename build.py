import re,base64,os
d='package/dist/'
css=open(d+'katex.min.css').read()
def rep(m):
    name=m.group(1)
    b=base64.b64encode(open(d+'fonts/'+name+'.woff2','rb').read()).decode()
    return 'src:url(data:font/woff2;base64,'+b+') format("woff2")'
css=re.sub(r'src:url\(fonts/([\w-]+)\.woff2\) format\("woff2"\),url\(fonts/[\w-]+\.woff\) format\("woff"\),url\(fonts/[\w-]+\.ttf\) format\("truetype"\)',rep,css)
assert 'fonts/' not in css, 'font replace failed'
js=open(d+'katex.min.js').read()
def mod(f):
    s=open('src/'+f).read()
    if f=='app.js': s=s.replace('// @@EXTRA@@', open('src/extra.js').read())
    s=re.sub(r"if \(typeof module !== 'undefined'\)[^\n]*\n",'',s)
    assert '</script' not in s
    return s
h=open('src/index.html').read()
for k,v in [('/*KATEX_CSS*/',css),('/*KATEX_JS*/',js),('/*PARSER*/',mod('parser.js')),('/*FIGURE*/',mod('figure.js')),('/*GRAPH*/',mod('graph.js')),('/*GGB*/',mod('ggb.js')),('/*APP*/',mod('app.js'))]:
    h=h.replace(k,v.replace('\\','\\\\') if False else v,1)
os.makedirs('dist',exist_ok=True)
open('dist/koe-note.html','w').write(h)
print(len(h))
