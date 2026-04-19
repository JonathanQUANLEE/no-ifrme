"""
Fetch scene 16 config - fixed version with correct HTTP methods and auth flow.
Step 1: POST longUrl to get token
Step 2: Use token for all subsequent API calls
"""
import urllib.request
import urllib.error
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE = "https://engine3.bjblackhole.com"
SCENE_SHARE_ID = "3a20b7a471de9a8b9dc6a82c3147e085"
SCENE_ID = "3a20b74b-7a74-c964-4590-30044c79ab5c"

def make_headers(token=None):
    h = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json;charset=UTF-8",
        "Origin": BASE,
        "Referer": f"{BASE}/BlackHole/index.html",
    }
    if token:
        h["Authorization"] = token
        h["Token"] = token
    return h

def api_call(method, path, body=None, token=None, label=""):
    url = f"{BASE}{path}"
    headers = make_headers(token)
    data = json.dumps(body).encode("utf-8") if body else None
    if method == "GET" and data is None:
        data = None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req, timeout=20, context=ctx)
        content = resp.read().decode("utf-8")
        parsed = json.loads(content)
        filename = f"scene_result_{label}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(parsed, f, indent=2, ensure_ascii=False)
        print(f"[OK] {label}: {resp.status} ({len(content)} bytes) -> {filename}")
        return parsed
    except urllib.error.HTTPError as e:
        body_text = ""
        try:
            body_text = e.read().decode("utf-8")[:300]
        except:
            pass
        print(f"[FAIL] {label}: HTTP {e.code} {e.reason}")
        if body_text:
            print(f"  Body: {body_text[:200]}")
        return None
    except Exception as e:
        print(f"[FAIL] {label}: {e}")
        return None

# ====== STEP 1: Get share info + token ======
print("=" * 60)
print("Step 1: POST longUrl to get token")
print("=" * 60)

token = None
share_data = None

# Try different body formats for longUrl
for i, body in enumerate([
    None,  # empty body
    {"shareId": SCENE_SHARE_ID},
    SCENE_SHARE_ID,  # plain string
]):
    result = api_call("POST", f"/blackHole3D/project/share/v3/longUrl/{SCENE_SHARE_ID}", body, label=f"longUrl_try{i}")
    if result:
        share_data = result.get("data", result)
        if isinstance(share_data, dict):
            token = share_data.get("token", "")
            print(f"  Token: {token[:50]}..." if len(str(token)) > 50 else f"  Token: {token}")
            print(f"  Keys: {list(share_data.keys())}")
            for k in ['shareId', 'resourceId', 'dataType', 'sceneId', 'token']:
                if k in share_data:
                    print(f"  {k}: {str(share_data[k])[:100]}")
        break

if not token:
    # Try GET with no body
    result = api_call("GET", f"/blackHole3D/project/share/v3/longUrl/{SCENE_SHARE_ID}", label="longUrl_GET")
    if result:
        share_data = result.get("data", result)
        if isinstance(share_data, dict):
            token = share_data.get("token", "")

if not token:
    print("[!!] No token obtained. Trying with known token from individual model share.")
    token = "65888658582986388584886183F8AC8D88E28D98B28F18"

print(f"\nUsing token: {token[:50]}...")

# ====== STEP 2: Get scene config ======
print()
print("=" * 60)
print("Step 2: Get scene configuration (with token)")
print("=" * 60)

scene_config = api_call("GET", f"/blackHole3D/project/scene/v3/{SCENE_ID}", token=token, label="scene_config")
if not scene_config:
    # Try POST
    scene_config = api_call("POST", f"/blackHole3D/project/scene/v3/{SCENE_ID}", {}, token=token, label="scene_config_POST")
if not scene_config:
    # Try with sceneId in path differently
    scene_config = api_call("POST", "/blackHole3D/project/scene/v3/read", {"sceneId": SCENE_ID}, token=token, label="scene_read")

if scene_config:
    data = scene_config.get("data", scene_config)
    if isinstance(data, dict):
        print(f"  Keys: {list(data.keys())}")
        for k in data:
            val = data[k]
            if isinstance(val, str) and len(val) < 200:
                print(f"  {k}: {val}")
            elif isinstance(val, list):
                print(f"  {k}: list[{len(val)}]")
            elif isinstance(val, dict):
                print(f"  {k}: dict{list(val.keys())[:5]}")

# ====== STEP 3: Get dataset models ======
print()
print("=" * 60)
print("Step 3: Get dataset models (viewDatasetModel with token)")
print("=" * 60)

# Try different body formats
for i, body in enumerate([
    {"sceneId": SCENE_ID},
    {"sceneId": SCENE_ID, "shareId": SCENE_SHARE_ID},
    [{"sceneId": SCENE_ID}],
]):
    result = api_call("POST", "/blackHole3D/project/dataSet/v3/viewDatasetModel", body, token=token, label=f"viewDataset_{i}")
    if result:
        data = result.get("data", [])
        if isinstance(data, list) and len(data) > 0:
            print(f"  Found {len(data)} datasets!")
            for j, ds in enumerate(data):
                if isinstance(ds, dict):
                    print(f"  [{j}] resId={ds.get('resId','?')}")
                    print(f"       resourcesAddress={str(ds.get('resourcesAddress','?'))[:120]}")
                    ctx_val = ds.get('context', '')
                    print(f"       context length: {len(ctx_val)}")
            break

print()
print("=" * 60)
print("DONE")
print("=" * 60)
