"""
黑洞引擎 shareView 参数提取工具 v4
根据 cURL 示例中的路径格式，批量请求所有 shareView 的资源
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

OUTPUT_FILE = "blackhole_params_final.json"

# 从 cURL 示例中分析的固定参数
# path=3a20a1143894887c538e5f3be09ba013%2Fhugemodel%2Fhlod%5Fcache%2F0%2F3a20a1143894887c538e5f3be09ba013%2Flod0%2F0%2Ehugemblock
# 解码后：3a20a1143894887c538e5f3be09ba013/hugemodel/hlod_cache/0/3a20a1143894887c538e5f3be09ba013/lod0/0.hugemblock

def build_request_data(share_id, dir_value="url_res04"):
    """构建请求数据，使用 share_id 作为 resId"""
    # 路径格式：{resId}/hugemodel/hlod_cache/0/{resId}/lod0/0.hugemblock
    path = f"{share_id}/hugemodel/hlod_cache/0/{share_id}/lod0/0.hugemblock"
    
    encoded_path = urllib.parse.quote(path, safe='')
    encoded_dir = urllib.parse.quote(dir_value, safe='')
    
    data = (
        f"protocol=webem"
        f"&dir={encoded_dir}"
        f"&path={encoded_path}"
        f"&filetimel=0"
        f"&filetimeh=0"
        f"&packpath=unknown"
        f"&packtimel=0"
        f"&packtimeh=0"
    )
    
    return {
        "pathRaw": path,
        "data": data,
        "resId": share_id,
        "dir": dir_value
    }


def send_request(request_info):
    """发送请求并获取响应"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "Content-Type": "text/plain;charset=UTF-8",
    }
    
    try:
        response = requests.post(
            API_URL,
            headers=headers,
            data=request_info["data"].encode('utf-8'),
            timeout=30
        )
        
        content = response.content
        is_error = b"invalid" in content.lower() or content[:4] in [b'\xfe\xff\xff\xff', b'\xff\xfe\xff\xff']
        
        return {
            "success": not is_error,
            "status": response.status_code,
            "content_length": len(content),
            "content_type": response.headers.get("content-type", ""),
            "preview": response.text[:200] if not is_error else "Error response"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def main():
    print("=" * 70)
    print("黑洞引擎 shareView 参数提取工具 v4")
    print("根据 cURL 示例格式批量请求资源")
    print("=" * 70)
    
    results = []
    success_count = 0
    unique_res_ids = set()
    
    for i, url in enumerate(SHARE_VIEW_URLS, 1):
        share_id = url.split("/shareView/")[-1]
        print(f"\n[{i}/{len(SHARE_VIEW_URLS)}] 处理: {share_id}")
        
        # 构建请求
        request_info = build_request_data(share_id)
        print(f"  路径: {request_info['pathRaw'][:80]}...")
        
        # 发送请求
        response = send_request(request_info)
        
        if response["success"]:
            success_count += 1
            unique_res_ids.add(share_id)
            print(f"  ✓ 成功 - 状态码: {response['status']}, 长度: {response['content_length']}")
        else:
            print(f"  ✗ 失败 - {response.get('error', '无效响应')}")
        
        # 构建结果记录
        result = {
            "shareViewUrl": url,
            "shareId": share_id,
            "modelName": f"模型_{share_id[:8]}",  # 临时名称
            "request": {
                "resourcesAddress": API_URL,
                "method": "POST",
                "protocol": "webem",
                "dir": request_info["dir"],
                "pathRaw": request_info["pathRaw"],
                "resId": request_info["resId"],
                "filetimel": "0",
                "filetimeh": "0",
                "packpath": "unknown",
                "packtimel": "0",
                "packtimeh": "0"
            },
            "networkMeta": {
                "statusCode": response.get("status"),
                "contentType": response.get("content_type", ""),
                "capturedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "success": response["success"]
            }
        }
        
        results.append(result)
    
    # 生成摘要
    summary = "\n" + "=" * 70
    summary += "\n接入建议摘要"
    summary += "\n" + "=" * 70
    summary += f"\n\n1. 共抓到 {len(unique_res_ids)} 个唯一 resId"
    summary += f"\n   ResId 列表: {', '.join(unique_res_ids) if unique_res_ids else '无'}"
    summary += f"\n\n2. 成功: {success_count}/{len(SHARE_VIEW_URLS)}"
    summary += f"\n   失败: {len(SHARE_VIEW_URLS) - success_count}/{len(SHARE_VIEW_URLS)}"
    
    failed = [r for r in results if not r["networkMeta"]["success"]]
    if failed:
        summary += "\n\n3. 失败项及原因:"
        for item in failed:
            summary += f"\n   - {item['shareViewUrl']}"
            summary += f"\n     原因: 服务器返回错误响应（可能是路径格式不正确或资源不存在）"
    else:
        summary += "\n\n3. 无失败项"
    
    can_generate = success_count > 0
    summary += f"\n\n4. 是否满足'可用于批量生成 BlackHole SDK datasets 配置'的条件: {'是' if can_generate else '否'}"
    
    if can_generate:
        summary += "\n   ✓ 成功获取了资源参数"
    else:
        summary += "\n   ✗ 需要进一步调试路径格式"
    
    summary += "\n" + "=" * 70 + "\n"
    
    print(summary)
    
    # 保存结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    with open("blackhole_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary)
    
    print(f"\n结果已保存到: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
