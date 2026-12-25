"""Packagist fetch layer. HTTP 429 is a hard stop: FetchError, no retry,
no bypass, no silent fallback. Non-dict/None payloads raise FetchError.
API semantics per https://packagist.org/apidoc (read 2026-12-24):
dependents paginated by following ``next`` verbatim; ``requires`` narrows
to require / require-dev (default all).
"""
import requests

BASE = "https://packagist.org"
UA = {"User-Agent": "P082-DeprecationDebt/1.0 (research census)"}
MAX_PAGES = 2000


class FetchError(Exception):
    pass


def _get_json(session, url, timeout=60):
    try:
        r = session.get(url, headers=UA, timeout=timeout)
    except requests.RequestException as e:
        raise FetchError(f"request failed for {url}: {e}") from e
    if r.status_code == 429:
        raise FetchError(f"HTTP 429 rate limited at {url}; hard stop")
    if r.status_code != 200:
        raise FetchError(f"HTTP {r.status_code} for {url}")
    try:
        data = r.json()
    except ValueError as e:
        raise FetchError(f"non-JSON response from {url}") from e
    if not isinstance(data, dict):
        raise FetchError(f"response from {url} is "
                         f"{type(data).__name__}, not an object")
    return data


def new_session():
    s = requests.Session()
    s.headers.update(UA)
    return s


def package_info(name, session=None):
    """GET packages/<name>.json -> package dict (defended)."""
    session = session or new_session()
    data = _get_json(session, f"{BASE}/packages/{name}.json")
    pkg = data.get("package")
    if not isinstance(pkg, dict):
        raise FetchError(f"package field for {name} is missing or not "
                         f"an object")
    return pkg


def dependents(name, requires="require", session=None):
    """All direct dependents of name, following next verbatim.

    Returns list of entry dicts (name/abandoned/require/downloads/...).
    Live-verified 2026-12-24 (swiftmailer/swiftmailer, symfony/mailer,
    first page each): entries carry ``abandoned`` as int 0/1. Callers
    must still treat a missing/unusable value as unknown, never False.
    Entries that are not dicts or lack a string name raise FetchError:
    a malformed page must not silently shrink the edge set.
    """
    if requires not in ("require", "require-dev", "all"):
        raise FetchError(f"invalid requires parameter: {requires!r}")
    session = session or new_session()
    url = (f"{BASE}/packages/{name}/dependents.json"
           f"?order_by=none&requires={requires}")
    out, seen_urls = [], set()
    while url:
        if url in seen_urls:
            raise FetchError(f"pagination loop at {url}")
        if len(seen_urls) >= MAX_PAGES:
            raise FetchError(f"pagination exceeds {MAX_PAGES} pages for {name}")
        seen_urls.add(url)
        data = _get_json(session, url)
        page = data.get("packages")
        if not isinstance(page, list):
            raise FetchError(f"dependents packages field for {name} is "
                             f"missing or not a list")
        for entry in page:
            if not isinstance(entry, dict) or not isinstance(
                    entry.get("name"), str):
                raise FetchError(f"malformed dependent entry for {name}: "
                                 f"{entry!r}")
            out.append(entry)
        nxt = data.get("next")
        if nxt is not None and not isinstance(nxt, str):
            raise FetchError(f"next field for {name} is not a string")
        url = nxt
    return out
