"""Shared Cloudflare proxy profile resolution."""

from dataclasses import dataclass
from functools import lru_cache
import re
from typing import get_args

from app.control.proxy.config import resolve_clearance_config
from app.control.proxy.models import ProxyLease


@dataclass(frozen=True)
class ProxyProfile:
    cf_cookies: str = ""
    user_agent: str = ""
    cf_clearance: str = ""
    browser: str = ""


def extract_cookie_value(cookie_header: str, name: str) -> str:
    if not cookie_header:
        return ""
    match = re.search(rf"(?:^|;\s*){re.escape(name)}=([^;]*)", cookie_header)
    return match.group(1) if match else ""


@lru_cache(maxsize=1)
def _supported_browser_profiles() -> set[str]:
    try:
        from curl_cffi.requests.impersonate import BrowserTypeLiteral

        return {str(item) for item in get_args(BrowserTypeLiteral)}
    except Exception:
        return set()


def _supported_browser(candidate: str) -> str:
    if not candidate:
        return ""
    supported = _supported_browser_profiles()
    if not supported or candidate in supported:
        return candidate

    family = re.match(r"[a-z_]+", candidate)
    if family and family.group(0) in supported:
        return family.group(0)
    return ""


def _closest_browser(family: str, suffix: str, target_ver: int) -> str:
    """Find the highest supported browser version <= *target_ver*.

    For example, if curl_cffi supports chrome146 but the UA says Chrome/147,
    this returns "chrome146" so the TLS fingerprint closely matches the UA.
    """
    supported = _supported_browser_profiles()
    if not supported:
        return ""
    candidates: list[tuple[int, str]] = []
    pattern = re.compile(rf"^{re.escape(family)}(\d+){re.escape(suffix)}$")
    for name in supported:
        m = pattern.match(name)
        if m:
            v = int(m.group(1))
            if v <= target_ver:
                candidates.append((v, name))
    if not candidates:
        return ""
    candidates.sort(reverse=True)
    return candidates[0][1]


def browser_from_user_agent(user_agent: str) -> str:
    ua = user_agent or ""
    lower = ua.lower()

    firefox = re.search(r"firefox/(\d+)", lower)
    if firefox:
        return _supported_browser(f"firefox{firefox.group(1)}") or _supported_browser(
            "firefox"
        )

    edge = re.search(r"edg/(\d+)", lower)
    if edge:
        return _supported_browser(f"edge{edge.group(1)}") or _supported_browser("edge")

    chrome = re.search(r"(?:chrome|chromium|crios)/(\d+)", lower)
    if chrome:
        suffix = "_android" if "android" in lower else ""
        candidate = f"chrome{chrome.group(1)}{suffix}"
        supported = _supported_browser_profiles()
        if candidate in supported:
            return candidate
        # Exact version not supported — find the closest lower version.
        ver = int(chrome.group(1))
        best = _closest_browser("chrome", suffix, ver)
        return best or _supported_browser("chrome_android" if suffix else "chrome")

    safari = "safari/" in lower and "chrome/" not in lower and "chromium/" not in lower
    if safari:
        return _supported_browser(
            "safari_ios" if ("iphone" in lower or "ipad" in lower) else "safari"
        )

    return ""


def resolve_proxy_profile(lease: ProxyLease | None) -> ProxyProfile:
    """Resolve cookies, UA, clearance and curl_cffi browser from one source order.

    Flat legacy keys win over the nested v2 clearance keys because external
    refresher sidecars write the flat values at runtime.  The resolved browser
    is derived from the effective User-Agent first, keeping header UA,
    client-hints and curl_cffi impersonation aligned.
    """
    cfg = resolve_clearance_config()

    if lease is not None:
        cookies = lease.cf_cookies or cfg.cf_cookies
        user_agent = lease.user_agent or cfg.user_agent
        clearance = (
            extract_cookie_value(lease.cf_cookies, "cf_clearance") or cfg.cf_clearance
        )
    else:
        cookies = cfg.cf_cookies
        user_agent = cfg.user_agent
        clearance = cfg.cf_clearance

    browser = (
        browser_from_user_agent(user_agent)
        or _supported_browser(cfg.browser)
        or "chrome120"
    )

    # Patch User-Agent to match browser fingerprint version
    # If FlareSolverr returns Chrome 147 but curl_cffi only supports 146,
    # we need to downgrade the UA to avoid Cloudflare fingerprint mismatch
    if user_agent and browser:
        import re
        # Extract version from browser (e.g., "chrome146" -> "146")
        browser_match = re.match(r"([a-z_]+)(\d+)", browser)
        if browser_match:
            browser_family = browser_match.group(1)
            browser_version = browser_match.group(2)

            # Patch Chrome version in UA
            if "chrome" in browser_family.lower() and "Chrome/" in user_agent:
                # Replace Chrome/XXX with Chrome/YYY where YYY is the browser version
                user_agent = re.sub(
                    r"Chrome/\d+\.\d+\.\d+\.\d+",
                    f"Chrome/{browser_version}.0.0.0",
                    user_agent
                )

    return ProxyProfile(
        cf_cookies=cookies,
        user_agent=user_agent,
        cf_clearance=clearance,
        browser=browser,
    )


__all__ = [
    "ProxyProfile",
    "browser_from_user_agent",
    "extract_cookie_value",
    "resolve_proxy_profile",
]
