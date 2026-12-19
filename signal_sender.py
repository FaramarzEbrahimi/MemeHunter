# ============================================================
# MEMEHUNTER V7.5
# SIGNAL SENDER - FIXED (NO SCANNERS_V7 DEPENDENCY)
#
# FIX: Increased timeout from 60/120 to 90/180 seconds
# FIX: Added retry logic with exponential backoff (5 attempts)
# FIX: Added queue for failed messages
# FIX: Added persistent queue storage
# FIX: Added async version for non-blocking calls
# ============================================================
# NEW: Added filter information to Telegram messages
# ============================================================

import logging
import time
import requests_compat as requests
import json
import os
from datetime import datetime
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)

# ============================================================
# CONFIGURATION
# ============================================================

TELEGRAM_MIN_SCORE = 75
TIMEOUT_CONNECT = 90  # Increased from 60
TIMEOUT_READ = 180    # Increased from 120
MAX_RETRIES = 5       # Increased from 3
RETRY_DELAY_BASE = 3  # seconds

QUEUE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "signal_queue.json")

# ============================================================
# QUEUE MANAGEMENT
# ============================================================

def load_queue():
    """Load failed signals from queue"""
    try:
        if os.path.exists(QUEUE_FILE):
            with open(QUEUE_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        logger.error(f"QUEUE LOAD ERROR: {e}")
        return []


def save_queue(queue):
    """Save failed signals to queue"""
    try:
        os.makedirs(os.path.dirname(QUEUE_FILE), exist_ok=True)
        with open(QUEUE_FILE, 'w') as f:
            json.dump(queue, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"QUEUE SAVE ERROR: {e}")
        return False


def add_to_queue(symbol, signal, probability, level, reasons, entry, stop_loss, tp1, tp2, filter_info=None):
    """Add failed signal to queue with timestamp and retry count"""
    queue = load_queue()
    queue.append({
        "symbol": symbol,
        "signal": signal,
        "probability": probability,
        "level": level,
        "reasons": reasons,
        "entry": entry,
        "stop_loss": stop_loss,
        "tp1": tp1,
        "tp2": tp2,
        "filter_info": filter_info,
        "timestamp": datetime.now().isoformat(),
        "retry_count": 0,
        "last_attempt": None
    })
    save_queue(queue)
    logger.info(f"📦 SIGNAL QUEUED: {symbol} (retry later)")


# ============================================================
# FORMAT SIGNAL MESSAGE
# ============================================================

def format_signal_message(symbol, signal, probability, level, reasons, entry, stop_loss, tp1, tp2, filter_info=None):
    """
    Format signal for Telegram message with filter info
    """
    reason_text = ""
    if reasons:
        for r in reasons:
            reason_text += f"✔ {r}\n"
    else:
        reason_text = "No specific reasons"

    emoji = {
        'LONG': '🟢',
        'SHORT': '🔴',
        'WATCH': '🟡'
    }.get(signal, '⚪')

    level_emoji = {
        'ELITE': '💎',
        'STRONG': '🔥',
        'MEDIUM': '⭐',
        'WEAK': '💧'
    }.get(level, '💤')

    # ========================================================
    # NEW: Build filter information
    # ========================================================
    filter_text = ""
    if filter_info and isinstance(filter_info, dict):
        plan = filter_info.get('filter_plan', 'UNKNOWN')
        weight = filter_info.get('filter_weight', 0)
        sl_pct = filter_info.get('filter_sl_percent', 0) * 100
        tp1_pct = filter_info.get('filter_tp1_percent', 0) * 100
        tp2_pct = filter_info.get('filter_tp2_percent', 0) * 100
        position_size = filter_info.get('filter_position_size', 0) * 100
        early_rs = filter_info.get('filter_has_early_reversal', False)
        sm_conf = filter_info.get('filter_has_smart_money_confirmed', False)
        volume_ratio = filter_info.get('filter_volume_ratio', 0)
        
        filter_text = f"""
<b>📊 FILTER:</b>
└ PLAN: {plan}
└ WEIGHT: {weight:.2f}
└ SL: {sl_pct:.0f}%
└ TP1: {tp1_pct:.0f}%
└ TP2: {tp2_pct:.0f}%
└ POSITION SIZE: {position_size:.1f}%
└ VOLUME: {volume_ratio:.2f}x
└ EARLY_REVERSAL: {'✅ YES' if early_rs else '❌ NO'}
└ SMART MONEY CONFIRMED: {'✅ YES' if sm_conf else '❌ NO'}
"""

    message = f"""
{emoji} <b>MEMEHUNTER SIGNAL</b> {emoji}

<b>Symbol:</b> {symbol}

<b>SIDE:</b> {signal} {emoji}

<b>Probability:</b> {probability}%

<b>Status:</b> {level_emoji} {level}

<b>Entry:</b>
{entry}

<b>Stop Loss:</b>
{stop_loss}

<b>TP1:</b>
{tp1}

<b>TP2:</b>
{tp2}

{filter_text}

<b>Reasons:</b>
{reason_text}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

    return message


# ============================================================
# SEND TO TELEGRAM
# ============================================================

def send_telegram_message(message: str, retry_count: int = 0) -> bool:
    """
    Send message to Telegram with retry logic and exponential backoff
    
    Args:
        message: Message text to send
        retry_count: Current retry attempt number (for internal use)
    
    Returns:
        bool: True if sent successfully, False otherwise
    """
    bot_token = TELEGRAM_TOKEN
    chat_id = TELEGRAM_CHAT_ID

    if not bot_token or not chat_id:
        logger.error("❌ TELEGRAM_TOKEN or TELEGRAM_CHAT_ID not set in config")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"📤 Sending to Telegram (attempt {attempt}/{MAX_RETRIES})...")

            response = requests.post(
                url,
                json=payload,
                timeout=(TIMEOUT_CONNECT, TIMEOUT_READ)
            )

            if response.status_code == 200:
                logger.info("✅ Telegram signal sent successfully")
                return True

            elif response.status_code == 429:
                wait_time = int(response.headers.get('Retry-After', 10))
                logger.warning(f"⏳ Rate limited. Waiting {wait_time}s...")
                time.sleep(wait_time)
                continue

            elif response.status_code in [400, 401, 403]:
                # Unauthorized or bad request - won't work even with retry
                logger.error(f"❌ Telegram auth error: {response.status_code} - {response.text[:200]}")
                return False

            else:
                logger.error(f"❌ Telegram error: {response.status_code} - {response.text[:200]}")
                # Continue to retry for 5xx errors
                if response.status_code >= 500:
                    if attempt < MAX_RETRIES:
                        delay = RETRY_DELAY_BASE ** attempt
                        logger.info(f"⏳ Waiting {delay}s before retry...")
                        time.sleep(delay)
                        continue
                else:
                    # 4xx errors (except auth) - may work after retry
                    if attempt < MAX_RETRIES:
                        delay = RETRY_DELAY_BASE ** attempt
                        logger.info(f"⏳ Waiting {delay}s before retry...")
                        time.sleep(delay)
                        continue

        except requests.exceptions.ConnectTimeout:
            logger.warning(f"⏰ Connection timeout (attempt {attempt}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES:
                delay = RETRY_DELAY_BASE ** attempt
                time.sleep(delay)
                continue

        except requests.exceptions.ReadTimeout:
            logger.warning(f"⏰ Read timeout (attempt {attempt}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES:
                delay = RETRY_DELAY_BASE ** attempt
                time.sleep(delay)
                continue

        except requests.exceptions.ConnectionError:
            logger.warning(f"🔌 Connection error (attempt {attempt}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES:
                delay = RETRY_DELAY_BASE ** attempt
                time.sleep(delay)
                continue

        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            if attempt < MAX_RETRIES:
                delay = RETRY_DELAY_BASE ** attempt
                time.sleep(delay)
                continue
            return False

    logger.error("❌ Failed to send after all retries")
    return False


# ============================================================
# MAIN FUNCTION
# ============================================================

def send_signal(symbol: str, signal: str, probability: float, level: str,
                reasons: list, entry: str, stop_loss: str, tp1: str, tp2: str,
                filter_info: dict = None) -> bool:
    """
    Send formatted signal to Telegram with queue fallback
    
    Args:
        symbol: Trading symbol
        signal: Direction (LONG/SHORT)
        probability: Signal confidence/probability
        level: Signal level (ELITE/STRONG/MEDIUM/WEAK)
        reasons: List of reasons for the signal
        entry: Entry price range
        stop_loss: Stop loss price
        tp1: Take profit 1 price
        tp2: Take profit 2 price
        filter_info: Filter information dict (NEW)
    
    Returns:
        bool: True if sent successfully, False otherwise
    """
    # ========================================================
    # FILTER: Only send ELITE and STRONG signals
    # ========================================================
    if level not in ["ELITE", "STRONG"]:
        logger.debug(f"⏭️ Skipping Telegram for {symbol} (level: {level})")
        return False

    # ========================================================
    # Check score threshold
    # ========================================================
    if probability < TELEGRAM_MIN_SCORE:
        logger.info(f"⏭️ Signal below score threshold: {symbol} Score={probability} (min={TELEGRAM_MIN_SCORE})")
        return False

    # ========================================================
    # Format and send message with filter info
    # ========================================================
    message = format_signal_message(symbol, signal, probability, level, reasons, entry, stop_loss, tp1, tp2, filter_info)
    
    success = send_telegram_message(message)
    
    # ========================================================
    # If failed, add to queue for later retry
    # ========================================================
    if not success:
        logger.warning(f"⚠️ Adding {symbol} to queue for later retry")
        add_to_queue(symbol, signal, probability, level, reasons, entry, stop_loss, tp1, tp2, filter_info)
    
    return success


# ============================================================
# RETRY QUEUED SIGNALS
# ============================================================

def retry_queued_signals(max_per_batch: int = 10) -> int:
    """
    Attempt to resend all queued signals
    
    Args:
        max_per_batch: Maximum number of signals to process in one batch
    
    Returns:
        int: Number of successfully sent signals
    """
    queue = load_queue()
    
    if not queue:
        return 0
    
    logger.info(f"📦 PROCESSING QUEUE: {len(queue)} signals pending")
    
    sent_count = 0
    remaining = []
    
    for item in queue[:max_per_batch]:
        # Skip if already attempted too many times
        if item.get("retry_count", 0) >= MAX_RETRIES:
            logger.warning(f"📦 Signal exceeded max retries - discarding: {item.get('symbol', 'UNKNOWN')}")
            continue
        
        # Skip if tried recently (within last 30 seconds)
        last_attempt = item.get("last_attempt")
        if last_attempt:
            try:
                last_time = datetime.fromisoformat(last_attempt)
                if (datetime.now() - last_time).total_seconds() < 30:
                    remaining.append(item)
                    continue
            except:
                pass
        
        # Try to send
        logger.info(f"📦 Retrying signal from {item.get('timestamp', 'unknown')}")
        item["retry_count"] = item.get("retry_count", 0) + 1
        item["last_attempt"] = datetime.now().isoformat()
        
        # Extract parameters
        message = format_signal_message(
            symbol=item.get("symbol", "UNKNOWN"),
            signal=item.get("signal", "WATCH"),
            probability=item.get("probability", 0),
            level=item.get("level", "WEAK"),
            reasons=item.get("reasons", []),
            entry=item.get("entry", "N/A"),
            stop_loss=item.get("stop_loss", "N/A"),
            tp1=item.get("tp1", "N/A"),
            tp2=item.get("tp2", "N/A"),
            filter_info=item.get("filter_info", None)
        )
        
        if send_telegram_message(message, item["retry_count"]):
            sent_count += 1
            logger.info(f"📦 Signal sent successfully: {item.get('symbol')} (attempt {item['retry_count']})")
        else:
            # Still failed - keep in queue
            remaining.append(item)
            logger.warning(f"📦 Still failed: {item.get('symbol')} (attempt {item['retry_count']})")
    
    # Save remaining items (including items beyond max_per_batch)
    if len(queue) > max_per_batch:
        remaining.extend(queue[max_per_batch:])
    
    save_queue(remaining)
    
    if sent_count > 0:
        logger.info(f"📦 QUEUE: Sent {sent_count} signals")
    
    return sent_count


# ============================================================
# ASYNC VERSION
# ============================================================

async def send_signal_async(symbol: str, signal: str, probability: float, level: str,
                            reasons: list, entry: str, stop_loss: str, tp1: str, tp2: str,
                            filter_info: dict = None) -> bool:
    """
    Async wrapper for send_signal
    """
    import asyncio
    
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None, 
        send_signal, 
        symbol, signal, probability, level, reasons, entry, stop_loss, tp1, tp2, filter_info
    )
    return result


# ============================================================
# TEST
# ============================================================

def test_connection():
    """
    Test Telegram connection
    """
    bot_token = TELEGRAM_TOKEN
    chat_id = TELEGRAM_CHAT_ID

    if not bot_token or not chat_id:
        print("❌ TELEGRAM_TOKEN or TELEGRAM_CHAT_ID not set in config")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/getMe"

    try:
        print("🔍 Testing Telegram connection...")
        response = requests.get(url, timeout=(30, 60))

        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                print(f"✅ Telegram connection successful! Bot: @{data['result']['username']}")
                return True
        else:
            print(f"❌ Status: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_connection()

    # Test signal with filter info
    filter_info = {
        'filter_plan': 'PLAN_4_LIQUIDITY_SWEEP',
        'filter_weight': 1.8,
        'filter_sl_percent': 0.02,
        'filter_tp1_percent': 0.025,
        'filter_tp2_percent': 0.05,
        'filter_position_size': 0.02,
        'filter_volume_ratio': 3.72,
        'filter_has_early_reversal': True,
        'filter_has_smart_money_confirmed': True
    }
    
    send_signal(
        symbol="CYSUSDT",
        signal="SHORT",
        probability=81.18,
        level="STRONG",
        reasons=["24H Pump", "15M Extended", "3M Breakdown", "EARLY_REVERSAL"],
        entry="0.5143 - 0.5182",
        stop_loss="0.5285",
        tp1="0.5021",
        tp2="0.4918",
        filter_info=filter_info
    )