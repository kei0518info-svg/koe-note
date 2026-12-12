import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':1100,'height':850}, accept_downloads=True); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/koe-note.html'); await pg.wait_for_timeout(600)
        k=pg.evaluate
        L=lambda: k("JSON.stringify(window.__koe.doc.lines.map(l=>(l.style?JSON.stringify(l.style):'')+(l.block?'['+l.block.kind+']':l.items.map(i=>i.kind==='text'?i.chunks.join(''):'{'+i.toks.map(t=>t.raw).join('')+'}').join('|'))))")
        async def say(t):
            await pg.fill('#kb',t); await pg.press('#kb','Enter'); await pg.wait_for_timeout(250)
            return await k("document.getElementById('msg').textContent")
        print(await k("document.getElementById('noteName').textContent"))
        await say('二次関数のまとめ'); print(await say('見出しにして'))
        print(await say('改行')); await say('問1 頂点を求めよ。'); await say('改行'); await say('答えは3です。')
        print(await say('前の行へ'), await k("JSON.stringify(__koe.caret)"))
        print(await say('行の先頭へ'), await k("JSON.stringify(__koe.caret)"))
        await say('【大事】')
        print(await say('この行に下線を引いて'))
        print(await say('赤にして'))
        print(await say('問1へ移動'), await k("JSON.stringify(__koe.caret)"))
        print(await say('答えはの後ろへ移動'), await k("JSON.stringify(__koe.caret)"))
        print(await say('1文字消して'))
        print(await say('字下げ'))
        print(await say('区切り線'))
        print(await say('ノートの最後へ'))
        print(await L())
        print(await say('名前を二次関数にして'), await k("document.getElementById('noteName').textContent"))
        print(await say('新しいノート 英語'), await k("document.getElementById('noteName').textContent"), await L())
        await say('This is a pen.')
        print(await say('二次関数のノートを開いて'), await L())
        print(await say('ノート一覧'), await k("[...document.querySelectorAll('.nopen')].map(b=>b.textContent)"))
        await k("document.getElementById('notesPanel').hidden=true")
        async with pg.expect_download() as dl:
            print(await say('ファイルに保存して'))
        d=await dl.value; path=await d.path(); print('download', d.suggested_filename, len(open(path).read()))
        # handwriting
        print(await say('手書き'))
        box=await pg.locator('.k-pic.sel .picsvg').bounding_box()
        await pg.mouse.move(box['x']+20,box['y']+20); await pg.mouse.down(); await pg.mouse.move(box['x']+120,box['y']+80,steps=8); await pg.mouse.up()
        print(await say('赤ペン'))
        await pg.mouse.move(box['x']+50,box['y']+100); await pg.mouse.down(); await pg.mouse.move(box['x']+200,box['y']+100,steps=8); await pg.mouse.up()
        print(await k("JSON.stringify(__koe.doc.lines.filter(l=>l.block&&l.block.kind==='pic').map(l=>l.block.strokes.map(s=>s.c+':'+s.p.length)))"))
        print(await say('けす'), await k("__koe.doc.lines.find(l=>l.block&&l.block.kind==='pic').block.strokes.length"))
        await pg.screenshot(path='t11.png')
        print(await say('おわり'))
        # photo
        await pg.set_input_files('#photoIn','t8.png'); await pg.wait_for_timeout(800)
        print(await k("document.getElementById('msg').textContent"))
        await pg.wait_for_timeout(600)
        # reload persists?
        await pg.reload(); await pg.wait_for_timeout(1000)
        print('after reload', await k("document.getElementById('noteName').textContent"), (await L())[:300])
        # import
        await k("document.getElementById('notesPanel').hidden=false")
        await pg.set_input_files('#fileIn', path); await pg.wait_for_timeout(800)
        print('import', await k("document.getElementById('noteName').textContent"))
        print(errs); await b.close()
asyncio.run(main())
