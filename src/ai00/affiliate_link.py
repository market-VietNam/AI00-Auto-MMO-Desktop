"""Offline structural validation; never grants publication authority."""
import re
from urllib.parse import urlsplit, parse_qsl


def validate(url, *, allowed_hosts, tracking_key, expected_id):
    def result(error):
        return {'structure_valid': error is None, 'error': error,
                'live_verified': False, 'publish_allowed': False}
    if not isinstance(url, str) or not 0 < len(url) <= 2048 or not url.isascii() or any(ord(c) <= 32 or ord(c) == 127 for c in url) or '\\' in url:
        return result('invalid_url')
    if not isinstance(tracking_key, str) or not tracking_key or not isinstance(expected_id, str) or not expected_id:
        return result('invalid_policy')
    try:
        p = urlsplit(url)
        if p.scheme != 'https' or p.netloc.lower() not in allowed_hosts or p.fragment or not p.path or p.path == '/':
            return result('invalid_destination')
        if re.search(r'%(?![0-9a-fA-F]{2})', url):
            return result('invalid_encoding')
        pairs = parse_qsl(p.query, keep_blank_values=True, strict_parsing=True, max_num_fields=32, errors='strict')
        keys = [k.casefold() for k, v in pairs]
        if len(keys) != len(set(keys)) or any(not k or any(ord(c)<32 or ord(c)==127 for c in k+v) for k,v in pairs):
            return result('ambiguous_query')
        if any(k in {'url','redirect','redirect_url','next','target','destination','return','return_url'} for k in keys):
            return result('redirect_parameter')
        if dict(pairs).get(tracking_key) != expected_id:
            return result('tracking_mismatch')
    except (ValueError, UnicodeError):
        return result('invalid_url')
    return result(None)
