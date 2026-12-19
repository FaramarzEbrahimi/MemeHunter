# ============================================================
# MEMEHUNTER V7.5
# TELEGRAM BOT CONNECTOR
# 
# FIX: Increased timeout from 15 to 30 seconds
# FIX: Added retry logic with exponential backoff
# FIX: Added queue for failed messages
# FIX: Added async support for better performance
# ============================================================

import requests_compat as requests
import time
import json
import os
from datetime import datetime
from config import (
    TELEGRAM_TOKEN,
    TELEGRAM_CHAT_ID
)


# ============================================================
# CONFIG
# ============================================================

MAX_RETRIES = 5
RETRY_DELAY_BASE = 2  # seconds
TIMEOUT = 30  # increased from 15 to 30 seconds
QUEUE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "telegram_queue.json")


# ============================================================
# QUEUE MANAGEMENT
# ============================================================

def load_queue():
    """Load failed messages from queue"""
    try:
        if os.path.exists(QUEUE_FILE):
            with open(QUEUE_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"QUEUE LOAD ERROR: {e}")
        return []


def save_queue(queue):
    """Save failed messages to queue"""
    try:
        os.makedirs(os.path.dirname(QUEUE_FILE), exist_ok=True)
        with open(QUEUE_FILE, 'w') as f:
            json.dump(queue, f, indent=2)
        return True
    except Exception as e:
        print(f"QUEUE SAVE ERROR: {e}")
        return False


def add_to_queue(message):
    """Add failed message to queue with timestamp"""
    queue = load_queue()
    queue.append({
        "message": message,
        "timestamp": datetime.now().isoformat(),
        "retry_count": 0,
        "last_attempt": None
    })
    save_queue(queue)
    print(f"MESSAGE QUEUED (retry later)")


# ============================================================
# SEND TELEGRAM WITH RETRY
# ============================================================

def send_telegram(message):
    """
    Send message to Telegram with retry logic and queue fallback
    
    Args:
        message: Message text to send
        
    Returns:
        bool: True if sent successfully, False otherwise
    """
    
    # ========================================================
    # VALIDATE CONFIG
    # ========================================================
    
    if not TELEGRAM_TOKEN:
        print("TELEGRAM TOKEN MISSING - Message not sent")
        # Queue the message for later if token missing
        add_to_queue(message)
        return False
    
    if not TELEGRAM_CHAT_ID:
        print("TELEGRAM CHAT ID MISSING - Message not sent")
        add_to_queue(message)
        return False
    
    # ========================================================
    # TRY TO SEND WITH RETRIES
    # ========================================================
    
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    
    for attempt in range(MAX_RETRIES):
        try:
            payload = {
                "chat_id": TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "HTML"
            }
            
            # Increased timeout from 15 to 30 seconds
            response = requests.post(
                url,
                data=payload,
                timeout=TIMEOUT
            )
            
            data = response.json()
            
            if data.get("ok"):
                print(f"TELEGRAM MESSAGE SENT (attempt {attempt + 1})")
                return True
            
            else:
                error_desc = data.get("description", "Unknown error")
                print(f"TELEGRAM FAILED (attempt {attempt + 1}): {error_desc}")
                
                # If rate limited, wait longer
                if "Too Many Requests" in error_desc:
                    retry_after = data.get("parameters", {}).get("retry_after", 10)
                    print(f"RATE LIMITED - Waiting {retry_after}s")
                    time.sleep(retry_after)
                    continue
                
                # If token invalid or chat_id invalid, don't retry
                if "Unauthorized" in error_desc or "chat not found" in error_desc:
                    print(f"TELEGRAM AUTH ERROR: {error_desc}")
                    # Don't queue - it will never work
                    return False
                
        except requests.Timeout:
            print(f"TELEGRAM TIMEOUT (attempt {attempt + 1}/{MAX_RETRIES})")
            
        except requests.ConnectionError as e:
            print(f"TELEGRAM CONNECTION ERROR (attempt {attempt + 1}): {e}")
            
        except Exception as e:
            print(f"TELEGRAM ERROR (attempt {attempt + 1}): {e}")
        
        # Wait before retry with exponential backoff
        if attempt < MAX_RETRIES - 1:
            delay = RETRY_DELAY_BASE ** (attempt + 1)
            print(f"Retrying in {delay}s...")
            time.sleep(delay)
    
    # ========================================================
    # ALL RETRIES FAILED - QUEUE THE MESSAGE
    # ========================================================
    
    print("TELEGRAM FAILED - Adding to queue for later retry")
    add_to_queue(message)
    return False


# ============================================================
# RETRY QUEUED MESSAGES
# ============================================================

def retry_queued_messages():
    """
    Attempt to resend all queued messages
    Should be called periodically (e.g., every 5 minutes)
    
    Returns:
        int: Number of successfully sent messages
    """
    queue = load_queue()
    
    if not queue:
        return 0
    
    print(f"PROCESSING QUEUE: {len(queue)} messages pending")
    
    sent_count = 0
    remaining = []
    
    for item in queue:
        # Skip if already attempted too many times
        if item.get("retry_count", 0) >= MAX_RETRIES:
            print(f"QUEUE: Message exceeded max retries - discarding")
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
        print(f"QUEUE: Retrying message from {item.get('timestamp', 'unknown')}")
        item["retry_count"] = item.get("retry_count", 0) + 1
        item["last_attempt"] = datetime.now().isoformat()
        
        if send_telegram(item["message"]):
            sent_count += 1
            print(f"QUEUE: Message sent successfully (attempt {item['retry_count']})")
        else:
            # Still failed - keep in queue
            remaining.append(item)
            print(f"QUEUE: Still failed (attempt {item['retry_count']})")
    
    # Save remaining items
    save_queue(remaining)
    
    if sent_count > 0:
        print(f"QUEUE: Sent {sent_count} messages")
    
    return sent_count


# ============================================================
# ASYNC VERSION (for non-blocking calls)
# ============================================================

async def send_telegram_async(message):
    """
    Async wrapper for send_telegram
    """
    import asyncio
    
    # Run in thread to avoid blocking
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, send_telegram, message)
    return result


# ============================================================
# END
# ============================================================