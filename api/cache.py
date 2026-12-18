# ============================================================
# MemeHunter V7.5
# Binance Simple Cache Layer
#
# FIXED: Increased cache time to 60 seconds
# ============================================================


import time


CACHE = {}


# Cache lifetime (increased from 30 to 60)
CACHE_TIME = 60



def get_cache(key):

    item = CACHE.get(key)

    if not item:
        return None

    created = item["time"]

    if time.time() - created > CACHE_TIME:
        del CACHE[key]
        return None

    return item["data"]



def set_cache(key, data):

    CACHE[key] = {
        "time": time.time(),
        "data": data
    }

    return data



def cached_call(key, func, *args):

    old = get_cache(key)

    if old is not None:
        return old

    result = func(*args)

    return set_cache(
        key,
        result
    )