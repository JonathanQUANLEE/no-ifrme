"""
黑洞引擎 shareView 参数提取工具 v3
直接使用 Cookie 进行批量请求
"""

import requests
import json
import urllib.parse
from datetime import datetime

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

API_URL = "https://engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes"

# Cookie（从 cURL 中提取）
COOKIES = "bh3_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiIxIiwiaWF0IjoxNzQ0Njk1MDAwfQ.xxxxx; other_cookie_values_here"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Content-Type": "text/plain;charset=UTF-8",
    "Referer": "https://engine3.bjblackhole.com/BlackHole/index.html",
    "Cookie": COOKIES,
}

OUTPUT_FILE = "blackhole_params.json"


def request_engine_res(path_raw, dir_value="url_res04"):
    """发送 RequestEngineRes 请求"""
    encoded_path = urllib.parse.quote(path_raw, safe='')
    encoded_dir = urllib.parse.quote(dir_value, safe='')
    
    data = f"protocol=webem&dir={encoded_dir}&path={encoded_path}&filetimel=0&filetimeh=0&packpath=unknown&packtimel=0&packtimeh=0"
    
    try:
        response = requests.post(API_URL, headers=HEADERS, data=data.encode('utf-8'), timeout=30)
        
        # 检查响应
        content = response.content
        is_error = b"invalid" in content.lower() or content[:4] in [b'\xfe\xff\xff\xff', b'\xff\xfe\xff\xff']
        
        return {
            "success": not is_error,
            "status": response.status_code,
            "content_length": len(content),
            "preview": response.text[:200] if len(response.text) > 200 else response.text,
            "content_type": response.headers.get("content-type", "")
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def main():
    print("=" * 70)
    print("黑洞引擎 shareView 参数提取工具 v3 - 使用 Cookie")
    print("=" * 70)
    
    # 测试路径（从 cURL 示例中提取）
    test_paths = [
        # 从 shareView ID 推断的可能路径格式
        "3a20a20505f017a0e995dbc7c8e75619/hugemodel/hlod_cache/0/3a20a20505f017a0e995dbc7c8e75619/lod0/0.hugemblock",
        "3a20a20505f017a0e995dbc7c8e75619/total.xml",
        "3a20a20505f017a0e995dbc7c8e75619/depths.txt",
    ]
    
    results = []
    
    print("\n测试不同路径格式...\n")
    
    for i, url in enumerate(SHARE_VIEW_URLS, 1):
        share_id = url.split("/shareView/")[-1]
        print(f"\n[{i}/{len(SHARE_VIEW_URLS)}] 测试 shareId: {share_id}")
        
        # 尝试不同的路径格式
        test_paths_for_id = [
            f"{share_id}/hugemodel/hlod_cache/0/{share_id}/lod0/0.hugemblock",
            f"{share_id}/total.xml",
            f"{share_id}/depths.txt",
            f"{share_id}/config.xml",
        ]
        
        for path in test_paths_for_id:
            print(f"  测试路径: {path[:80]}...")
            result = request_engine_res(path)
            
            if result["success"]:
                print(f"    ✓ 成功! 状态码: {result['status']}, 长度: {result['content_length']}")
                print(f"    预览: {result['preview'][:100]}")
            else:
                print(f"    ✗ 失败: {result.get('error', '无效响应')}")
        
        results.append({
            "shareViewUrl": url,
            "shareId": share_id,
            "testResults": []
        })
    
    print("\n" + "=" * 70)
    print("注意：由于路径格式不确定，建议从浏览器中获取完整的路径信息")
    print("=" * 70)


if __name__ == "__main__":
    main()
