def allowed(url,hosts):
    from urllib.parse import urlsplit
    if not isinstance(url,str) or not url.isascii() or any(ord(c)<=32 or ord(c)==127 for c in url) or "\\" in url:return False
    try:
        u=urlsplit(url)
        return u.scheme=="https" and u.hostname in hosts and u.username is None and u.password is None and u.port in (None,443) and "%" not in u.netloc
    except ValueError:return False
