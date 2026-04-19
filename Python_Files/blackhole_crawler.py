"""
黑洞引擎 shareView 参数提取工具 v2
使用 Playwright 自动化抓取 Network 请求中的关键参数
改进版：自动点击目录树触发模型加载
"""

import asyncio
import json
from datetime import datetime
from urllib.parse import unquote, parse_qs
from playwright.async_api import async_playwright

# shareView 链接列表
SHARE_VIEW_URLS = [
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a20505f017a0e995dbc7c8e75619",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a2056be9b8edc1ffaaf89639e388",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a205c5fd7d6ffda714af4bd33871",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a205f78b576c6e043720bfbf583d",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a20625d80cbee0281051d3e1769d",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a206540f405fadfa41739eb693fb",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a2059aefe390c985c56c4a5d3d93",
]

# 目标 API URL
TARGET_API = "https://engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes"

OUTPUT_FILE = "blackhole_params.json"


async def extract_share_view_params(browser, url, index, total):
    """提取单个 shareView 的参数"""
    share_id = url.split("/shareView/")[-1]
    print(f"\n[{index}/{total}] 正在抓取: {share_id}")
    print(f"      URL: {url}")
    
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
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0"
        )
        
        page = await context.new_page()
        
        # 存储捕获的请求
        captured_requests = []
        all_urls = []
        
        # 监听所有网络请求
        async def on_response(response):
            request_url = response.url
            all_urls.append(request_url)
            
            # 检查是否为目标 API
            if TARGET_API in request_url and response.request.method == "POST":
                print(f"      ✓ 发现目标请求!")
                try:
                    post_data = response.request.post_data
                    if post_data:
                        print(f"      POST 数据: {post_data[:150]}")
                        parsed_data = parse_qs(post_data)
                        
                        path_raw = parsed_data.get("path", [None])[0]
                        if path_raw:
                            path_raw = unquote(path_raw)
                        
                        res_id = None
                        if path_raw:
                            res_id = path_raw.split("/")[0] if "/" in path_raw else path_raw
                        
                        captured_requests.append({
                            "protocol": parsed_data.get("protocol", [None])[0],
                            "dir": parsed_data.get("dir", [None])[0],
                            "pathRaw": path_raw,
                            "resId": res_id,
                            "filetimel": parsed_data.get("filetimel", [None])[0],
                            "filetimeh": parsed_data.get("filetimeh", [None])[0],
                            "packpath": parsed_data.get("packpath", [None])[0],
                            "packtimel": parsed_data.get("packtimel", [None])[0],
                            "packtimeh": parsed_data.get("packtimeh", [None])[0],
                            "statusCode": response.status,
                            "contentType": response.headers.get("content-type", ""),
                            "capturedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "isTotalXml": "total.xml" in (path_raw or "")
                        })
                        print(f"      ✓ 解析成功: path={path_raw}")
                except Exception as e:
                    print(f"      ⚠ 解析失败: {e}")
        
        page.on("response", on_response)
        
        # 打开页面
        print(f"      正在加载页面...")
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        
        # 等待初始加载
        await asyncio.sleep(5)
        
        # 获取页面标题
        title = await page.title()
        model_name = title.split("]")[0].lstrip("[") if "]" in title else title
        result["modelName"] = model_name
        print(f"      页面标题: {model_name}")
        
        # 尝试点击目录树中的复选框来加载模型
        print(f"      尝试点击目录树触发模型加载...")
        
        # 等待目录树加载
        await asyncio.sleep(3)
        
        # 尝试查找并点击目录树中的节点
        try:
            # 先关闭可能存在的目录树面板的 X 按钮
            close_btn = await page.query_selector(".directory-tree .close-btn, [class*='close'], .el-icon-close")
            if close_btn:
                await close_btn.click()
                await asyncio.sleep(1)
            
            # 等待目录树出现
            await page.wait_for_selector(".el-tree-node", timeout=10000)
            
            # 尝试点击树节点的标签部分（visible 区域）
            labels = await page.query_selector_all(".el-tree-node__label, .el-tree-node__content")
            if labels:
                print(f"      找到 {len(labels)} 个树节点标签，点击第一个...")
                await labels[0].click(force=True)  # force=True 强制点击
                print(f"      已点击树节点，等待模型加载...")
                await asyncio.sleep(15)
            else:
                # 尝试点击复选框的可见部分
                checkboxes = await page.query_selector_all(".el-checkbox__input, .el-checkbox__label")
                if checkboxes:
                    print(f"      找到复选框，点击第一个...")
                    await checkboxes[0].click(force=True)
                    await asyncio.sleep(15)
        except Exception as e:
            print(f"      ⚠ 自动点击失败: {e}")
            print(f"      尝试使用 JavaScript 点击...")
            try:
                # 使用 JavaScript 点击第一个树节点
                await page.evaluate('''() => {
                    const node = document.querySelector('.el-tree-node__content');
                    if (node) node.click();
                }''')
                print(f"      已通过 JS 点击，等待模型加载...")
                await asyncio.sleep(15)
            except Exception as e2:
                print(f"      ⚠ JS 点击也失败: {e2}")
                await asyncio.sleep(5)
        
        # 调试输出
        print(f"      共捕获 {len(all_urls)} 个请求")
        api_urls = [u for u in all_urls if "autoconvert" in u or "EngineRes" in u]
        if api_urls:
            print(f"      发现的相关 API 请求:")
            for api_url in api_urls[:5]:
                print(f"        - {api_url[:120]}")
        else:
            print(f"      未发现目标 API 请求")
        
        await context.close()
        
        # 处理结果
        if not captured_requests:
            result["error"] = "未捕获到 RequestEngineRes 请求"
            print(f"      ✗ 未捕获到目标请求")
            return result
        
        # 优先选择包含 total.xml 的请求
        total_xml_requests = [r for r in captured_requests if r.get("isTotalXml")]
        selected_request = total_xml_requests[0] if total_xml_requests else captured_requests[0]
        
        result["request"] = {
            "resourcesAddress": TARGET_API,
            "method": "POST",
            "protocol": selected_request["protocol"],
            "dir": selected_request["dir"],
            "pathRaw": selected_request["pathRaw"],
            "resId": selected_request["resId"],
            "filetimel": selected_request["filetimel"],
            "filetimeh": selected_request["filetimeh"],
            "packpath": selected_request["packpath"],
            "packtimel": selected_request["packtimel"],
            "packtimeh": selected_request["packtimeh"]
        }
        
        result["networkMeta"] = {
            "statusCode": selected_request["statusCode"],
            "contentType": selected_request["contentType"],
            "capturedAt": selected_request["capturedAt"]
        }
        
        print(f"      ✓ 成功提取参数: resId={selected_request['resId']}")
        
    except Exception as e:
        result["error"] = str(e)
        print(f"      ✗ 抓取失败: {e}")
    
    return result


