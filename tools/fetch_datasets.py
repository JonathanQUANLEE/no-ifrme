"""
Use session with cookies to fetch scene dataset configuration.
The longUrl call might set cookies that authorize subsequent API calls.
"""
import urllib.request, urllib.error, json, ssl, http.cookiejar

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE = "https://engine3.bjblackhole.com"
SHARE_ID = "3a20b7a471de9a8b9dc6a82c3147e085"
SCENE_ID = "3a20b74b-7a74-c964-4590-30044c79ab5c"
PROJECT_ZONE_ID = "3a20a110-9b35-ac98-72b5-22ed65db9d3d"

# Setup cookie-aware opener
cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(cookie_jar),
    urllib.request.HTTPSHandler(context=ctx)
)

def api(method, path, body=None, extra_headers=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    req.add_header("Accept", "application/json, text/plain, */*")
    req.add_header("Origin", BASE)
    req.add_header("Referer", f"{BASE}/BlackHole/index.html")
    if data is not None:
        req.add_header("Content-Type", "application/json;charset=UTF-8")
    if extra_headers:
        for k, v in extra_headers.items():
            req.add_header(k, v)
    try:
        resp = opener.open(req, timeout=20)
        content = resp.read().decode("utf-8")
        return json.loads(content), resp.status
    except urllib.error.HTTPError as e:
        return {"error": e.code, "reason": e.reason}, e.code
    except Exception as e:
        return {"error": str(e)}, 0

# Step 1: Get token from longUrl
print("=== Step 1: POST longUrl ===")
result, status = api("POST", f"/blackHole3D/project/share/v3/longUrl/{SHARE_ID}")
print(f"Status: {status}")

token = ""
if status == 200 and result.get("isSuccess"):
    data = result["data"]
    token = data.get("token", "")
    print(f"Token: {token}")
    print(f"resourcesAddress: {data.get('resourcesAddress')}")
    print(f"commonUrl: {data.get('commonUrl')}")
    # Print cookies
    for cookie in cookie_jar:
        print(f"Cookie: {cookie.name}={cookie.value[:50]}")

# Step 2: Try viewDatasetModel with different auth approaches
print("\n=== Step 2: viewDatasetModel with various auth ===")

body_formats = [
    {"projId": PROJECT_ZONE_ID},
    {"projId": PROJECT_ZONE_ID, "sceneId": SCENE_ID},
    {"projectZoneId": PROJECT_ZONE_ID, "sceneId": SCENE_ID},
    {"sceneId": SCENE_ID},
]

auth_headers = [
    {"Authorization": token},
    {"Authorization": f"Bearer {token}"},
    {"Token": token},
    {"Authorization": token, "Token": token},
    {"token": token},
    {"authorization": token},
]

# Try each combination of auth header + body format
found = False
for ah_idx, ah in enumerate(auth_headers):
    if found:
        break
    for bf_idx, bf in enumerate(body_formats):
        result, status = api("POST", "/blackHole3D/project/dataSet/v3/viewDatasetModel", bf, ah)
        label = f"auth{ah_idx}_body{bf_idx}"
        if status == 200 and result.get("isSuccess"):
            filename = f"FOUND_datasets_{label}.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            datasets = result.get("data", [])
            print(f"[SUCCESS] {label}: {len(datasets)} datasets! -> {filename}")
            print(f"  Auth header: {list(ah.keys())}")
            print(f"  Body: {bf}")
            for i, ds in enumerate(datasets):
                if isinstance(ds, dict):
                    print(f"  [{i}] resId={ds.get('resId','-')}")
                    print(f"       resourcesAddress={str(ds.get('resourcesAddress','-'))[:120]}")
                    ctx_len = len(str(ds.get('context', '')))
                    print(f"       context length: {ctx_len}")
            found = True
            break
        else:
            err_code = result.get("error", status)
            err_msg = str(result.get("errMsg", ""))[:80]
            print(f"[{err_code}] {label}: {err_msg}")

if not found:
    print("\n=== Step 3: Try individual model share API with scene token ===")
    # Try using openShareBim for individual models using the scene token
    individual_share_ids = [
        "3a20b70147d6023b6c0d19ac4f087992",
        "3a20b70ade85c8f0cb553f8a9b21e29f",
    ]
    for sid in individual_share_ids:
        result, status = api("POST", f"/blackHole3D/project/share/v3/longUrl/{sid}")
        if status == 200 and result.get("isSuccess"):
            d = result["data"]
            model_token = d.get("token", "")
            res_id = d.get("resourceId", "")
            res_addr = d.get("resourcesAddress", "")
            common_url = d.get("commonUrl", "")
            print(f"\n[OK] Model share {sid[:20]}...")
            print(f"  token: {model_token}")
            print(f"  resourceId: {res_id}")
            print(f"  resourcesAddress: {res_addr}")
            print(f"  commonUrl: {common_url}")
            
            # Now try viewDatasetModel WITH the model token
            for ah in [{"Authorization": model_token}, {"Token": model_token}]:
                for bf in [{"projId": PROJECT_ZONE_ID}, {"resourceId": res_id}]:
                    r2, s2 = api("POST", "/blackHole3D/project/dataSet/v3/viewDatasetModel", bf, ah)
                    if s2 == 200 and r2.get("isSuccess"):
                        fname = f"model_dataset_{sid[:8]}.json"
                        with open(fname, "w", encoding="utf-8") as f:
                            json.dump(r2, f, indent=2, ensure_ascii=False)
                        print(f"  [SUCCESS] viewDatasetModel -> {fname}")
                        ds = r2.get("data", [])
                        if isinstance(ds, list):
                            for i, item in enumerate(ds):
                                print(f"    [{i}] resId={item.get('resId','?')}, resourcesAddress={str(item.get('resourcesAddress','?'))[:100]}")
                        break

print("\nDone.")
