"""
黑洞引擎 shareView 参数提取工具 - 直接从页面 JS 中提取参数
"""

import asyncio
import json
from datetime import datetime
from playwright.async_api import async_playwright

SHARE_VIEW_URLS = [
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a20505f017a0e995dbc7c8e75619",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a2056be9b8edc1ffaaf89639e388",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a205c5fd7d6ffda714af4bd33871",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a205f78b576c6e043720bfbf583d",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a20625d80cbee0281051d3e1769d",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a206540f405fadfa41739eb693fb",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a2059aefe390c985c56c4a5d3d93",
]

API_URL = "https://engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes"
OUTPUT_FILE = "blackhole_params_from_js.json"


async def extract_from_js(browser, url, index, total):
    """从页面 JavaScript 中提取参数"""
    share_id = url.split("/shareView/")[-1]
    print(f"\n{'='*60}")
    print(f"[{index}/{total}] 处理: {share_id}")
    print(f"{'='*60}")
    
    result = {
        "shareViewUrl": url,
        "shareId": share_id,
        "modelName": None,
        "request": None,
        "networkMeta": None,
        "error": None
    }
    
    try:
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        page = await context.new_page()
        
        # 打开页面
        print(f"  正在加载页面...")
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(5)
        
        # 获取页面标题
        title = await page.title()
        result["modelName"] = title.split("]")[0].lstrip("[") if "]" in title else title
        print(f"  页面标题: {result['modelName']}")
        
        # 从 JavaScript 中提取所有可能的配置
        print(f"  正在提取页面配置...")
        
        config = await page.evaluate('''() => {
            // 尝试从 window 对象中提取配置
            const configs = {};
            
            // 查找所有可能包含配置的全局变量
            for (const key in window) {
                if (key.toLowerCase().includes('config') || 
                    key.toLowerCase().includes('share') || 
                    key.toLowerCase().includes('model') ||
                    key.toLowerCase().includes('engine') ||
                    key.toLowerCase().includes('blackhole') ||
                    key.toLowerCase().includes('bh')) {
                    try {
                        const val = window[key];
                        if (val && typeof val === 'object' && !Array.isArray(val)) {
                            configs[key] = JSON.parse(JSON.stringify(val).substring(0, 500));
                        }
                    } catch(e) {}
                }
            }
            
            return configs;
        }''')
        
        print(f"  找到 {len(config)} 个可能的配置对象")
        
        # 尝试从 localStorage/sessionStorage 中提取
        storage_data = await page.evaluate('''() => {
            const data = {};
            try {
                for (let i = 0; i < localStorage.length; i++) {
                    const key = localStorage.key(i);
                    data['localStorage_' + key] = localStorage.getItem(key).substring(0, 200);
                }
            } catch(e) {}
            try {
                for (let i = 0; i < sessionStorage.length; i++) {
                    const key = sessionStorage.key(i);
                    data['sessionStorage_' + key] = sessionStorage.getItem(key).substring(0, 200);
                }
            } catch(e) {}
            return data;
        }''')
        
        print(f"  找到 {len(storage_data)} 个存储项")
        
        # 尝试点击目录树并提取点击后页面的状态
        print(f"  尝试点击目录树并提取状态...")
        
        await page.evaluate('''() => {
            const nodes = document.querySelectorAll('.el-tree-node__content');
            if (nodes.length > 0) {
                const cb = nodes[0].querySelector('.el-checkbox__input');
                if (cb) cb.click();
            }
        }''')
        
        await asyncio.sleep(10)
        
        # 再次提取配置
        config_after_click = await page.evaluate('''() => {
            const configs = {};
            for (const key in window) {
                if (key.toLowerCase().includes('scene') || 
                    key.toLowerCase().includes('resource') || 
                    key.toLowerCase().includes('dataset') ||
                    key.toLowerCase().includes('resid')) {
                    try {
                        const val = window[key];
                        if (val && typeof val === 'object') {
                            configs[key] = JSON.parse(JSON.stringify(val).substring(0, 500));
                        }
                    } catch(e) {}
                }
            }
            return configs;
        }''')
        
        print(f"  点击后找到 {len(config_after_click)} 个配置对象")
        
        # 尝试通过 XHR 拦截获取数据
        print(f"\n  页面配置提取完成")
        
        # 保存原始数据用于分析
        result["debugInfo"] = {
            "config": list(config.keys())[:10],
            "storage": list(storage_data.keys())[:10],
            "configAfterClick": list(config_after_click.keys())[:10]
        }
        
        await context.close()
        
    except Exception as e:
        result["error"] = str(e)
        print(f"  ✗ 失败: {e}")
    
    return result


async def main():
    print("=" * 70)
    print("黑洞引擎 shareView 参数提取工具 - 从 JS 提取")
    print("=" * 70)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        
        results = []
        for i, url in enumerate(SHARE_VIEW_URLS, 1):
            result = await extract_from_js(browser, url, i, len(SHARE_VIEW_URLS))
            results.append(result)
            await asyncio.sleep(2)
        
        await browser.close()
    
    # 保存结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n结果已保存到: {OUTPUT_FILE}")
    print("\n注意: 由于 shareView 页面不直接调用 RequestEngineRes API，")
    print("建议从编辑模式页面获取 cURL 参数，然后手动替换 resId")


if __name__ == "__main__":
    asyncio.run(main())
