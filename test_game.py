# Plays a full online Fishbowl game with 3 separate "phones" (browser contexts).
import asyncio, sys
from playwright.async_api import async_playwright

URL = 'http://localhost:8765/index.html'
log = []

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', headless=True)
        try:
            phones = []
            for n in ['Host', 'Bea', 'Cal']:
                ctx = await b.new_context(viewport={'width': 375, 'height': 812}, is_mobile=True, has_touch=True)
                pg = await ctx.new_page()
                pg.on('pageerror', lambda e, n=n: log.append(f'JS ERROR {n}: {e}'))
                phones.append(pg)
            host, bea, cal = phones
            await host.goto(URL)
            await host.fill('#name', 'Host')
            await host.click('[data-a=host]')
            await host.wait_for_selector('.code', timeout=15000)
            code = (await host.text_content('.code')).strip()
            log.append(f'room {code}')
            for pg, n in [(bea, 'Bea'), (cal, 'Cal')]:
                await pg.goto(URL + '#' + code)
                await pg.fill('#name', n)
                await pg.click('[data-a=join]')
            await host.wait_for_function("document.querySelectorAll('.team li').length>=3 && !document.querySelector('.team li.note')", timeout=20000)
            log.append('lobby: ' + ' | '.join([t.strip() for t in await host.locator('.team').all_inner_texts()]).replace('\n', ' '))
            await bea.wait_for_selector('.code', timeout=10000)
            # host sets 10s turns
            await host.fill('#secs', '10'); await host.dispatch_event('#secs', 'change')
            await host.fill('#per', '2'); await host.dispatch_event('#per', 'change')
            await host.wait_for_timeout(800)
            await host.click('[data-a=toWrite]')
            for i, pg in enumerate(phones):
                await pg.wait_for_selector('#s1', timeout=10000)
                await pg.fill('#s0', f'Word{i}a'); await pg.fill('#s1', f'Word{i}b')
                await pg.click('[data-a=slips]')
            await host.wait_for_function("document.body.innerText.includes('everyone is in')", timeout=10000)
            await host.click('[data-a=startGame]')
            names = {'Host': host, 'Bea': bea, 'Cal': cal}
            turn = 0
            for step in range(60):
                await host.wait_for_timeout(700)
                txt = await host.inner_text('main')
                if 'win!' in txt or 'tie!' in txt:
                    log.append('GAME OVER: ' + txt.split('\n')[1] if '\n' in txt else txt[:80]); break
                # find whose phone has an action
                for n, pg in names.items():
                    if await pg.locator('[data-a=start]').count():
                        turn += 1
                        await pg.click('[data-a=start]')
                        await pg.wait_for_selector('[data-a=got]', timeout=8000)
                        # what do others see?
                        others = [await o.inner_text('main') for o in names.values() if o is not pg]
                        log.append(f'turn {turn}: {n} giving; others see: ' + ' / '.join('Guess!' if 'Guess!' in o else 'peek' for o in others))
                        if turn == 1:
                            await pg.click('[data-a=got]'); await pg.wait_for_timeout(900)
                            await pg.wait_for_selector('[data-a=confirm]', timeout=15000)  # wait for buzzer
                            boxes = await pg.locator('[data-g]').count()
                            log.append(f'  timeout review shows {boxes} items')
                        else:
                            for _ in range(10):
                                if not await pg.locator('[data-a=got]').count(): break
                                await pg.click('[data-a=got]'); await pg.wait_for_timeout(700)
                            await pg.wait_for_selector('[data-a=confirm]', timeout=15000)
                        await pg.click('[data-a=confirm]')
                        break
                else:
                    if await host.locator('[data-a=nextRound]').count():
                        log.append('round end: ' + (await host.inner_text('.score')).replace('\n', ' '))
                        await host.click('[data-a=nextRound]')
            log.append('Cal final screen: ' + (await cal.inner_text('main'))[:120].replace('\n', ' '))
            await cal.screenshot(path='cal.png')
        finally:
            await b.close()

asyncio.run(main())
print('\n'.join(log[-30:]))
