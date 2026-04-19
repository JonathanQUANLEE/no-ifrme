import requests
import urllib.parse
import time
import json

# 目标 URL
API_URL = "https://engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes"

# 请求头
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0",
    "Content-Type": "text/plain;charset=UTF-8",
}

# 需要爬取的 ID 列表（shareView ID）
SHARE_VIEW_IDS = [
    "3a20a20505f017a0e995dbc7c8e75619",
    "3a20a2056be9b8edc1ffaaf89639e388",
    "3a20a205c5fd7d6ffda714af4bd33871",
    "3a20a205f78b576c6e043720bfbf583d",
    "3a20a20625d80cbee0281051d3e1769d",
    "3a20a206540f405fadfa41739eb693fb",
    "3a20a2059aefe390c985c56c4a5d3d93"
]

# 结果保存文件
OUTPUT_FILE = "crawl_results.txt"

def crawl_with_path(path_value):
    """使用指定的 path 值爬取"""
    # URL 编码路径
    encoded_path = urllib.parse.quote(path_value, safe='')
    
    data = f"protocol=webem&dir=url_res04&path={encoded_path}&filetimel=0&filetimeh=0&packpath=unknown&packtimel=0&packtimeh=0"
    
    try:
        response = requests.post(API_URL, headers=HEADERS, data=data.encode('utf-8'), timeout=30)
        
        content = response.content
        text = response.text
        
        return {
            "path": path_value,
            "status": response.status_code,
            "content_length": len(content),
            "is_binary": content[:4] == b'\xff\xfe\xff\xff' or content[:4] == b'\xfe\xff\xff\xff' or b"invalid" in content.lower(),
            "preview": text[:300] if len(text) < 1000 else text[:300] + "..."
        }
    except Exception as e:
        return {
            "path": path_value,
            "status": None,
            "error": str(e)
        }

def main():
    print("=" * 60)
    print("测试正确的 path 格式: res_skybox/depths.txt")
    print("=" * 60)
    
    # 先测试已知的正确路径
    test_path = "res_skybox/depths.txt"
    print(f"\n测试路径: {test_path}")
    result = crawl_with_path(test_path)
    
    print(f"  状态码: {result['status']}")
    print(f"  内容长度: {result['content_length']}")
    if result.get('is_binary') or result.get('error'):
        print(f"  错误: {result.get('error', '二进制/无效响应')}")
    else:
        print(f"  预览: {result['preview'][:200]}")
    
    print("\n" + "=" * 60)
    print("注意：shareView ID 和 RequestEngineRes 的 path 可能没有直接对应关系")
    print("需要从每个 shareView 页面的 Network 中获取实际的 path 值")
    print("=" * 60)
    
    # 保存测试结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump({"test": result}, f, ensure_ascii=False, indent=2)
    
    print(f"\n测试结果已保存到: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
