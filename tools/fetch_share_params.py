"""
从 BlackHole 分享链接获取模型加载参数 - 使用正确的 API 路径
"""
import json, urllib.request, ssl, sys, re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 7个新分享链接的 shareId（带横线和不带横线两种格式）
SHARE_IDS_RAW = [
    "3a20b70147d6023b6c0d19ac4f087992",
    "3a20b70a17670bda1e8f5b933fa72ea7",
    "3a20b70a42e448bdbcea55dd38361b3c",
    "3a20b70a73a1ba0c3926ed803629661f",
    "3a20b70aaa3ab1177a6ac2303edd85c2",
    "3a20b70ade85c8f0cb553f8a9b21e29f",
    "3a20b70b7cf94d2c48a9ed154380b957",
]

def to_uuid(raw):
    """Convert 32-char hex to UUID format 8-4-4-4-12"""
    s = raw.replace("-", "")
    return f"{s[:8]}-{s[8:12]}-{s[12:16]}-{s[16:20]}-{s[20:]}"

def fetch_json(url, method="GET", body=None):
    """Make HTTP request and return JSON"""
    data = body.encode("utf-8") if body else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        },
        method=method
    )
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))

BASE = "https://engine3.bjblackhole.com/engineweb/api/autoconvert"

# 尝试多种 API 路径格式
SHARE_API_PATTERNS = [
    lambda sid: ("GET", f"{BASE}/Resource/openShareBim/{sid}"),
    lambda sid: ("GET", f"{BASE}/Resource/openShareBim/{to_uuid(sid)}"),
    lambda sid: ("POST", f"{BASE}/Resource/openShareBim", json.dumps({"shareId": to_uuid(sid)})),
    lambda sid: ("POST", f"{BASE}/Resource/openShareBim", json.dumps({"shareId": sid})),
    lambda sid: ("GET", f"{BASE}/Share/openShareBim/{sid}"),
    lambda sid: ("GET", f"{BASE}/Share/{sid}"),
    lambda sid: ("GET", f"{BASE}/Resource/{sid}"),
    lambda sid: ("GET", f"{BASE}/Resource/{to_uuid(sid)}"),
]

VIEW_MODEL_PATTERNS = [
    lambda rid: ("GET", f"{BASE}/Resource/viewDatasetModel?resourceId={rid}"),
    lambda rid: ("GET", f"{BASE}/Resource/viewDatasetModel?resourceId={to_uuid(rid)}"),
    lambda rid: ("POST", f"{BASE}/Resource/viewDatasetModel", json.dumps({"resourceId": to_uuid(rid)})),
    lambda rid: ("GET", f"{BASE}/Resource/viewDatasetModel/{rid}"),
    lambda rid: ("GET", f"{BASE}/Resource/viewDatasetModel/{to_uuid(rid)}"),
]

def try_patterns(patterns, arg, label):
    for i, pattern_fn in enumerate(patterns):
        result = pattern_fn(arg)
        method = result[0]
        url = result[1]
        body = result[2] if len(result) > 2 else None
        try:
            data = fetch_json(url, method, body)
            if data.get("isSuccess"):
                print(f"  [OK] 模式 #{i+1}: {method} {url[:80]}...")
                return data
        except urllib.error.HTTPError as e:
            if e.code != 404:
                print(f"  [{e.code}] 模式 #{i+1}: {method} {url[:80]}...")
        except Exception as e:
            pass
    return None

print("=" * 60)
print("Step 1: 探测分享信息 API 路径")
print("=" * 60)

# 用已知的 shareId 测试
test_sid = "3a20b70ade85c8f0cb553f8a9b21e29f"
share_data = try_patterns(SHARE_API_PATTERNS, test_sid, "share")

if not share_data:
    print("\n所有分享 API 模式都失败了。请检查网络连接。")
    print("尝试手动测试...")
    
    # 额外尝试更多可能的路径
    extra_urls = [
        f"{BASE}/Resource/openShareBim?shareId={test_sid}",
        f"{BASE}/Resource/openShareBim?shareId={to_uuid(test_sid)}",
        f"{BASE}/Share/openShareBim/{test_sid}",
        f"{BASE}/Share/openShareBim/{to_uuid(test_sid)}",
        f"{BASE}/Share/openShareBim?shareId={test_sid}",
        f"{BASE}/Share/openShareBim?shareId={to_uuid(test_sid)}",
        f"https://engine3.bjblackhole.com/BlackHole/api/openShareBim/{test_sid}",
        f"https://engine3.bjblackhole.com/BlackHole/api/Resource/openShareBim/{test_sid}",
        f"https://engine3.bjblackhole.com/engineweb/Resource/openShareBim/{test_sid}",
        f"https://engine3.bjblackhole.com/engineweb/Share/openShareBim/{test_sid}",
    ]
    for url in extra_urls:
        for method in ["GET", "POST"]:
            try:
                body = json.dumps({"shareId": to_uuid(test_sid)}) if method == "POST" else None
                data = fetch_json(url, method, body)
                if data.get("isSuccess"):
                    print(f"  [找到!] {method} {url}")
                    share_data = data
                    break
            except urllib.error.HTTPError as e:
                status = e.code
                if status != 404:
                    print(f"  [{status}] {method} {url}")
                    try:
                        err_body = e.read().decode("utf-8")[:300]
                        print(f"    响应: {err_body}")
                    except:
                        pass
            except Exception:
                pass
        if share_data:
            break

if share_data:
    print(f"\n分享 API 发现成功!")
    print(json.dumps(share_data, ensure_ascii=False, indent=2)[:500])
else:
    print("\n未能自动发现 API。")
    print("请将第一个请求 (3a20b70ade85c8f0cb553f8a9b21e29f) 的完整请求 URL 复制给我。")
    print("在 DevTools Network 中点击该请求 -> Headers -> Request URL")
