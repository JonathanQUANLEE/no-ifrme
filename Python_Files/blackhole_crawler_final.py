"""
黑洞引擎 shareView 参数自动提取工具
使用 Playwright 拦截网络请求，自动提取 cURL 参数
"""

import asyncio
import json
from datetime import datetime
from urllib.parse import unquote, parse_qs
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

TARGET_API = "https://engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes"

OUTPUT_FILE = "blackhole_curl_params.json"


async def extract_curl_params(browser, url, index, total):
    """提取单个 shareView 的 cURL 参数"""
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
    
    captured_data = []
    all_request_urls = []
    
    try:
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36"
        )
        
        page = await context.new_page()
        
        # 拦截所有请求
        async def on_request(request):
            all_request_urls.append(request.url)
        
        # 拦截响应
        async def on_response(response):
            all_request_urls.append(response.url)
            if TARGET_API in response.url and response.request.method == "POST":
                try:
                    post_data = response.request.post_data
                    if post_data:
                        print(f"\n  >>> 捕获到 RequestEngineRes 请求!")
                        print(f"      POST 数据: {post_data[:200]}")
                        
                        parsed = parse_qs(post_data)
                        path_raw = unquote(parsed.get("path", [""])[0])
                        packpath_raw = unquote(parsed.get("packpath", [""])[0])
                        
                        res_id = path_raw.split("/")[0] if "/" in path_raw else path_raw
                        
                        captured_data.append({
                            "protocol": parsed.get("protocol", [""])[0],
                            "dir": parsed.get("dir", [""])[0],
                            "pathRaw": path_raw,
                            "resId": res_id,
                            "filetimel": parsed.get("filetimel", ["0"])[0],
                            "filetimeh": parsed.get("filetimeh", ["0"])[0],
                            "packpath": packpath_raw,
                            "packtimel": parsed.get("packtimel", ["0"])[0],
                            "packtimeh": parsed.get("packtimeh", ["0"])[0],
                            "statusCode": response.status,
                            "contentType": response.headers.get("content-type", ""),
                            "contentLength": len(response.request.post_data) if response.request.post_data else 0,
                            "capturedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                except Exception as e:
                    print(f"      解析错误: {e}")
        
        page.on("request", on_request)
        page.on("response", on_response)
        
        # 打开页面
        print(f"  正在加载页面...")
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        
        # 等待页面初始化
        await asyncio.sleep(3)
        
        # 获取页面标题
        title = await page.title()
        result["modelName"] = title.split("]")[0].lstrip("[") if "]" in title else title
        print(f"  页面标题: {result['modelName']}")
        
        # 尝试点击目录树触发模型加载
        print(f"  尝试触发模型加载...")
        
        # 等待页面完全加载
        await asyncio.sleep(5)
        
        try:
            # 方法 1: 直接通过 JS 查找并点击目录树中的节点（忽略 visible 状态）
            print(f"  方法 1: 尝试点击目录树节点...")
            
            clicked = await page.evaluate('''() => {
                // 先尝试找到"目录树"按钮并点击打开面板
                const dirTreeBtn = Array.from(document.querySelectorAll('button, div, span')).find(
                    el => el.textContent && el.textContent.includes('目录树')
                );
                if (dirTreeBtn) {
                    dirTreeBtn.click();
                }
                
                // 等待一下让面板展开
                return new Promise(resolve => {
                    setTimeout(() => {
                        // 查找所有树节点内容（包括隐藏的）
                        const nodes = document.querySelectorAll('.el-tree-node__content');
                        if (nodes.length > 0) {
                            // 找到复选框
                            const checkbox = nodes[0].querySelector('.el-checkbox__input');
                            if (checkbox) {
                                checkbox.click();
                                resolve('checkbox');
                            } else {
                                nodes[0].click();
                                resolve('node');
                            }
                        } else {
                            resolve('none');
                        }
                    }, 1000);
                });
            }''')
            
            print(f"  点击结果: {clicked}")
            
            # 方法 2: 如果方法 1 失败，尝试通过键盘操作
            if clicked == 'none':
                print(f"  方法 2: 尝试键盘操作...")
                await page.keyboard.press('Tab')
                await asyncio.sleep(0.5)
                await page.keyboard.press('Enter')
                await asyncio.sleep(2)
                
                # 再点击
                await page.evaluate('''() => {
                    const nodes = document.querySelectorAll('.el-tree-node__content');
                    if (nodes.length > 0) {
                        nodes[0].click();
                    }
                }''')
            
            # 等待网络请求完成
            print(f"  等待模型加载和网络请求...")
            await asyncio.sleep(25)
            
        except Exception as e:
            print(f"  ⚠ 自动点击失败: {e}")
            await asyncio.sleep(10)
        
        print(f"\n  共捕获 {len(captured_data)} 个 RequestEngineRes 请求")
        print(f"  总共 {len(all_request_urls)} 个请求 URL")
        
        # 调试：显示包含 autoconvert 或 EngineRes 的 URL
        related_urls = [u for u in all_request_urls if "autoconvert" in u or "EngineRes" in u or "engineweb" in u]
        if related_urls:
            print(f"  发现的相关 URL:")
            for u in set(related_urls)[:10]:
                print(f"    - {u[:100]}")
        else:
            print(f"  未发现与 engine 相关的 API 请求")
        
        await context.close()
        
        if not captured_data:
            result["error"] = "未捕获到 RequestEngineRes 请求"
            print(f"  ✗ 未捕获到目标请求")
            return result
        
        # 优先选择 path 包含 total.xml 或 hugemodel 的请求
        priority_requests = [r for r in captured_data if "total.xml" in r["pathRaw"] or "hugemodel" in r["pathRaw"]]
        selected = priority_requests[0] if priority_requests else captured_data[0]
        
        result["request"] = {
            "resourcesAddress": TARGET_API,
            "method": "POST",
            "protocol": selected["protocol"],
            "dir": selected["dir"],
            "pathRaw": selected["pathRaw"],
            "resId": selected["resId"],
            "filetimel": selected["filetimel"],
            "filetimeh": selected["filetimeh"],
            "packpath": selected["packpath"],
            "packtimel": selected["packtimel"],
            "packtimeh": selected["packtimeh"]
        }
        
        result["networkMeta"] = {
            "statusCode": selected["statusCode"],
            "contentType": selected["contentType"],
            "capturedAt": selected["capturedAt"]
        }
        
        print(f"  ✓ 成功提取参数!")
        print(f"      resId: {selected['resId']}")
        print(f"      path: {selected['pathRaw'][:100]}")
        
    except Exception as e:
        result["error"] = str(e)
        print(f"  ✗ 失败: {e}")
    
    return result


async def main():
    print("=" * 70)
    print("黑洞引擎 shareView cURL 参数自动提取工具")
    print("使用 Playwright 拦截网络请求")
    print("=" * 70)
    print(f"\n共需处理 {len(SHARE_VIEW_URLS)} 个链接\n")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,  # 显示浏览器，方便观察
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        results = []
        success_count = 0
        unique_res_ids = set()
        
        for i, url in enumerate(SHARE_VIEW_URLS, 1):
            result = await extract_curl_params(browser, url, i, len(SHARE_VIEW_URLS))
            results.append(result)
            
            if result["request"]:
                success_count += 1
                if result["request"]["resId"]:
                    unique_res_ids.add(result["request"]["resId"])
            
            await asyncio.sleep(2)
        
        await browser.close()
    
    # 生成摘要
    summary = "\n" + "=" * 70
    summary += "\n接入建议摘要"
    summary += "\n" + "=" * 70
    summary += f"\n\n1. 共抓到 {len(unique_res_ids)} 个唯一 resId"
    summary += f"\n   ResId 列表: {', '.join(unique_res_ids) if unique_res_ids else '无'}"
    summary += f"\n\n2. 成功: {success_count}/{len(SHARE_VIEW_URLS)}"
    summary += f"\n   失败: {len(SHARE_VIEW_URLS) - success_count}/{len(SHARE_VIEW_URLS)}"
    
    failed = [r for r in results if not r["request"]]
    if failed:
        summary += "\n\n3. 失败项及原因:"
        for item in failed:
            summary += f"\n   - {item['shareId']}"
            summary += f"\n     原因: {item.get('error', '未知')}"
    else:
        summary += "\n\n3. 无失败项"
    
    can_generate = success_count > 0
    summary += f"\n\n4. 是否满足'可用于批量生成 BlackHole SDK datasets 配置'的条件: {'是' if can_generate else '否'}"
    
    if can_generate:
        summary += "\n   ✓ 成功获取了资源参数"
    else:
        summary += "\n   ✗ 需要进一步调试"
    
    summary += "\n" + "=" * 70 + "\n"
    
    print(summary)
    
    # 保存结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    with open("blackhole_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary)
    
    print(f"\n结果已保存到: {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
