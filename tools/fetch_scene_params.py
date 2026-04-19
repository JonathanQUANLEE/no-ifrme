"""
从 BlackHole 平台获取场景 16 的完整加载参数
场景分享链接: https://engine3.bjblackhole.com/BlackHole/index.html#/shareViews/3a20b7a471de9a8b9dc6a82c3147e085
"""
import urllib.request
import urllib.error
import json
import ssl

# 禁用 SSL 验证
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE = "https://engine3.bjblackhole.com"
SCENE_SHARE_ID = "3a20b7a471de9a8b9dc6a82c3147e085"
# 带破折号格式
SCENE_SHARE_ID_DASHED = "3a20b7a4-71de-9a8b-9dc6-a82c3147e085"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json;charset=UTF-8",
    "Origin": BASE,
    "Referer": f"{BASE}/BlackHole/index.html",
}

def try_api(method, path, body=None, label=""):
    """尝试调用指定的 API"""
    url = f"{BASE}{path}"
    try:
        if body:
            data = json.dumps(body).encode("utf-8")
        else:
            data = None
        req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        content = resp.read().decode("utf-8")
        print(f"[OK] [{label}] {method} {path}")
        print(f"   Status: {resp.status}")
        print(f"   Response ({len(content)} bytes):")
        # 尝试格式化 JSON
        try:
            parsed = json.loads(content)
            formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
            # 打印前 3000 字符
            if len(formatted) > 3000:
                print(formatted[:3000])
                print(f"   ... (截断，共 {len(formatted)} 字符)")
            else:
                print(formatted)
            # 保存完整结果
            with open(f"scene_api_result_{label}.json", "w", encoding="utf-8") as f:
                json.dump(parsed, f, indent=2, ensure_ascii=False)
            print(f"   [OK] 已保存到 scene_api_result_{label}.json")
        except json.JSONDecodeError:
            print(content[:500])
        return True
    except urllib.error.HTTPError as e:
        body_text = ""
        try:
            body_text = e.read().decode("utf-8")[:200]
        except:
            pass
        print(f"[FAIL] [{label}] {method} {path} → HTTP {e.code} {e.reason}")
        if body_text:
            print(f"   Body: {body_text}")
        return False
    except Exception as e:
        print(f"[FAIL] [{label}] {method} {path} → {e}")
        return False

print("=" * 70)
print(f"场景分享 ID: {SCENE_SHARE_ID}")
print(f"场景分享 ID (带破折号): {SCENE_SHARE_ID_DASHED}")
print("=" * 70)

# ===== 尝试各种可能的 API =====

# 1. 场景分享 API (类似 openShareBim 但用于场景)
apis_to_try = [
    # GET 请求 - 直接用 shareId 作为路径
    ("GET", f"/engineweb/api/Resource/openShareScene/{SCENE_SHARE_ID}", None, "openShareScene_GET"),
    ("GET", f"/engineweb/api/Resource/openShareScene/{SCENE_SHARE_ID_DASHED}", None, "openShareScene_GET_dashed"),
    ("GET", f"/engineweb/api/Share/openShareScene/{SCENE_SHARE_ID}", None, "Share_openShareScene"),
    ("GET", f"/engineweb/api/Share/getShareInfo/{SCENE_SHARE_ID}", None, "Share_getShareInfo"),
    ("GET", f"/engineweb/api/Resource/openShareViews/{SCENE_SHARE_ID}", None, "openShareViews"),
    ("GET", f"/engineweb/api/Resource/openShareViews/{SCENE_SHARE_ID_DASHED}", None, "openShareViews_dashed"),
    ("GET", f"/engineweb/api/Share/openShareViews/{SCENE_SHARE_ID}", None, "Share_openShareViews"),
    
    # POST 请求
    ("POST", "/engineweb/api/Resource/openShareScene", {"shareId": SCENE_SHARE_ID}, "openShareScene_POST"),
    ("POST", "/engineweb/api/Resource/openShareScene", {"shareId": SCENE_SHARE_ID_DASHED}, "openShareScene_POST_dashed"),
    ("POST", "/engineweb/api/Resource/openShareViews", {"shareId": SCENE_SHARE_ID}, "openShareViews_POST"),
    ("POST", "/engineweb/api/Resource/openShareViews", {"shareId": SCENE_SHARE_ID_DASHED}, "openShareViews_POST_dashed"),
    ("POST", "/engineweb/api/Share/openShareScene", {"shareId": SCENE_SHARE_ID}, "Share_openShareScene_POST"),
    ("POST", "/engineweb/api/Share/getShareInfo", {"shareId": SCENE_SHARE_ID}, "Share_getShareInfo_POST"),
    
    # 另一种风格 - 用 sharedId
    ("POST", "/engineweb/api/Resource/openShareScene", {"sharedId": SCENE_SHARE_ID_DASHED}, "openShareScene_sharedId"),
    ("POST", "/engineweb/api/Resource/openShareViews", {"sharedId": SCENE_SHARE_ID_DASHED}, "openShareViews_sharedId"),
    
    # 场景相关的独立 API
    ("GET", f"/engineweb/api/Scene/getShareScene/{SCENE_SHARE_ID}", None, "Scene_getShareScene"),
    ("POST", "/engineweb/api/Scene/getShareScene", {"shareId": SCENE_SHARE_ID}, "Scene_getShareScene_POST"),
    ("POST", "/engineweb/api/Scene/openShare", {"shareId": SCENE_SHARE_ID}, "Scene_openShare_POST"),
    
    # BIM share API (也许场景也用同一个接口)
    ("GET", f"/engineweb/api/Resource/openShareBim/{SCENE_SHARE_ID}", None, "openShareBim_scene"),
    ("GET", f"/engineweb/api/Resource/openShareBim/{SCENE_SHARE_ID_DASHED}", None, "openShareBim_scene_dashed"),
]

found = False
for method, path, body, label in apis_to_try:
    result = try_api(method, path, body, label)
    if result:
        found = True
        print()
    
if not found:
    print("\n[WARN] 所有 API 都失败了。")
    print("请在分享页面的 DevTools Network 中找到:")
    print("1. 第一个 API 请求（不是 .js/.css 文件）")
    print("2. 复制它的完整 URL 给我")
