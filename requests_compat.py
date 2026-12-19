# ============================================================
# requests_compat.py
# جایگزین requests با urllib3 برای سازگاری با اندروید
# هیچ وابستگی به charset_normalizer ندارد
# ============================================================

import urllib3
import json as _json

urllib3.disable_warnings()


class RequestException(Exception):
    pass


class Timeout(RequestException):
    pass


class ConnectTimeout(Timeout):
    pass


class ReadTimeout(Timeout):
    pass


class ConnectionError(RequestException):
    pass


class HTTPError(RequestException):
    pass


class exceptions:
    RequestException = RequestException
    Timeout = Timeout
    ConnectTimeout = ConnectTimeout
    ReadTimeout = ReadTimeout
    ConnectionError = ConnectionError
    HTTPError = HTTPError


class Response:
    def __init__(self, status_code, text, headers=None, url=None):
        self.status_code = status_code
        self.text = text
        self.headers = headers or {}
        self.url = url

    def json(self):
        return _json.loads(self.text)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise HTTPError(f"HTTP {self.status_code}")


class _HttpAdapter:
    def __init__(self, max_retries=3):
        self.max_retries = max_retries


class Session:
    def __init__(self):
        self._pool = urllib3.PoolManager(
            num_pools=10,
            maxsize=10,
            retries=urllib3.Retry(total=3, backoff_factor=0.3,
                                  status_forcelist=[500, 502, 503, 504])
        )
        self.headers = {}

    def mount(self, prefix, adapter):
        pass

    def request(self, method, url, params=None, data=None, json=None,
                headers=None, timeout=30, **kwargs):
        h = dict(self.headers)
        if headers:
            h.update(headers)
        body = None
        if json is not None:
            body = _json.dumps(json).encode('utf-8')
            h.setdefault('Content-Type', 'application/json')
        elif data is not None:
            if isinstance(data, dict):
                body = urllib3.request.urlencode(data).encode('utf-8') if hasattr(urllib3.request, 'urlencode') else None
                if body is None:
                    import urllib.parse
                    body = urllib.parse.urlencode(data).encode('utf-8')
                h.setdefault('Content-Type', 'application/x-www-form-urlencoded')
            else:
                body = data

        if isinstance(timeout, tuple):
            t = timeout[1] if len(timeout) > 1 else timeout[0]
        else:
            t = timeout or 30

        try:
            resp = self._pool.request(
                method, url,
                body=body,
                headers=h,
                timeout=urllib3.Timeout(connect=t, read=t),
                redirect=True,
            )
            return Response(resp.status, resp.data.decode('utf-8', errors='replace'),
                            dict(resp.headers), url)
        except urllib3.exceptions.TimeoutError as e:
            raise ReadTimeout(str(e))
        except urllib3.exceptions.MaxRetryError as e:
            raise ConnectionError(str(e))
        except urllib3.exceptions.HTTPError as e:
            raise RequestException(str(e))
        except Exception as e:
            raise RequestException(str(e))

    def get(self, url, **kwargs):
        return self.request('GET', url, **kwargs)

    def post(self, url, **kwargs):
        return self.request('POST', url, **kwargs)

    def close(self):
        try:
            self._pool.clear()
        except Exception:
            pass


_default_session = None


def _get_session():
    global _default_session
    if _default_session is None:
        _default_session = Session()
    return _default_session


def get(url, **kwargs):
    return _get_session().get(url, **kwargs)


def post(url, **kwargs):
    return _get_session().post(url, **kwargs)


def request(method, url, **kwargs):
    return _get_session().request(method, url, **kwargs)
