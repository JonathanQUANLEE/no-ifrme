import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': 1400, 'height': 900})
        await page.goto('http://127.0.0.1:5175/?dataSource=platform', wait_until='domcontentloaded')
        await page.wait_for_timeout(95000)
        before = await page.evaluate("""() => {
          const el = document.elementFromPoint(window.innerWidth / 2, window.innerHeight / 2);
          const cam = window.BlackHole3D?.Camera?.getCamLocate?.();
          return {
            tag: el?.tagName || null,
            id: el?.id || null,
            cls: el?.className || null,
            camPos: cam?.camPos || null,
            camRotate: cam?.camRotate || null,
          };
        }""")
        await page.mouse.move(700, 380)
        await page.mouse.down()
        await page.mouse.move(880, 440, steps=20)
        await page.mouse.up()
        await page.wait_for_timeout(1500)
        after = await page.evaluate("""() => {
          const cam = window.BlackHole3D?.Camera?.getCamLocate?.();
          return {
            camPos: cam?.camPos || null,
            camRotate: cam?.camRotate || null,
          };
        }""")
        print({'before': before, 'after': after})
        await browser.close()

asyncio.run(main())
