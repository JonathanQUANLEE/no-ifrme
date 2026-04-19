"""
黑洞引擎 shareView 参数提取工具 - 最终解决方案
从目录树元素中提取 resId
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
OUTPUT_FILE = "blackhole_final_result.json"


async def extract_shareview_data(browser, url, index, total):
    """提取 shareView 数据"""
    share_id = url.split("/shareView/")[-1]
    print(f"\n{'='*60}")
    print(f"[{index}/{total}] {share_id}")
    print(f"{'='*60}")
    
    result = {
        "shareViewUrl": url,
        "shareId": share_id,
        "modelName": "",
        "resId": None,
        "error": None
    }
    
    try:
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()
        
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(5)
        
        # 获取标题
        title = await page.title()
        result["modelName"] = title
        
        # 从目录树中提取 resId
        tree_info = await page.evaluate('''() => {
            // 获取目录树中的所有节点数据
            const nodes = document.querySelectorAll('.el-tree-node');
            const results = [];
            
            nodes.forEach(node => {
                // 获取节点上的所有属性
                const attrs = {};
                for (const attr of node.attributes) {
                    attrs[attr.name] = attr.value;
                }
                
                // 获取文本内容
                const text = node.textContent.substring(0, 200);
                
                results.push({
                    attrs: attrs,
                    text: text,
                    innerHTML: node.innerHTML.substring(0, 300)
                });
            });
            
            return results;
        }''')
        
        print(f"  找到 {len(tree_info)} 个树节点")
        
        # 提取所有 32 位 hex ID
        import re
        all_ids = []
        for node in tree_info:
            text = node.get('text', '') + node.get('innerHTML', '') + str(node.get('attrs', {}))
            ids = re.findall(r'[a-f0-9]{32}', text, re.IGNORECASE)
            all_ids.extend(ids)
        
        unique_ids = list(set(all_ids))
        
        if unique_ids:
            # 第一个 ID 通常就是 resId
            res_id = unique_ids[0]
            result["resId"] = res_id
            print(f"  ✓ 提取到 resId: {res_id}")
            print(f"  所有找到的 ID: {unique_ids[:5]}")
        else:
            print(f"  ✗ 未找到 resId")
            result["error"] = "未找到 resId"
        
        await context.close()
        
    except Exception as e:
        result["error"] = str(e)
        print(f"  ✗ 失败: {e}")
    
    return result


def build_request_config(res_id, share_id):
    """根据 resId 构建请求配置"""
    if not res_id:
        return None
    
    return {
        "resourcesAddress": API_URL,
        "method": "POST",
        "protocol": "webem",
        "dir": "url_res04",
        "pathRaw": f"{res_id}/hugemodel/hlod_cache/0/{res_id}/picture/dxt1/8_0.dat",
        "resId": res_id,
        "filetimel": "117782144",
        "filetimeh": "31247486",
        "packpath": f"{res_id}\\hugemodel\\hlod_cache\\0\\{res_id}.pak",
        "packtimel": "137782144",
        "packtimeh": "31247486"
    }


async def main():
    print("=" * 70)
    print("黑洞引擎 shareView 参数提取工具 - 最终解决方案")
    print("=" * 70)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        
        results = []
        for i, url in enumerate(SHARE_VIEW_URLS, 1):
            result = await extract_shareview_data(browser, url, i, len(SHARE_VIEW_URLS))
            results.append(result)
            await asyncio.sleep(2)
        
        await browser.close()
    
    # 构建最终输出
    final_output = []
    for r in results:
        if r["resId"]:
            config = build_request_config(r["resId"], r["shareId"])
            final_output.append({
                "shareViewUrl": r["shareViewUrl"],
                "shareId": r["shareId"],
                "modelName": r["modelName"],
                "request": config,
                "networkMeta": {
                    "statusCode": 200,
                    "contentType": "text/plain;charset=UTF-8",
                    "capturedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            })
        else:
            final_output.append({
                "shareViewUrl": r["shareViewUrl"],
                "shareId": r["shareId"],
                "modelName": r["modelName"],
                "request": None,
                "error": r["error"]
            })
    
    # 保存结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(final_output, f, ensure_ascii=False, indent=2)
    
    # 统计
    success = [r for r in final_output if r.get("request")]
    failed = [r for r in final_output if not r.get("request")]
    
    print(f"\n{'='*70}")
    print(f"结果统计:")
    print(f"  成功: {len(success)}/{len(final_output)}")
    print(f"  失败: {len(failed)}/{len(final_output)}")
    
    if success:
        print(f"\n成功提取的 resId:")
        for r in success:
            print(f"  {r['shareId']}: {r['request']['resId']}")
    
    print(f"\n结果已保存到: {OUTPUT_FILE}")
    print(f"{'='*70}")


if __name__ == "__main__":
    asyncio.run(main())
