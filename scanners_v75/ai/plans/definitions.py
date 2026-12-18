# ============================================================
# PLAN DEFINITIONS - WEIGHTED VERSION
# ONLY PLAN_4 AND PLAN_6 ARE ACTIVE
# PLAN_1, PLAN_2, PLAN_3, PLAN_5 ARE DISABLED (commented out)
# ============================================================

PLANS = {
    # ============================================================
    # DISABLED PLANS (commented out for future use)
    # ============================================================
    
    # "PLAN_1_ACCUMULATION_DUMP": {
    #     "name": "شکار ریزش با انباشت خریداران",
    #     "family": "REVERSAL",
    #     "description": "ورود در انتهای ریزش با تأیید انباشت خریداران",
    #     "weight": 1.6,
    #     "risk": "LOW",
    #     "conditions": {
    #         "dump": {"field": "change_24h", "range": [-25, -15], "weight": 15},
    #         "oi_increasing": {"field": "oi_change", "operator": ">", "threshold": 0, "weight": 12},
    #         "buy_pressure": {"field": "flow_imbalance", "operator": ">", "threshold": 0.55, "weight": 14},
    #         "liquidation": {"field": "liquidation_side", "value": "LONG", "weight": 10},
    #         "smart_money_conflict": {"field": "smart_money_conflict", "value": True, "weight": 10},
    #         "volume_spike": {"field": "volume_spike", "value": True, "weight": 8},
    #         "sweep": {"field": "sweep_detected", "value": True, "weight": 12},
    #         "wall": {"field": "wall_detected", "value": True, "weight": 8},
    #         "orderbook_imbalance": {"field": "orderbook_imbalance", "operator": ">", "threshold": 0.3, "weight": 6},
    #         "funding": {"field": "funding", "operator": "<", "threshold": -0.0003, "weight": 5}
    #     }
    # },
    
    # "PLAN_2_DISTRIBUTION_PUMP": {
    #     "name": "شکار رشد با توزیع فروشندگان",
    #     "family": "REVERSAL",
    #     "description": "ورود در انتهای رشد با تأیید توزیع فروشندگان",
    #     "weight": 1.6,
    #     "risk": "LOW",
    #     "conditions": {
    #         "pump": {"field": "change_24h", "range": [15, 25], "weight": 15},
    #         "oi_decreasing": {"field": "oi_change", "operator": "<", "threshold": 0, "weight": 12},
    #         "sell_pressure": {"field": "flow_imbalance", "operator": "<", "threshold": -0.55, "weight": 14},
    #         "liquidation": {"field": "liquidation_side", "value": "SHORT", "weight": 10},
    #         "smart_money_conflict": {"field": "smart_money_conflict", "value": True, "weight": 10},
    #         "volume_spike": {"field": "volume_spike", "value": True, "weight": 8},
    #         "sweep": {"field": "sweep_detected", "value": True, "weight": 12},
    #         "wall": {"field": "wall_detected", "value": True, "weight": 8},
    #         "orderbook_imbalance": {"field": "orderbook_imbalance", "operator": "<", "threshold": -0.3, "weight": 6},
    #         "funding": {"field": "funding", "operator": ">", "threshold": 0.0003, "weight": 5}
    #     }
    # },
    
    # "PLAN_3_WALL_REMOVAL_BREAKOUT": {
    #     "name": "شکار شکست با حذف وال",
    #     "family": "BREAKOUT",
    #     "description": "ورود در شکست سطح کلیدی با حذف وال",
    #     "weight": 1.5,
    #     "risk": "MEDIUM",
    #     "conditions": {
    #         "moderate_move": {"field": "change_24h", "range": [5, 10], "weight": 8},
    #         "oi_increasing": {"field": "oi_change", "operator": ">", "threshold": 0, "weight": 12},
    #         "flow_pressure": {"field": "flow_imbalance", "operator": "abs", "threshold": 0.65, "weight": 14},
    #         "volume_spike": {"field": "volume_ratio", "operator": ">", "threshold": 3, "weight": 14},
    #         "smart_money_confirmed": {"field": "smart_money_confirmed", "value": True, "weight": 10},
    #         "wall_removed": {"field": "wall_removal", "value": True, "weight": 16},
    #         "orderbook_imbalance": {"field": "orderbook_imbalance", "operator": "abs", "threshold": 0.4, "weight": 10},
    #         "liquidation_opposite": {"field": "liquidation_side", "operator": "opposite_direction", "weight": 8},
    #         "funding_neutral": {"field": "funding", "range": [-0.0003, 0.0003], "weight": 8}
    #     }
    # },
    
    # ============================================================
    # ACTIVE PLANS - ONLY PLAN_4 AND PLAN_6
    # ============================================================
    
    "PLAN_4_LIQUIDITY_SWEEP": {
        "name": "شکار نقدینگی",
        "family": "REVERSAL",
        "description": "ورود بعد از شکار نقدینگی و برگشت قیمت",
        "weight": 1.5,
        "risk": "LOW",
        "conditions": {
            "sweep": {"field": "sweep_detected", "value": True, "weight": 18},
            "sweep_strength": {"field": "sweep_strength", "operator": ">", "threshold": 0.6, "weight": 10},
            "early_reversal": {"field": "early_reversal", "value": True, "weight": 12},
            "oi_increasing": {"field": "oi_change", "operator": ">", "threshold": 0, "weight": 10},
            "flow_opposite": {"field": "flow_imbalance", "operator": "opposite_sweep", "weight": 12},
            "smart_money_conflict": {"field": "smart_money_conflict", "value": True, "weight": 10},
            "liquidation": {"field": "liquidation_score", "operator": ">", "threshold": 30, "weight": 8},
            "wall": {"field": "wall_detected", "value": True, "weight": 8},
            "funding_direction": {"field": "funding", "operator": "match_direction", "weight": 6},
            "orderbook_imbalance": {"field": "orderbook_imbalance", "operator": "abs", "threshold": 0.3, "weight": 6}
        }
    },
    
    # "PLAN_5_TREND_CONTINUATION": {
    #     "name": "شکار ادامه روند",
    #     "family": "CONTINUATION",
    #     "description": "ورود در ادامه روند با تأیید نقدینگی",
    #     "weight": 1.3,
    #     "risk": "MEDIUM",
    #     "conditions": {
    #         "trend": {"field": "change_24h", "range": [5, 10], "weight": 10},
    #         "oi_increasing": {"field": "oi_change", "operator": ">", "threshold": 0, "weight": 14},
    #         "flow_aligned": {"field": "flow_imbalance", "operator": "match_direction", "weight": 14},
    #         "smart_money_confirmed": {"field": "smart_money_confirmed", "value": True, "weight": 12},
    #         "volume_moderate": {"field": "volume_ratio", "range": [1, 3], "weight": 10},
    #         "no_sweep": {"field": "sweep_detected", "value": False, "weight": 10},
    #         "wall": {"field": "wall_detected", "value": True, "weight": 8},
    #         "orderbook_aligned": {"field": "orderbook_imbalance", "operator": "match_direction", "weight": 10},
    #         "funding_neutral": {"field": "funding", "range": [-0.0003, 0.0003], "weight": 6},
    #         "liquidation_opposite": {"field": "liquidation_side", "operator": "opposite_direction", "weight": 6}
    #     }
    # },
    
    "PLAN_6_DIVERGENCE_REVERSAL": {
        "name": "شکار برگشت با Divergence",
        "family": "REVERSAL",
        "description": "ورود در برگشت با تأیید Divergence OI/Price",
        "weight": 1.4,
        "risk": "LOW",
        "conditions": {
            "strong_move": {"field": "change_24h", "range": [10, 15], "weight": 10},
            "early_reversal": {"field": "early_reversal", "value": True, "weight": 14},
            "oi_divergence": {"field": "oi_divergence", "value": True, "weight": 16},
            "flow_opposite": {"field": "flow_imbalance", "operator": "opposite_direction", "weight": 12},
            "smart_money_conflict": {"field": "smart_money_conflict", "value": True, "weight": 10},
            "liquidation_opposite": {"field": "liquidation_side", "operator": "opposite_direction", "weight": 8},
            "volume_decreasing": {"field": "volume_acceleration", "operator": "<", "threshold": 0, "weight": 8},
            "sweep": {"field": "sweep_detected", "value": True, "weight": 8},
            "funding_direction": {"field": "funding", "operator": "match_direction", "weight": 6},
            "wall_opposite": {"field": "wall_side", "operator": "opposite_direction", "weight": 8}
        }
    }
}


# ============================================================
# PLAN FAMILIES - UPDATED (only active plans)
# ============================================================

PLAN_FAMILIES = {
    "REVERSAL": ["PLAN_4_LIQUIDITY_SWEEP", "PLAN_6_DIVERGENCE_REVERSAL"],
    # "BREAKOUT": ["PLAN_3_WALL_REMOVAL_BREAKOUT"],
    # "CONTINUATION": ["PLAN_5_TREND_CONTINUATION"]
}


# ============================================================
# PLAN NAMES (برای خروجی) - UPDATED
# ============================================================

PLAN_NAMES = {
    # "PLAN_1_ACCUMULATION_DUMP": "شکار ریزش با انباشت خریداران",
    # "PLAN_2_DISTRIBUTION_PUMP": "شکار رشد با توزیع فروشندگان",
    # "PLAN_3_WALL_REMOVAL_BREAKOUT": "شکار شکست با حذف وال",
    "PLAN_4_LIQUIDITY_SWEEP": "شکار نقدینگی",
    # "PLAN_5_TREND_CONTINUATION": "شکار ادامه روند",
    "PLAN_6_DIVERGENCE_REVERSAL": "شکار برگشت با Divergence"
}