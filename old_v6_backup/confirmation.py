# ============================================================
# MEMEHUNTER AI V6
# SMART REVERSAL CONFIRMATION ENGINE
# PUMP / DUMP REVERSAL LOGIC
# ============================================================


def confirm_reversal(df, signal):


    result = {

        "confirmed": False,

        "score": 0,

        "reasons": []

    }



    if df is None or len(df) < 30:

        return result



    try:


        current = df.iloc[-1]

        previous = df.iloc[-2]



        close = float(
            current["close"]
        )


        open_price = float(
            current["open"]
        )


        high = float(
            current["high"]
        )


        low = float(
            current["low"]
        )


        volume = float(
            current["volume"]
        )



        prev_close = float(
            previous["close"]
        )




        # ==============================
        # EMA
        # ==============================


        ema20 = (

            df["close"]

            .ewm(span=20)

            .mean()

            .iloc[-1]

        )



        ema50 = (

            df["close"]

            .ewm(span=50)

            .mean()

            .iloc[-1]

        )




        # ==============================
        # RSI
        # ==============================


        delta = df["close"].diff()


        gain = delta.clip(
            lower=0
        )


        loss = -delta.clip(
            upper=0
        )


        avg_gain = (
            gain
            .rolling(14)
            .mean()
        )


        avg_loss = (
            loss
            .rolling(14)
            .mean()
        )


        rs = avg_gain / avg_loss.replace(
            0,
            1
        )


        rsi = (

            100 -
            (100 / (1 + rs))

        ).iloc[-1]




        # ==============================
        # VOLUME
        # ==============================


        avg_volume = (

            df["volume"]

            .rolling(20)

            .mean()

            .iloc[-1]

        )


        volume_ratio = (

            volume / avg_volume

            if avg_volume

            else 1

        )




        # ==============================
        # CANDLE STRUCTURE
        # ==============================


        candle_body = abs(
            close - open_price
        )


        upper_wick = high - max(
            close,
            open_price
        )


        lower_wick = min(
            close,
            open_price
        ) - low



        # =====================================================
        # SHORT REVERSAL
        # =====================================================


        if signal == "SHORT":



            # RSI cooling

            if rsi < 75:

                result["score"] += 15

                result["reasons"].append(
                    "RSI Cooling"
                )



            # price rejected from top

            if upper_wick > candle_body:

                result["score"] += 20

                result["reasons"].append(
                    "Bearish Rejection Candle"
                )



            # EMA weakness

            if close < ema20:

                result["score"] += 20

                result["reasons"].append(
                    "EMA20 Breakdown"
                )



            # volume exhaustion

            if volume_ratio < 1.2:

                result["score"] += 15

                result["reasons"].append(
                    "Volume Exhaustion"
                )



            # bearish trend

            if ema20 < ema50:

                result["score"] += 15

                result["reasons"].append(
                    "Bearish Structure"
                )



            # previous candle failed

            if close < prev_close:

                result["score"] += 15

                result["reasons"].append(
                    "Momentum Shift"
                )





        # =====================================================
        # LONG REVERSAL
        # =====================================================


        elif signal == "LONG":



            if rsi > 25:

                result["score"] += 15

                result["reasons"].append(
                    "RSI Recovery"
                )



            if lower_wick > candle_body:

                result["score"] += 20

                result["reasons"].append(
                    "Bullish Rejection Candle"
                )



            if close > ema20:

                result["score"] += 20

                result["reasons"].append(
                    "EMA20 Recovery"
                )



            if volume_ratio < 1.2:

                result["score"] += 15

                result["reasons"].append(
                    "Selling Pressure Reduced"
                )



            if ema20 > ema50:

                result["score"] += 15

                result["reasons"].append(
                    "Bullish Structure"
                )



            if close > prev_close:

                result["score"] += 15

                result["reasons"].append(
                    "Momentum Shift"
                )





        # ==============================
        # LIMIT SCORE
        # ==============================


        if result["score"] > 100:

            result["score"] = 100




        if result["score"] >= 50:

            result["confirmed"] = True




        return result




    except Exception as e:


        print(
            "CONFIRMATION ERROR:",
            e
        )


        return result