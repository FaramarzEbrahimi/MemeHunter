# ============================================================
# MemeHunter V7.5
# Volume Data Engine
#
# Connection Layer V2 Compatible
# Real Volume Analysis
#
# FIXED: Using api.klines instead of api.market
# ============================================================


from api.klines import get_klines   # ← اصلاح شده



# ============================================================
# Volume Ratio
# ============================================================


def calculate_volume_ratio(candles):


    if not candles:
        return 0

    if len(candles) < 20:
        return 0

    volumes = []

    for c in candles:
        try:
            volumes.append(
                float(c[5])
            )
        except:
            continue

    if len(volumes) < 20:
        return 0

    current = volumes[-2]

    average = sum(
        volumes[-21:-2]
    ) / 19

    if average == 0:
        return 0

    return round(
        current / average,
        3
    )


# ============================================================
# Volume Acceleration
# ============================================================


def calculate_volume_acceleration(candles):


    if not candles:
        return 0

    if len(candles) < 10:
        return 0

    volumes = []

    for c in candles:
        try:
            volumes.append(
                float(c[5])
            )
        except:
            continue

    if len(volumes) < 10:
        return 0

    recent = sum(
        volumes[-6:-1]
    ) / 5

    previous = sum(
        volumes[-11:-6]
    ) / 5

    if previous == 0:
        return 0

    acceleration = (
        (recent - previous)
        /
        previous
    ) * 100

    return round(
        acceleration,
        2
    )


# ============================================================
# Main Volume Data
# ============================================================


def get_volume_data(symbol):

    try:

        candles = get_klines(
            symbol,
            interval="5m",
            limit=50
        )

        if not candles:
            return {
                "symbol": symbol,
                "volume_ratio": 0,
                "acceleration": 0
            }

        return {
            "symbol": symbol,
            "volume_ratio":
                calculate_volume_ratio(
                    candles
                ),
            "acceleration":
                calculate_volume_acceleration(
                    candles
                )
        }

    except Exception as e:

        print(
            "VOLUME ERROR:",
            symbol,
            e
        )

        return {
            "symbol": symbol,
            "volume_ratio": 0,
            "acceleration": 0
        }