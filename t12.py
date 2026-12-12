# Claude版のテスト（window.claude をにせものに置きかえて確かめる）
import asyncio, json
from playwright.async_api import async_playwright
MOCK = r"""
(() => {
  const store = window.__seed ? JSON.parse(window.__seed) : {};
  window.__store = store; window.__dl = []; window.__ai = [];
  const snapOf = (id, o) => ({ id, exists: !!o, data: () => o ? JSON.parse(JSON.stringify(o)) : undefined, metadata: { fromCache: false } });
  const coll = (path, filt) => ({
    where: (f, op, v) => coll(path, [f, v]),
    get: async () => {
      const docs = Object.keys(store).filter(k => k.startsWith(path + '/') && k.slice(path.length + 1).indexOf('/') < 0)
        .filter(k => !filt || store[k][filt[0]] === filt[1]).map(k => snapOf(k.slice(path.length + 1), store[k]));
      return { docs, empty: !docs.length, size: docs.length, metadata: { fromCache: false } };
    },
    doc: (id) => docRef(path + '/' + id)
  });
  const docRef = (p) => ({
    set: async (o) => { if (JSON.stringify(o).length > 262144) throw { code: 'invalid_argument', message: 'too big' }; store[p] = JSON.parse(JSON.stringify(o)); },
    get: async () => snapOf(p.split('/').pop(), store[p]),
    delete: async () => { delete store[p]; }
  });
  const db = { collection: (p) => coll(p), doc: (p) => docRef(p) };
  const user = { id: async () => 'u1' };
  const sample = async (input, opts) => {
    window.__ai.push(typeof input === 'string' ? input.slice(-80) : input);
    await new Promise(r => setTimeout(r, 300));
    if (opts && opts.tools) {
      const T = Object.fromEntries(opts.tools.map(t => [t.name, t]));
      if (input.includes('2行目の最後に')) {
        await T.command.execute({ text: 'ノートの最初へ' });
        await T.command.execute({ text: '次の行' });
        await T.command.execute({ text: '行の最後へ' });
        await T.write_math.execute({ latex: 'x=3' });
        return { text: '2行目の最後に x=3 を書きました。' };
      }
      if (input.includes('赤く')) { await T.command.execute({ text: '赤に' }); return { text: 'この行を赤にしました。' }; }
      return { text: 'わかりませんでした' };
    }
    if (input.includes('にぶんのいち')) return { text: '$\\frac{1}{2}x^2$' };
    if (input.includes('ぜったい')) return { text: '\\left| x-1 \\right| < 2' };
    return { text: 'x' };
  };
  const downloads = { save: async (r) => { window.__dl.push([r.filename, String(r.data).length]); return { status: 'saved' }; } };
  const caps = { db, user, sample, downloads };
  window.claude = { use: async (n) => { await new Promise(r => setTimeout(r, 200)); return caps[n] || null; } };
})();
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def page(seed=None):
            ctx = await b.new_context(viewport={'width': 1100, 'height': 850})
            await ctx.route('https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/**', lambda r: r.fulfill(path='package/dist/' + r.request.url.split('/dist/')[1]))
            await ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body='', content_type='text/css'))
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            if seed: await pg.add_init_script('window.__seed=' + json.dumps(seed))
            await pg.add_init_script(MOCK)
            await pg.goto('http://localhost:8765/claude/index.html'); await pg.wait_for_timeout(1500)
            return pg, errs
        pg, errs = await page()
        k = pg.evaluate
        async def say(t, w=250):
            await pg.fill('#kb', t); await pg.press('#kb', 'Enter'); await pg.wait_for_timeout(w)
            return await k("document.getElementById('msg').textContent")
        L = lambda: k("JSON.stringify(__koe.doc.lines.map(l=>l.block?'['+l.block.kind+']':l.items.map(i=>i.kind==='text'?i.chunks.join(''):'{'+(i.tex||i.toks.map(t=>t.raw).join(''))+'}').join('|')))")
        print('msg', await k("document.getElementById('msg').textContent"))
        print('name', await k("document.getElementById('noteName').textContent"), 'chip', await k("document.getElementById('aiChip').textContent"))
        print('link gone', await k("!document.getElementById('claudeLink')"))
        await say('二次関数のまとめ'); await say('改行')
        await say('数式モード')
        await say('にぶんのいち えっくす にじょう', 100)
        print('before AI', await L())
        await pg.wait_for_timeout(700)
        print('after AI', await L())
        print(await say('AI、2行目の最後に x=3 と書いて', 1200), await L())
        print(await say('AI、この行を赤くして', 1000), await k("JSON.stringify(__koe.doc.lines.map(l=>l.style||null))"))
        await say('文章モード'); await say('ぜったいち えっくすひくいち しょうなり に');
        await say('数式モード'); await say('ぜったいち えっくすひくいち しょうなり に', 900)
        print('abs', await L())
        print(await say('ファイルに保存', 400), await k('JSON.stringify(__dl)'))
        print(await say('印刷', 400), await k('JSON.stringify(__dl)'))
        print(await say('手書き'))
        await say('おわり')
        await pg.set_input_files('#photoIn', '/tmp/c12src.png'); await pg.wait_for_timeout(800)
        print(await say('名前を 数学 にして', 600))
        await pg.wait_for_timeout(800)
        store = await k('JSON.stringify(__store)')
        print('store keys', list(json.loads(store).keys()))
        print('errors', errs)
        # 別の端末（新しいブラウザ）で開く
        pg2, errs2 = await page(store)
        print('device2 name', await pg2.evaluate("document.getElementById('noteName').textContent"))
        print('device2 lines', await pg2.evaluate("JSON.stringify(__koe.doc.lines.map(l=>l.block?'['+l.block.kind+']':l.items.map(i=>i.kind==='text'?i.chunks.join(''):'{'+(i.tex||'')+'}').join('|')))"))
        await pg2.screenshot(path='/tmp/c12.png')
        print('errors2', errs2)
        await b.close()
asyncio.run(main())
