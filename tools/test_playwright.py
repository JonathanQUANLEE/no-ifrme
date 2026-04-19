import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print("Starting network capture...")
        
        page.on("request", lambda request: print(f"> {request.method} {request.url}"))
        page.on("response", lambda response: print(f"< {response.status} {response.url}"))
        page.on("console", lambda msg: print(f"CONSOLE: {msg.text}"))
        
        await page.goto("http://localhost:5175/")
        
        try:
            # Wait until it hangs (typically 30 seconds is enough to see the requests)
            await page.wait_for_timeout(30000)
        except Exception as e:
            print("wait error:", e)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