async def main():
    print("=" * 70)
    print("黑洞引擎 shareView 参数提取工具 v2")
    print("=" * 70)
    print(f"\n共需抓取 {len(SHARE_VIEW_URLS)} 个链接")
    print("正在启动浏览器...\n")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,  # 显示浏览器窗口
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-features=IsolateOrigins,site-per-process"
            ]
        )
        
        results = []
        success_count = 0
        fail_count = 0
        failed_urls = []
        unique_res_ids = set()
        
        for i, url in enumerate(SHARE_VIEW_URLS, 1):
            result = await extract_share_view_params(browser, url, i, len(SHARE_VIEW_URLS))
            results.append(result)
            
            if result["request"]:
                success_count += 1
                if result["request"]["resId"]:
                    unique_res_ids.add(result["request"]["resId"])
            else:
                fail_count += 1
                failed_urls.append({
                    "url": url,
                    "reason": result["error"]
                })
            
            await asyncio.sleep(3)
        
        await browser.close()
    
    # 保存结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # 生成摘要
    summary = "\n" + "=" * 70
    summary += "\n接入建议摘要"
    summary += "\n" + "=" * 70
    summary += f"\n\n1. 共抓到 {len(unique_res_ids)} 个唯一 resId"
    summary += f"\n   ResId 列表: {', '.join(unique_res_ids) if unique_res_ids else '无'}"
    summary += f"\n\n2. 成功: {success_count}/{len(SHARE_VIEW_URLS)}"
    summary += f"\n   失败: {fail_count}/{len(SHARE_VIEW_URLS)}"
    
    if failed_urls:
        summary += "\n\n3. 失败项及原因:"
        for item in failed_urls:
            summary += f"\n   - {item['url']}"
            summary += f"\n     原因: {item['reason']}"
    else:
        summary += "\n\n3. 无失败项"
    
    can_generate = success_count > 0 and all(
        r["request"] and r["request"]["resId"] and r["request"]["dir"]
        for r in results if r["request"]
    )
    
    summary += f"\n\n4. 是否满足'可用于批量生成 BlackHole SDK datasets 配置'的条件: {'是' if can_generate else '否'}"
    
    if can_generate:
        summary += "\n   ✓ 所有成功抓取的请求都包含必需的 resId 和 dir 参数"
    else:
        summary += "\n   ✗ 部分请求缺少必需参数，无法直接用于生成配置"
    
    summary += "\n" + "=" * 70 + "\n"
    
    print(summary)
    print(f"\n完整结果已保存到: {OUTPUT_FILE}")
    
    with open("blackhole_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary)


if __name__ == "__main__":
    asyncio.run(main())
