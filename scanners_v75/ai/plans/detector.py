# ============================================================
# PLAN DETECTOR - WEIGHTED VERSION
# فقط درصد تطابق را محاسبه می‌کند، هیچ تصمیمی نمی‌گیرد
# FIXED: Added safe_float conversion to prevent type errors
# ============================================================

from .definitions import PLANS, PLAN_FAMILIES, PLAN_NAMES


def safe_float(value):
    """Convert value to float safely"""
    try:
        if value is None:
            return 0.0
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            # Remove any non-numeric characters except dot and minus
            cleaned = ''.join(c for c in value if c.isdigit() or c == '.' or c == '-')
            return float(cleaned) if cleaned else 0.0
        return float(value)
    except:
        return 0.0


def check_condition(signal_data, condition_key, condition):
    """
    بررسی یک شرط با وزن
    Returns: (is_met, score, weight)
    """
    field = condition.get("field")
    operator = condition.get("operator")
    threshold = condition.get("threshold")
    value = condition.get("value")
    range_val = condition.get("range")
    weight = condition.get("weight", 10)
    
    # دریافت مقدار از سیگنال
    field_value = signal_data.get(field)
    
    if field_value is None:
        return False, 0, weight
    
    # ============================================
    # تبدیل به float برای جلوگیری از خطا
    # ============================================
    field_value = safe_float(field_value)
    threshold = safe_float(threshold) if threshold is not None else 0
    
    # ============================================
    # بررسی شرط
    # ============================================
    
    met = False
    
    # عملگرها
    if operator == ">":
        met = field_value > threshold
    elif operator == "<":
        met = field_value < threshold
    elif operator == "abs":
        met = abs(field_value) > threshold
    elif operator == "==":
        met = field_value == value
    elif operator == "range":
        if isinstance(range_val, list) and len(range_val) == 2:
            low = safe_float(range_val[0])
            high = safe_float(range_val[1])
            met = low <= field_value <= high
        else:
            met = False
    elif operator == "match_direction":
        direction = signal_data.get("direction", "NEUTRAL")
        if direction == "LONG":
            met = field_value > 0
        elif direction == "SHORT":
            met = field_value < 0
        else:
            met = False
    elif operator == "opposite_direction":
        direction = signal_data.get("direction", "NEUTRAL")
        if direction == "LONG":
            met = field_value < 0
        elif direction == "SHORT":
            met = field_value > 0
        else:
            met = False
    elif operator == "opposite_sweep":
        # Flow مخالف Sweep
        sweep_type = signal_data.get("sweep_type", "NONE")
        if sweep_type == "SELL":
            met = field_value > 0
        elif sweep_type == "BUY":
            met = field_value < 0
        else:
            met = False
    else:
        met = False
    
    # محاسبه امتیاز بر اساس وزن
    score = weight if met else 0
    
    return met, score, weight


def detect_plan(signal_data):
    """
    تشخیص Plan بر اساس داده‌های سیگنال
    Returns: لیست Planها با درصد تطابق
    """
    results = []
    
    for plan_key, plan in PLANS.items():
        total_weight = 0
        achieved_weight = 0
        matched_conditions = []
        unmatched_conditions = []
        
        for cond_key, condition in plan["conditions"].items():
            weight = condition.get("weight", 10)
            total_weight += weight
            
            met, score, _ = check_condition(signal_data, cond_key, condition)
            
            if met:
                achieved_weight += score
                matched_conditions.append(cond_key)
            else:
                unmatched_conditions.append(cond_key)
        
        # درصد تطابق
        match_percent = (achieved_weight / total_weight) * 100 if total_weight > 0 else 0
        
        results.append({
            "plan": plan_key,
            "name": PLAN_NAMES.get(plan_key, plan_key),
            "family": plan.get("family", "UNKNOWN"),
            "match_percent": round(match_percent, 2),
            "weight_score": round(achieved_weight, 2),
            "total_weight": total_weight,
            "matched_conditions": matched_conditions,
            "unmatched_conditions": unmatched_conditions,
            "description": plan.get("description", ""),
            "risk": plan.get("risk", "UNKNOWN")
        })
    
    # مرتب‌سازی بر اساس درصد تطابق (نزولی)
    results.sort(key=lambda x: x["match_percent"], reverse=True)
    
    # تشخیص خانواده برتر
    family_scores = {}
    for result in results:
        family = result["family"]
        if family not in family_scores:
            family_scores[family] = 0
        family_scores[family] += result["match_percent"]
    
    best_family = max(family_scores, key=family_scores.get) if family_scores else "UNKNOWN"
    
    return {
        "all_plans": results,
        "primary_plan": results[0] if results else None,
        "secondary_plan": results[1] if len(results) > 1 else None,
        "best_family": best_family,
        "family_scores": family_scores
    }