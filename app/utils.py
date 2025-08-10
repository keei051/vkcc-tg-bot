from urllib.parse import urlparse, urlunparse, urlencode, parse_qsl

def add_utm(url: str, utm: dict | None) -> str:
    if not utm:
        return url
    u = urlparse(url)
    q = dict(parse_qsl(u.query))
    q.update(utm)
    return urlunparse(u._replace(query=urlencode(q)))
