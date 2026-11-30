#!/usr/bin/env python3
"""Generate a dependency-free browser regression page; serve its output over localhost."""
import argparse
from pathlib import Path

import hil


FIXTURE = '''<section id="start"><div class="section-head"><h2>判断与边界</h2></div><div class="section-body">
<p>已确认：只有完成的任务可下载。建议的自动恢复尚未实现。</p>
<details id="initial-open" open><summary>默认展开的依据</summary><p>OPEN_EVIDENCE</p></details>
<details id="initial-closed"><summary>按需核查的证据</summary><p>CLOSED_EVIDENCE</p></details>
<p><a href="#nested-target">跳入另一章的折叠证据</a> · <a href="#last">跳入最后一章</a></p>
</div></section>
<section id="mechanism"><div class="section-head"><h2>机制与异常</h2></div><div class="section-body">
<p>只有状态提交后才可用。中断后的清理时机仍待验证。</p>
<details id="target-detail"><summary>恢复依据</summary><p id="nested-target">NESTED_EVIDENCE</p></details>
<div class="table-scroll" tabindex="0" role="region" aria-label="字段对照，可横向滚动"><table><tr><th>对象</th><th>状态</th><th>条件</th><th>来源</th></tr><tr><td>任务</td><td>未完成</td><td>尚不可下载</td><td>示例约定</td></tr></table></div>
<figure class="diagram"><figcaption>API 创建任务，Worker 提交结果。</figcaption><p class="diagram-status" role="status">待加载</p><div class="diagram-canvas" hidden></div><details class="diagram-source"><summary>图示源码</summary><pre><code>flowchart LR
A[API] --&gt; B[Worker]</code></pre></details></figure>
</div></section>
<section id="last"><div class="section-head"><h2>验证与待决</h2></div><div class="section-body"><p>LAST_CHAPTER</p><aside class="callout warn"><strong>待验证</strong><p>文件写入后、状态提交前失败的恢复行为。</p></aside><pre><code>status = "pending"</code></pre></div></section>'''

# Capture generated copy payloads without touching the user's clipboard.
CAPTURE = '''<script>
window.hilCopies = [];
Object.defineProperty(navigator, 'clipboard', {configurable:true, value:{
  async write(items) {
    const entry = {};
    for (const item of items) for (const type of item.types) entry[type] = await (await item.getType(type)).text();
    window.hilCopies.push(entry);
  },
  async writeText(text) { window.hilCopies.push({'text/plain':text}); }
}});
</script>'''

