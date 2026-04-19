"""
从 BlackHole 分享页面的 JS 代码中提取模型加载配置
分享页面是前端渲染的，配置嵌在 JS 里
"""
import json, urllib.request, ssl, re, sys

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

SHARE_IDS = [
    "3a20b70147d6023b6c0d19ac4f087992",
    "3a20b70a17670bda1e8f5b933fa72ea7",
    "3a20b70a42e448bdbcea55dd38361b3c",
    "3a20b70a73a1ba0c3926ed803629661f",
    "3a20b70aaa3ab1177a6ac2303edd85c2",
    "3a20b70ade85c8f0cb553f8a9b21e29f",
    "3a20b70b7cf94d2c48a9ed154380b957",
]

# Step 1: 先获取分享页面的 HTML，找到入口 JS
PAGE_URL = "https://engine3.bjblackhole.com/BlackHole/index.html"

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return resp.read()

print("=== Step 1: 获取分享页面 HTML ===")
try:
    html = fetch(PAGE_URL).decode("utf-8")
    print(f"  HTML 长度: {len(html)} 字节")
    
    # 找所有 JS 文件
    js_urls = re.findall(r'src=["\']([^"\']*\.js[^"\']*)["\']', html)
    print(f"  找到 {len(js_urls)} 个 JS 文件:")
    for js in js_urls:
        print(f"    - {js}")
except Exception as e:
    print(f"  获取失败: {e}")
    html = ""
    js_urls = []

print("\n=== Step 2: 搜索 JS 中的分享 API 逻辑 ===")
for js_path in js_urls:
    if js_path.startswith("//"):
        js_url = "https:" + js_path
    elif js_path.startswith("/"):
        js_url = "https://engine3.bjblackhole.com" + js_path
    elif js_path.startswith("http"):
        js_url = js_path
    else:
        js_url = "https://engine3.bjblackhole.com/BlackHole/" + js_path
    
    try:
        print(f"\n  正在检查: {js_url}")
        js_content = fetch(js_url).decode("utf-8", errors="replace")
        
        # 搜索关键词
        keywords = ["shareView", "shareId", "openShare", "resourceId", "resourcesAddress", "token", "projectZoneId"]
        found = []
        for kw in keywords:
            if kw in js_content:
                found.append(kw)
        
        if found:
            print(f"  >>> 包含关键词: {', '.join(found)}")
            
            # 提取包含 shareId 的代码上下文
            for match in re.finditer(r'(openShare\w*|shareView|getShare\w*)', js_content):
                start = max(0, match.start() - 100)
                end = min(len(js_content), match.end() + 200)
                context = js_content[start:end].replace("\n", " ").strip()
                print(f"  上下文: ...{context}...")
            
            # 搜索 API URL 模式
            api_patterns = re.findall(r'["\']([^"\']*(?:share|Share|resource|Resource)[^"\']*)["\']', js_content)
            if api_patterns:
                print(f"  API 路径:")
                for p in set(api_patterns[:20]):
                    if "share" in p.lower() or "resource" in p.lower():
                        print(f"    - {p}")
        else:
            print(f"  未找到关键词 ({len(js_content)} 字节)")
    except Exception as e:
        print(f"  获取失败: {e}")

print("\n=== Step 3: 检查 HTML 中的内联脚本 ===")
inline_scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
for i, script in enumerate(inline_scripts):
    if any(kw in script for kw in ["share", "resource", "token"]):
        print(f"  内联脚本 #{i+1} 包含关键词:")
        print(f"  {script[:500]}")
