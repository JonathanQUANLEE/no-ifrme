"""
1. Fetch tokens for all 7 models via longUrl
2. Test if model data (total.xml) is actually accessible
3. Generate final config for demo_script.js
"""
import urllib.request, urllib.error, json, ssl, http.cookiejar

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE = "https://engine3.bjblackhole.com"
SHARE_IDS = [
    "3a20b70147d6023b6c0d19ac4f087992",  # 06-消防水池
    "3a20b70a17670bda1e8f5b933fa72ea7",  # 05-检化验室
    "3a20b70a42e448bdbcea55dd38361b3c",  # 04-消防泵房
    "3a20b70a73a1ba0c3926ed803629661f",  # 03-散装平方仓
    "3a20b70aaa3ab1177a6ac2303edd85c2",  # 02-提升塔
    "3a20b70ade85c8f0cb553f8a9b21e29f",  # 01-浅圆仓
    "3a20b70b7cf94d2c48a9ed154380b957",  # 0-场布
]

cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(cookie_jar),
    urllib.request.HTTPSHandler(context=ctx)
)

def api_post(path, body=None, headers=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("User-Agent", "Mozilla/5.0")
    req.add_header("Accept", "application/json, text/plain, */*")
    req.add_header("Origin", BASE)
    req.add_header("Referer", f"{BASE}/BlackHole/index.html")
    if data:
        req.add_header("Content-Type", "application/json;charset=UTF-8")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    resp = opener.open(req, timeout=20)
    return json.loads(resp.read().decode("utf-8"))

def fetch_url(url):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "Mozilla/5.0")
    try:
        resp = opener.open(req, timeout=15)
        data = resp.read()
        return resp.status, len(data), data[:500]
    except urllib.error.HTTPError as e:
        return e.code, 0, b""
    except Exception as e:
        return 0, 0, str(e).encode()

# Step 1: Get all model tokens and resourceIds
print("=== Step 1: Fetch tokens for all 7 models ===")
models = []
for sid in SHARE_IDS:
    try:
        result = api_post(f"/blackHole3D/project/share/v3/longUrl/{sid}")
        if result.get("isSuccess"):
            d = result["data"]
            rid = d.get("resourceId", "").replace("-", "")
            model = {
                "shareId": sid,
                "resourceId": d.get("resourceId", ""),
                "resId": rid,
                "token": d.get("token", ""),
                "resourcesAddress": d.get("resourcesAddress", ""),
                "commonUrl": d.get("commonUrl", ""),
                "projectZoneId": d.get("projectZoneId", ""),
            }
            models.append(model)
            print(f"  [{len(models)}] resId={rid}, token={model['token'][:20]}...")
    except Exception as e:
        print(f"  [FAIL] {sid}: {e}")

print(f"\nTotal models: {len(models)}")

# Step 2: Test if total.xml is accessible
print("\n=== Step 2: Test total.xml accessibility ===")
for m in models[:2]:  # Test first 2
    rid = m["resId"]
    base_addr = m["resourcesAddress"]
    # Try different dirs
    for d in ["url_res04", "url_res03", "url_res01"]:
        url = f"{base_addr}?dir={d}&path={rid}/total.xml"
        status, size, preview = fetch_url(url)
        is_xml = b"<" in preview and b">" in preview
        print(f"  resId={rid[:12]}... dir={d}: status={status}, size={size}, isXML={is_xml}")
        if is_xml:
            print(f"    Preview: {preview[:200].decode('utf-8', errors='replace')}")
            m["dir"] = d  # Remember the correct dir
            break

# Step 3: Generate final config
print("\n=== Step 3: Generate final config ===")
final_configs = []
for i, m in enumerate(models):
    rid = m["resId"]
    d = m.get("dir", "url_res04")
    config = {
        "modelName": f"model_{i+1}",
        "shareId": m["shareId"],
        "resId": rid,
        "dataSetId": m["resourceId"],
        "resourcesAddress": f"{m['resourcesAddress']}?dir={d}&path={rid}",
        "token": m["token"],
        "commonUrl": m["commonUrl"],
        "projectZoneId": m["projectZoneId"],
        "dir": d,
        "transInfo": [[1,1,1],[0,0,0,1],[0,0,0]]
    }
    final_configs.append(config)

# Save
with open("web-app/public/blackhole_complete_params.json", "w", encoding="utf-8") as f:
    json.dump(final_configs, f, indent=2, ensure_ascii=False)
print(f"Saved {len(final_configs)} model configs to web-app/public/blackhole_complete_params.json")

# Also save detailed info
with open("all_model_info.json", "w", encoding="utf-8") as f:
    json.dump(models, f, indent=2, ensure_ascii=False)
print(f"Saved detailed info to all_model_info.json")

print("\nDone!")
