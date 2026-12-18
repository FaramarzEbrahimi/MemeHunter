# ============================================================
# MEMEHUNTER V9
# ORDER BOOK DEPTH API
#
# Get Order Book from Binance Futures
# ============================================================

from api.binance_client import get


def get_depth(symbol, limit=20):
    """
    Get order book depth for a symbol

    Parameters:
        symbol (str): Trading pair (e.g., 'BTCUSDT')
        limit (int): Depth levels (5, 10, 20, 50, 100, 500, 1000)

    Returns:
        dict: {
            'bids': [[price, qty], ...],
            'asks': [[price, qty], ...]
        }
    """
    try:

        data = get(
            "/fapi/v1/depth",
            params={
                "symbol": symbol,
                "limit": limit
            },
            timeout=10
        )

        if not data:
            return {
                "bids": [],
                "asks": []
            }

        return {
            "bids": data.get("bids", []),
            "asks": data.get("asks", [])
        }

    except Exception as e:

        print(
            "DEPTH ERROR:",
            symbol,
            e
        )

        return {
            "bids": [],
            "asks": []
        }