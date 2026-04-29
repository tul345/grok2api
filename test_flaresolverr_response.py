"""Test script to see what FlareSolverr actually returns."""
import json
import urllib.request

flaresolverr_url = "http://localhost:8191"
proxy_url = "http://127.0.0.1:7897"

payload = {
    "cmd": "request.get",
    "url": "https://grok.com",
    "maxTimeout": 180000,
    "proxy": {"url": proxy_url}
}

request = urllib.request.Request(
    f"{flaresolverr_url}/v1",
    data=json.dumps(payload).encode(),
    method="POST",
    headers={"Content-Type": "application/json"}
)

print("Sending request to FlareSolverr...")
with urllib.request.urlopen(request, timeout=200) as resp:
    result = json.loads(resp.read().decode())

print("\n" + "="*60)
print("FlareSolverr Response Status:", result.get("status"))
print("="*60)

if result.get("status") == "ok":
    solution = result.get("solution", {})
    cookies = solution.get("cookies", [])
    user_agent = solution.get("userAgent", "")

    print(f"\nUser-Agent: {user_agent}\n")
    print(f"Total cookies: {len(cookies)}\n")

    for i, cookie in enumerate(cookies, 1):
        print(f"Cookie {i}:")
        print(f"  Name: {cookie.get('name')}")
        print(f"  Value: {cookie.get('value')[:50]}..." if len(cookie.get('value', '')) > 50 else f"  Value: {cookie.get('value')}")
        print(f"  Domain: {cookie.get('domain')}")
        print(f"  Path: {cookie.get('path')}")
        print(f"  Secure: {cookie.get('secure')}")
        print(f"  HttpOnly: {cookie.get('httpOnly')}")
        print()

    # Test domain filtering logic
    print("="*60)
    print("Domain Filtering Test (target host: grok.com)")
    print("="*60)
    host = "grok.com"
    for cookie in cookies:
        domain = str(cookie.get("domain", "")).lstrip(".").lower()
        matches = host.endswith(domain) if domain else True
        status = "✓ PASS" if matches else "✗ FILTERED OUT"
        print(f"{status} - {cookie.get('name')}: domain={cookie.get('domain')}")
else:
    print(f"\nError: {result.get('message')}")