HARNESS = r'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>HIL 浏览器回归</title>
<script>
window.previousPreferences={};
for(const key of ['hil-theme','hil-palette']){window.previousPreferences[key]=localStorage.getItem(key);localStorage.removeItem(key);}
</script>
<style>body{font:16px/1.6 system-ui;margin:24px;background:#e8e3dc;color:#332c29}h1{font-size:24px}li{margin:6px 0}.pass{color:#28634d}.fail{color:#a12f3d}iframe{display:block;width:1440px;height:900px;border:1px solid #6c6059;margin:20px 0;color-scheme:light}#frames{overflow:auto;max-width:100%}</style></head>
<body><h1>HIL 浏览器回归</h1><p id="status" role="status">正在运行</p><ol id="results"></ol><div id="frames">
<iframe id="live" src="fixture.html" title="交互回归"></iframe>
<iframe id="fallback" src="fixture.html" sandbox="allow-same-origin" title="无脚本降级"></iframe>
<iframe id="short" src="short.html" title="两章长文"></iframe>
<iframe id="storage-blocked" src="storage-blocked.html" title="存储不可用"></iframe></div>
<script>
(async () => {
  const live = document.querySelector('#live'), fallback = document.querySelector('#fallback'), short = document.querySelector('#short');
  const status = document.querySelector('#status');
  let failures = 0, total = 0;
  const assert = (condition, message) => { if (!condition) throw new Error(message); };
  const frame = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  const until = async predicate => {
    for (let i = 0; i < 100; i++) { if (predicate()) return; await new Promise(resolve => setTimeout(resolve, 25)); }
    throw new Error('等待页面状态超时');
  };
  const check = async (name, run) => {
    total++;
    const row = document.createElement('li');
    try { await run(); row.className = 'pass'; row.textContent = '通过：' + name; }
    catch (error) { failures++; row.className = 'fail'; row.textContent = '失败：' + name + ' — ' + error.message; }
    document.querySelector('#results').append(row);
  };
  try {
    await until(() => live.contentDocument?.querySelector('.appearance-controls')?.hidden === false);
    await until(() => fallback.contentDocument?.querySelectorAll('.section-panel').length === 3);
    let d = live.contentDocument, w = live.contentWindow;
    const chapters = () => [...d.querySelectorAll('.section-panel')];
    const click = selector => d.querySelector(selector).click();
    const details = () => [...d.querySelectorAll('details')].map(node => node.open);
    const color = token => w.getComputedStyle(d.documentElement).getPropertyValue(token).trim();
    const currentTheme = () => d.querySelector('[data-theme-toggle]').getAttribute('aria-pressed') === 'true' ? 'dark' : 'light';
    const setTheme = theme => { if(currentTheme() !== theme) click('[data-theme-toggle]'); };
    const choose = palette => { click('[data-palette-toggle]'); click(`[data-palette-choice="${palette}"]`); };
    await check('连续长文保留所有章节与作者默认展开状态', () => {
      assert(chapters().length === 3 && chapters().every(panel => !panel.hidden), '章节隐藏或丢失');
      assert(!d.querySelector('[role="tab"],[role="tablist"],[role="tabpanel"],.mode-switch'), '仍有 Tab 模式');
      assert(d.querySelector('#initial-open').open && !d.querySelector('#initial-closed').open, '覆盖作者的 open');
    });
    await check('默认蓝色、8 套具名配色，图标固定在左下角', () => {
      const choices = [...d.querySelectorAll('[data-palette-choice]')];
      assert(choices.length === 8 && choices.every(b=>b.textContent.trim()), '配色数量或名称不完整');
      assert(d.querySelector('[data-palette-choice="blue"]').getAttribute('aria-pressed') === 'true', '默认不是蓝色');
      const dock = d.querySelector('.appearance-controls'), rect = dock.getBoundingClientRect();
      assert(w.getComputedStyle(dock).position === 'fixed' && rect.left === 20 && rect.bottom < w.innerHeight, '外观控件未固定到左下角');
      assert(!d.querySelector('.toolbar [data-theme-toggle],.toolbar [data-palette-toggle],[data-theme-choice]'), '顶部仍有外观控件');
      for(const button of dock.querySelectorAll('.icon-button')) assert(button.querySelector('svg') && button.getAttribute('aria-label') && button.title, '图标缺少名称或提示');
    });
    await check('初始深浅模式跟随系统，图标可覆盖', async () => {
      const light = color('--paper'); live.style.colorScheme = 'dark'; await frame();
      assert(w.matchMedia('(prefers-color-scheme: dark)').matches && color('--paper') !== light, '未跟随系统深色');
      assert(currentTheme() === 'dark', '图标未同步系统');
      setTheme('light'); await frame(); assert(color('--paper') === light, '显式浅色失效');
      live.style.colorScheme = 'light'; setTheme('dark'); await frame();
      assert(color('--paper') !== light, '显式深色失效');
    });
    await check('配色与深浅切换不重置折叠状态或阅读位置', async () => {
      click('#initial-open summary'); click('#initial-closed summary');
      w.scrollTo({top:120,behavior:'instant'}); await frame();
      const before = JSON.stringify(details()), top = w.scrollY;
      choose('rose'); setTheme('light'); setTheme('dark'); await frame();
      assert(JSON.stringify(details()) === before && w.scrollY === top, '外观切换重置折叠或滚动位置');
    });
    await check('8 套配色分别支持亮暗模式，风险语义保持稳定', async () => {
      const choices = [...d.querySelectorAll('[data-palette-choice]')].map(b=>b.dataset.paletteChoice);
      for(const mode of ['light','dark']) {
        setTheme(mode); await frame();
        const semantic = ['--info','--good','--warn','--danger'].map(color).join('|');
        const accents = new Set(), gradients = new Set(), paper = color('--paper');
        for(const palette of choices) {
          choose(palette); await frame();
          accents.add(w.getComputedStyle(d.documentElement).getPropertyValue('--accent').trim());
          gradients.add(w.getComputedStyle(d.querySelector('.document-header')).backgroundImage);
          assert(currentTheme() === mode && color('--paper') === paper, '选配色改变了深浅模式');
          assert(['--info','--good','--warn','--danger'].map(color).join('|') === semantic, '风险语义随主题色改变');
        }
        assert(accents.size === 8 && gradients.size === 8, '存在未生效或重复的配色');
      }
      choose('emerald'); setTheme('dark');
    });
    await check('刷新后分别恢复主题色与深浅模式', async () => {
      const loaded = new Promise(resolve => live.addEventListener('load', resolve, {once:true}));
      w.location.reload(); await loaded; d = live.contentDocument; w = live.contentWindow;
      await until(() => d.querySelector('.appearance-controls')?.hidden === false);
      assert(d.documentElement.dataset.theme === 'dark' && d.documentElement.dataset.palette === 'emerald', '外观偏好未独立保存');
      assert(currentTheme() === 'dark' && d.querySelector('[data-palette-choice="emerald"]').getAttribute('aria-pressed') === 'true', '选中状态未恢复');
    });
    await check('配色弹层支持键盘关闭、焦点返回和点外部关闭', () => {
      click('[data-palette-toggle]');
      assert(!d.querySelector('[data-palette-panel]').hidden && d.activeElement.dataset.paletteChoice === 'emerald', '打开后未聚焦选中配色');
      d.dispatchEvent(new w.KeyboardEvent('keydown', {key:'Escape',bubbles:true}));
      assert(d.querySelector('[data-palette-panel]').hidden && d.activeElement === d.querySelector('[data-palette-toggle]'), 'Escape 未关闭或恢复焦点');
      click('[data-palette-toggle]'); click('h1');
      assert(d.querySelector('[data-palette-panel]').hidden, '点外部未关闭');
    });
    await check('独立展开与收起全部细节', () => {
      click('[data-action="expand"]'); assert(details().every(Boolean), '未全部展开');
      click('[data-action="collapse"]'); assert(details().every(value => !value), '未全部收起');
    });
    await check('跨章锚点只展开必要祖先，其他章节继续可见', async () => {
      click('a[href="#nested-target"]'); await until(() => w.location.hash === '#nested-target');
      assert(d.querySelector('#target-detail').open && !d.querySelector('#initial-closed').open, '折叠范围错误');
      assert(chapters().every(panel => !panel.hidden), '跳转隐藏章节');
    });
    await check('复制包含全部章节，排除闭合证据与所有控件', async () => {
      click('[data-action="collapse"]'); click('#initial-open summary'); click('[data-action="copy"]');
      await until(() => w.hilCopies.length === 1);
      const payload = w.hilCopies[0], text = payload['text/plain'], html = payload['text/html'];
      assert(text.includes('OPEN_EVIDENCE') && text.includes('LAST_CHAPTER') && !text.includes('CLOSED_EVIDENCE'), '复制范围错误');
      assert(!html.includes('class="toolbar"') && !html.includes('appearance-controls') && !html.includes('data-palette-choice'), '复制了外观或阅读控件');
    });
    await check('桌面导航固定左侧、右对齐并避开底部图标', async () => {
      live.style.width = '1440px'; await frame();
      const toc = d.querySelector('.toc'), rect = toc.getBoundingClientRect(), body = d.querySelector('.document-body').getBoundingClientRect();
      assert(w.getComputedStyle(toc).position === 'fixed' && rect.right < body.left, '导航未固定在正文左侧');
      assert(w.getComputedStyle(toc.querySelector('a')).textAlign === 'right', '目录未右对齐');
      assert(rect.bottom < d.querySelector('.appearance-controls').getBoundingClientRect().top, '目录压住外观图标');
      const top = rect.top; w.scrollBy({top:300,behavior:'instant'}); await frame();
      assert(toc.getBoundingClientRect().top === top && !toc.classList.contains('is-collapsed'), '导航随正文移动或消失');
    });
    await check('目录定位更新当前章节', async () => {
      click('.toc a[href="#last"]'); await until(() => w.location.hash === '#last');
      await until(() => d.querySelector('.toc a[href="#last"]').getAttribute('aria-current') === 'location');
      assert(chapters().every(panel => !panel.hidden), '导航隐藏正文');
    });
    await check('窄屏三个图标并排，面板留在视口内', async () => {
      live.style.width = '390px'; await frame();
      const dock = d.querySelector('.appearance-controls').getBoundingClientRect();
      const buttons = [...d.querySelectorAll('.appearance-controls>.icon-button')].map(b=>b.getBoundingClientRect());
      assert(dock.left === 16 && dock.right <= w.innerWidth && buttons.length === 3, '窄屏图标位置或数量错误');
      assert(buttons.every(b=>b.width>=44 && b.height>=44) && buttons[0].right < buttons[1].left && buttons[1].right < buttons[2].left, '图标重叠或触点过小');
      click('[data-palette-toggle]'); const picker = d.querySelector('[data-palette-panel]').getBoundingClientRect();
      assert(picker.left >= 0 && picker.right <= w.innerWidth && picker.bottom < dock.top, '配色面板溢出或覆盖图标');
      click('[data-palette-toggle]');
    });
    await check('窄屏目录默认收起，Escape 与章节链接可关闭', async () => {
      assert(d.querySelector('.toc').classList.contains('is-collapsed'), '窄屏目录未默认收起');
      const before = w.scrollY; click('.toc-fab');
      assert(!d.querySelector('.toc').classList.contains('is-collapsed'), '目录未打开');
      assert(d.querySelector('.toc').getBoundingClientRect().left === 16, '窄屏目录未保持左侧');
      d.dispatchEvent(new w.KeyboardEvent('keydown', {key:'Escape', bubbles:true}));
      assert(d.querySelector('.toc').classList.contains('is-collapsed') && w.scrollY === before, '关闭目录改变位置');
      assert(d.activeElement === d.querySelector('.toc-fab'), 'Escape 未恢复焦点');
      click('.toc-fab'); click('.toc a[href="#start"]'); await until(() => w.location.hash === '#start');
      assert(d.querySelector('.toc').classList.contains('is-collapsed'), '点章节后目录未收起');
    });
    await check('点击目录图标内部的 SVG 也能打开与关闭目录', () => {
      const icon = d.querySelector('.toc-fab svg path');
      icon.dispatchEvent(new w.MouseEvent('click', {bubbles:true}));
      assert(!d.querySelector('.toc').classList.contains('is-collapsed') && d.querySelector('.toc-fab').getAttribute('aria-expanded') === 'true', '图标内部点击被当作外部点击');
      icon.dispatchEvent(new w.MouseEvent('click', {bubbles:true}));
      assert(d.querySelector('.toc').classList.contains('is-collapsed'), '再次点击图标内部未关闭目录');
    });
    await check('配色面板和窄屏目录互斥打开', () => {
      click('.toc-fab'); click('[data-palette-toggle]');
      assert(d.querySelector('.toc').classList.contains('is-collapsed') && !d.querySelector('[data-palette-panel]').hidden, '配色未关闭目录');
      click('.toc-fab');
      assert(!d.querySelector('.toc').classList.contains('is-collapsed') && d.querySelector('[data-palette-panel]').hidden, '目录未关闭配色');
      click('.toc-fab');
    });
    await check('窄屏无整体横向溢出，宽表仍局部滚动', () => {
      assert(d.documentElement.scrollWidth <= d.documentElement.clientWidth, '页面整体横向溢出');
      const table = d.querySelector('.table-scroll');
      assert(table.scrollWidth > table.clientWidth && table.tabIndex === 0, '宽表无法局部滚动或聚焦');
    });
    await check('语义强调可区分，面板采用小圆角', () => {
      const css = w.getComputedStyle(d.querySelector('.section-panel'));
      assert(parseFloat(css.borderTopLeftRadius) <= 6, '面板圆角过大');
      assert(new Set(['--accent','--info','--good','--warn','--danger'].map(color)).size === 5, '语义颜色混同');
    });
    await check('网络阻断时保留图示说明与源码', async () => {
      await until(() => d.querySelector('.diagram').dataset.rendered === 'false');
      assert(!d.querySelector('.diagram-status').hidden && d.querySelector('.diagram-source code').textContent.includes('flowchart'), '图示降级不可读');
    });
    await check('两章文档留出导航空间，恢复桌面后目录可见', async () => {
      await until(() => short.contentDocument?.querySelector('.appearance-controls')?.hidden === false);
      const f = short.contentDocument;
      assert(f.querySelector('.toc').getBoundingClientRect().right < f.querySelector('.document-body').getBoundingClientRect().left, '两章目录覆盖正文');
      live.style.width = '1440px'; await frame();
      assert(!d.querySelector('.toc').classList.contains('is-collapsed'), '桌面目录保持隐藏');
    });
    await check('禁用脚本后目录与全部正文可读，失效控件保持隐藏', () => {
      const f = fallback.contentDocument, fw = fallback.contentWindow;
      assert([...f.querySelectorAll('.section-panel')].every(panel => fw.getComputedStyle(panel).display !== 'none'), '无脚本丢失章节');
      assert(fw.getComputedStyle(f.querySelector('.toc')).position === 'static', '无脚本目录覆盖正文');
      assert(f.querySelector('.toolbar').hidden && f.querySelector('.appearance-controls').hidden && !f.querySelector('.toc-fab'), '无脚本出现失效控件');
      assert(f.querySelector('#initial-open').open && !f.querySelector('#initial-closed').open, '默认折叠状态丢失');
    });
    await check('本地存储不可用时仍能选择配色并切换深浅模式', async () => {
      const f = document.querySelector('#storage-blocked').contentDocument;
      await until(() => f?.querySelector('.appearance-controls')?.hidden === false);
      f.querySelector('[data-palette-toggle]').click(); f.querySelector('[data-palette-choice="violet"]').click();
      const mode = f.querySelector('[data-theme-toggle]').getAttribute('aria-pressed');
      f.querySelector('[data-theme-toggle]').click();
      assert(f.documentElement.dataset.palette === 'violet' && f.querySelector('[data-theme-toggle]').getAttribute('aria-pressed') !== mode, '存储禁用阻断外观交互');
    });
    status.dataset.failures = String(failures); status.textContent = `完成：${total - failures}/${total} 通过`; status.className = failures ? 'fail' : 'pass';
  } catch(error) { status.textContent = '回归中断：' + error.message; }
  finally {
    for(const [key,value] of Object.entries(window.previousPreferences)) {
      if(value === null) localStorage.removeItem(key); else localStorage.setItem(key,value);
    }
  }
})();
</script></body></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('work/hil-browser'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    fixture = hil.build(FIXTURE, 'HIL 回归样例')
    # Deliberately reject remote modules to exercise the actual error fallback.
    fixture = fixture.replace('<head>', '<head><meta http-equiv="Content-Security-Policy" '
                              'content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'">' + CAPTURE)
    (args.output / 'fixture.html').write_text(fixture, encoding='utf-8')
    storage_blocked = fixture.replace('<head>', '<head><script>Object.defineProperty(window,"localStorage",'
                                      '{get(){throw new Error("Storage blocked for regression");}});</script>')
    (args.output / 'storage-blocked.html').write_text(storage_blocked, encoding='utf-8')
    short = hil.build('<h2>判断</h2><p>只有两个章节，也应留出目录空间。</p>'
                      '<h2>依据</h2><p>完整证据。</p>', '两章长文')
    (args.output / 'short.html').write_text(short, encoding='utf-8')
    (args.output / 'index.html').write_text(HARNESS, encoding='utf-8')
    print(args.output.resolve() / 'index.html')


if __name__ == '__main__':
    main()
