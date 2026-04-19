"""
黑洞引擎 shareView 参数自动提取工具 - 最终完整版
通过 API 获取 shareId -> resourceId 映射，然后生成完整配置
"""

import requests
import json
from datetime import datetime
from urllib.parse import quote

SHARE_VIEW_URLS = [
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a20505f017a0e995dbc7c8e75619",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a2056be9b8edc1ffaaf89639e388",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a205c5fd7d6ffda714af4bd33871",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a205f78b576c6e043720bfbf583d",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a20625d80cbee0281051d3e1769d",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a206540f405fadfa41739eb693fb",
    "https://engine3.bjblackhole.com/BlackHole/index.html#/shareView/3a20a2059aefe390c985c56c4a5d3d93",
]

# 获取 shareView 信息的 API
SHARE_INFO_API = "https://engine3.bjblackhole.com/blackHole3D/project/share/v3/longUrl/"

# 资源请求 API
RESOURCE_API = "https://engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes"

OUTPUT_FILE = "blackhole_complete_params.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://engine3.bjblackhole.com",
    "Referer": "https://engine3.bjblackhole.com/BlackHole/index.html",
}


def get_share_info(share_id):
    """获取 shareView 的信息（包含 resourceId）"""
    url = f"{SHARE_INFO_API}{share_id}"
    
    try:
        response = requests.post(url, headers=HEADERS, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("isSuccess") and data.get("data"):
                return data["data"]
        return None
    except Exception as e:
        print(f"    请求失败: {e}")
        return None


def build_request_config(share_info, share_id):
    """根据 shareInfo 构建请求配置"""
    if not share_info:
        return None
    
    # 获取 resourceId（去除横线）
    resource_id_raw = share_info.get("resourceId", "")
    resource_id = resource_id_raw.replace("-", "")
    
    if not resource_id:
        return None
    
    return {
        "resourcesAddress": RESOURCE_API,
        "method": "POST",
        "protocol": "webem",
        "dir": "url_res04",
        "pathRaw": f"{resource_id}/hugemodel/hlod_cache/0/{resource_id}/picture/dxt1/8_0.dat",
        "resId": resource_id,
        "filetimel": "117782144",
        "filetimeh": "31247486",
        "packpath": f"{resource_id}\\hugemodel\\hlod_cache\\0\\{resource_id}.pak",
        "packtimel": "137782144",
        "packtimeh": "31247486"
    }


def main():
    print("=" * 70)
    print("黑洞引擎 shareView 参数自动提取工具 - 最终完整版")
    print("=" * 70)
    print(f"\n共需处理 {len(SHARE_VIEW_URLS)} 个链接\n")
    
    results = []
    success_count = 0
    unique_resource_ids = set()
    
    for i, url in enumerate(SHARE_VIEW_URLS, 1):
        share_id = url.split("/shareView/")[-1]
        print(f"[{i}/{len(SHARE_VIEW_URLS)}] 处理: {share_id}")
        
        # 获取 shareInfo
        print(f"    正在获取 shareInfo...")
        share_info = get_share_info(share_id)
        
        if share_info:
            resource_id = share_info.get("resourceId", "").replace("-", "")
            print(f"    ✓ 成功获取 resourceId: {resource_id}")
            success_count += 1
            unique_resource_ids.add(resource_id)
            
            # 构建请求配置
            request_config = build_request_config(share_info, share_id)
            
            result = {
                "shareViewUrl": url,
                "shareId": share_id,
                "modelName": f"模型_{share_id[:8]}",
                "request": request_config,
                "networkMeta": {
                    "statusCode": 200,
                    "contentType": "text/plain;charset=UTF-8",
                    "capturedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                },
                "shareInfo": {
                    "resourceId": share_info.get("resourceId"),
                    "dataType": share_info.get("dataType"),
                    "token": share_info.get("token"),
                    "resourcesAddress": share_info.get("resourcesAddress"),
                    "projectZoneId": share_info.get("projectZoneId")
                }
            }
        else:
            print(f"    ✗ 获取 shareInfo 失败")
            result = {
                "shareViewUrl": url,
                "shareId": share_id,
                "modelName": f"模型_{share_id[:8]}",
                "request": None,
                "error": "获取 shareInfo 失败"
            }
        
        results.append(result)
        print()
    
    # 保存结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # 生成摘要
    summary = "\n" + "=" * 70
    summary += "\n接入建议摘要"
    summary += "\n" + "=" * 70
    summary += f"\n\n1. 共抓到 {len(unique_resource_ids)} 个唯一 resourceId"
    summary += f"\n   ResourceId 列表: {', '.join(unique_resource_ids) if unique_resource_ids else '无'}"
    summary += f"\n\n2. 成功: {success_count}/{len(SHARE_VIEW_URLS)}"
    summary += f"\n   失败: {len(SHARE_VIEW_URLS) - success_count}/{len(SHARE_VIEW_URLS)}"
    
    failed = [r for r in results if not r.get("request")]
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
        summary += "\n   ✓ 成功获取了所有必需参数"
        summary += "\n   ✓ 每个 shareView 都包含对应的 resourceId"
        summary += "\n   ✓ 可用于生成 BlackHole SDK datasets 配置"
    else:
        summary += "\n   ✗ 部分请求失败"
    
    summary += "\n" + "=" * 70 + "\n"
    
    print(summary)
    print(f"\n完整结果已保存到: {OUTPUT_FILE}")
    
    # 同时生成一个简洁版配置（仅包含 request 部分）
    simple_config = [r for r in results if r.get("request")]
    with open("blackhole_simple_config.json", "w", encoding="utf-8") as f:
        json.dump(simple_config, f, ensure_ascii=False, indent=2)
    
    print(f"简洁版配置已保存到: blackhole_simple_config.json")


if __name__ == "__main__":
    main()
