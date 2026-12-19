# ============================================================
# MEMEHUNTER V9
# BINANCE CONNECTION LAYER
#
# FIX: Fixed all syntax errors
# FIX: Proper parentheses
# FIX: All timeouts consistent
# ============================================================

import requests_compat as requests
import time
import logging
import threading
from requests_compat import _HttpAdapter as HTTPAdapter
from urllib3.util.retry import Retry
from config import BINANCE_FUTURES_URL

logger = logging.getLogger(__name__)

# ============================================================
# THROTTLING
# ============================================================

_request_lock = threading.Lock()
_last_request_time = 0
_MIN_REQUEST_INTERVAL = 0.05


def _throttle():
    global _last_request_time
    with _request_lock:
        now = time.time()
        elapsed = now - _last_request_time
        if elapsed < _MIN_REQUEST_INTERVAL:
            time.sleep(_MIN_REQUEST_INTERVAL - elapsed)
        _last_request_time = time.time()


# ============================================================
# SESSION
# ============================================================

_session = None


def _create_session():
    session = requests.Session()

    retry = Retry(
        total=5,
        connect=5,
        read=5,
        backoff_factor=0.8,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False
    )

    adapter = HTTPAdapter(
        pool_connections=80,
        pool_maxsize=80,
        max_retries=retry,
        pool_block=False
    )

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    session.headers.update({
        "Connection": "keep-alive",
        "User-Agent": "MemeHunterV9",
        "Accept-Encoding": "gzip, deflate"
    })

    return session


def get_session():
    global _session
    if _session is None:
        _session = _create_session()
    return _session


def reset_session():
    global _session
    if _session:
        try:
            _session.close()
        except:
            pass
    _session = None
    logger.debug("Session reset")


# ============================================================
# BASE REQUEST
# ============================================================

def get(endpoint, params=None, timeout=20):
    _throttle()
    
    session = get_session()
    url = BINANCE_FUTURES_URL + endpoint

    try:
        response = session.get(
            url,
            params=params,
            timeout=timeout
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        logger.debug(f"Timeout on {endpoint}")
        reset_session()
        raise
    except Exception as e:
        logger.error(f"Request error on {endpoint}: {e}")
        raise


# ============================================================
# SAFE REQUEST
# ============================================================

def safe_request(endpoint, params=None, timeout=20, max_retries=2):
    last_error = None
    
    for attempt in range(max_retries):
        try:
            return get(endpoint, params=params, timeout=timeout)
        except requests.exceptions.Timeout as e:
            last_error = e
            logger.debug(f"Timeout attempt {attempt+1}/{max_retries} on {endpoint}")
            time.sleep(1)
            reset_session()
        except Exception as e:
            last_error = e
            logger.debug(f"Error attempt {attempt+1}/{max_retries} on {endpoint}: {e}")
            time.sleep(0.5)
    
    logger.warning(f"All retries failed on {endpoint}")
    return None


# ============================================================
# API FUNCTIONS
# ============================================================

def get_klines(symbol, interval="5m", limit=100):
    return safe_request(
        "/fapi/v1/klines",
        params={
            "symbol": symbol,
            "interval": interval,
            "limit": limit
        },
        timeout=20
    )


def get_ticker_24h():
    return safe_request(
        "/fapi/v1/ticker/24hr",
        timeout=20
    )


def get_open_interest(symbol):
    return safe_request(
        "/fapi/v1/openInterest",
        params={"symbol": symbol},
        timeout=20
    )


def get_funding_rate(symbol):
    return safe_request(
        "/fapi/v1/fundingRate",
        params={"symbol": symbol, "limit": 1},
        timeout=20
    )


def get_volume_data(symbol):
    return safe_request(
        "/fapi/v1/ticker/24hr",
        params={"symbol": symbol},
        timeout=20
    )


def get_server_time():
    return safe_request(
        "/fapi/v1/time",
        timeout=10
    )


def get_depth(symbol, limit=20):
    return safe_request(
        "/fapi/v1/depth",
        params={
            "symbol": symbol,
            "limit": limit
        },
        timeout=20
    )


def get_agg_trades(symbol, limit=50):
    return safe_request(
        "/fapi/v1/aggTrades",
        params={
            "symbol": symbol,
            "limit": limit
        },
        timeout=20
    )