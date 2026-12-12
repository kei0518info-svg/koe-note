# 声ノートを組み立てる
#   python3 webbuild.py          → dist/index_web.html（GitHub Pages の「声ノート」、ログインなし）
#   python3 webbuild.py claude   → dist/claude/index.html（Claude版、Claude のアーティファクトとして公開）
# どちらも src/ の同じプログラムから作る。Claude版だけ src/claude.js を足す。
import re,subprocess,sys,os,zopfli.gzip,base64,hashlib
CLAUDE = len(sys.argv) > 1 and sys.argv[1] == 'claude'
CLAUDE_URL = open('claude_url.txt').read().strip() if os.path.exists('claude_url.txt') else '#'
def mod(f):
    s=open('src/'+f).read()
    if f=='app.js':
        ex=open('src/extra.js').read()
        ex=ex.replace('// @@CLAUDE@@', open('src/claude.js').read() if CLAUDE else '')
        s=s.replace('// @@EXTRA@@', ex)
    return re.sub(r"if \(typeof module !== 'undefined'\)[^\n]*\n",'',s)
open('/tmp/all.js','w').write('\n'.join(mod(f) for f in ['parser.js','figure.js','graph.js','ggb.js','app.js']))
subprocess.run(['npx','terser','/tmp/all.js','-c','-m','--ecma','2020','-o','/tmp/all.min.js'],check=True)
mj=open('/tmp/all.min.js').read()
h=open('src/index.html').read()
h=re.sub(r'/\*\nVOICE.*?\*/\n','',h,flags=re.S)
h=h.replace('<style>/*KATEX_CSS*/</style>','<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">')
h=h.replace('<script>/*KATEX_JS*/</script>','<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>')
a=h.index('<script>/*PARSER*/'); b=h.index('<script>/*APP*/</script>')+len('<script>/*APP*/</script>')
h=h[:a]+'<script>'+mj+'</script>'+h[b:]
if CLAUDE:
    # ログインの入口ボタンとブラウザの聞き取り（この画面ではマイクが使えない）を外す
    h=re.sub(r'\s*<a id="claudeLink"[^\n]*</a>','',h)
    h=re.sub(r'\s*<label class="tchk"><input type="checkbox" id="useSR">[^\n]*</label>','\n    <input type="checkbox" id="useSR" hidden>',h)
    h=h.replace('<title>声ノート</title>','<title>声ノート</title>\n<meta name="claude:search" content="声で数式や文章を書くノート。数式モードで話すと AI が読み上げをくみ取って数式にし、ふつうの言い方の指示でノートを操作できる。罫線のノートに文章・数式・図形・グラフ・写真・手書きを書き、ノートはアカウントに保存される。">')
    os.makedirs('dist/claude',exist_ok=True)
    open('dist/claude/index.html','w').write(h)
    print('claude', len(h))
    sys.exit()
h=h.replace('@@CLAUDE_URL@@', CLAUDE_URL)
if CLAUDE_URL == '#': h=re.sub(r'\s*<a id="claudeLink"[^\n]*</a>','',h)
open('dist/index_web.html','w').write(h)
z=zopfli.gzip.compress(h.encode(),numiterations=30)
b=base64.b64encode(z).decode()
print(len(h),len(b),hashlib.sha256(z).hexdigest(),hashlib.sha256(h.encode()).hexdigest())
n=(len(b)+16299)//16300; L=(len(b)+n-1)//n
for i in range(n): open(f'/tmp/w_{i}','w').write(b[i*L:(i+1)*L])
print('chunks',n,[hashlib.sha256(open(f'/tmp/w_{i}').read().encode()).hexdigest()[:16] for i in range(n)])
