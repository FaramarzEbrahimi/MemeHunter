"""
Phase 4: Statistical Validation Module
MemeHunter V8.9 - Feature Significance Analysis

این ماژول عملکرد هر Feature را در سیگنال‌های گذشته تحلیل می‌کند
و Featureهای بی‌اثر را برای حذف یا تعدیل وزن شناسایی می‌کند.
"""

import mini_pandas as pd
import mini_numpy as np
from pathlib import Path
from datetime import datetime
import json
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')


class StatisticalValidator:
    """
    تحلیلگر آماری Featureهای MemeHunter
    
    قابلیت‌ها:
    - محاسبه نرخ موفقیت هر Feature به صورت مجزا
    - شناسایی Featureهای با بیشترین/کمترین تأثیر
    - پیشنهاد وزن‌های بهینه بر اساس داده‌های واقعی
    - تولید گزارش کامل Excel و Text
    """
    
    # تعریف Featureها و ستون‌های مربوطه در فایل Excel
    FEATURES_MAP = {
        'volume_acceleration': {
            'column': 'volume_acceleration',
            'type': 'numeric',
            'weight': 0.0,
            'description': 'شتاب حجم (تأیید روند)'
        },
        'volume_ratio': {
            'column': 'volume_ratio',
            'type': 'numeric',
            'weight': 0.0,
            'description': 'نسبت حجم به میانگین'
        },
        'oi_relationship': {
            'column': 'oi_relationship',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'رابطه OI/Volume (STRONG/WEAK)'
        },
        'sweep_detected': {
            'column': 'sweep_detected',
            'type': 'boolean',
            'weight': 0.0,
            'description': 'تشخیص شکار نقدینگی'
        },
        'liquidation_side': {
            'column': 'liquidation_side',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'سمت فشار لیکوییدیشن'
        },
        'flow_pressure': {
            'column': 'flow_pressure',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'فشار سفارشات (BUY/SELL/NEUTRAL)'
        },
        'smart_money_direction': {
            'column': 'smart_money_direction',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'جهت Smart Money'
        },
        'market_structure': {
            'column': 'market_structure',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'ساختار بازار (BULLISH/BEARISH)'
        },
        'order_block': {
            'column': 'order_block',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'وجود Order Block'
        },
        'fvg': {
            'column': 'fvg',
            'type': 'categorical',
            'weight': 0.0,
            'description': 'وجود FVG'
        }
    }
    
    def __init__(self, data_path: str = None):
        """
        Args:
            data_path: مسیر فایل backtest_results.xlsx
        """
        if data_path is None:
            self.data_path = Path(__file__).parent.parent / 'data' / 'backtest_results.xlsx'
        else:
            self.data_path = Path(data_path)
        
        self.output_dir = Path(__file__).parent.parent / 'data'
        self.df = None
        self.analysis_results = {}
        self.feature_weights = {}
        
        print(f"[VALIDATOR] 📊 Statistical Validator V1.0")
        print(f"[VALIDATOR] 📁 Data path: {self.data_path}")
        
    def load_data(self) -> bool:
        """بارگذاری داده از فایل Excel"""
        try:
            if not self.data_path.exists():
                print(f"[VALIDATOR] ❌ File not found: {self.data_path}")
                return False
            
            self.df = pd.read_excel(self.data_path, sheet_name='Backtest')
            print(f"[VALIDATOR] ✅ Loaded {len(self.df)} signals")
            print(f"[VALIDATOR] 📋 Columns: {list(self.df.columns)}")
            
            # نمایش آمار اولیه
            wins = len(self.df[self.df['RESULT'] == 'TP1 HIT'])
            losses = len(self.df[self.df['RESULT'] == 'STOP LOSS'])
            no_hit = len(self.df[self.df['RESULT'] == 'NO HIT'])
            total = len(self.df)
            
            print(f"[VALIDATOR] 📊 Win: {wins}, Loss: {losses}, No Hit: {no_hit}, Total: {total}")
            print(f"[VALIDATOR] 📊 Win Rate: {wins/total*100:.1f}%")
            
            return True
            
        except Exception as e:
            print(f"[VALIDATOR] ❌ Error loading data: {e}")
            return False
    
    def parse_features(self) -> None:
        """استخراج Featureها از داده"""
        print(f"\n[VALIDATOR] 🔍 Parsing features...")
        
        # استخراج Featureها از ستون REASON
        for idx, row in self.df.iterrows():
            reason_text = str(row.get('REASON', ''))
            features = {}
            
            # تشخیص Featureها در متن REASON
            if 'Volume Acceleration' in reason_text:
                features['volume_acceleration'] = True
            if 'OI/Volume Relationship' in reason_text or 'Strong OI/Volume' in reason_text:
                features['oi_relationship'] = 'STRONG'
            elif 'Weak OI/Volume' in reason_text:
                features['oi_relationship'] = 'WEAK'
            else:
                features['oi_relationship'] = 'UNKNOWN'
            
            if 'Liquidation Pressure' in reason_text:
                if 'SHORT' in reason_text:
                    features['liquidation_side'] = 'SHORT'
                elif 'LONG' in reason_text:
                    features['liquidation_side'] = 'LONG'
                else:
                    features['liquidation_side'] = 'UNKNOWN'
            
            if 'SMART_MONEY_CONFIRMED' in reason_text:
                features['smart_money_direction'] = 'CONFIRMED'
            elif 'SMART_MONEY_CONFLICT' in reason_text:
                features['smart_money_direction'] = 'CONFLICT'
            else:
                features['smart_money_direction'] = 'NEUTRAL'
            
            if 'BULLISH_STRUCTURE' in reason_text:
                features['market_structure'] = 'BULLISH'
            elif 'BEARISH_STRUCTURE' in reason_text:
                features['market_structure'] = 'BEARISH'
            else:
                features['market_structure'] = 'UNKNOWN'
            
            if 'BEARISH_ORDER_BLOCK' in reason_text or 'BULLISH_ORDER_BLOCK' in reason_text:
                features['order_block'] = 'PRESENT'
            else:
                features['order_block'] = 'ABSENT'
            
            if 'BEARISH_FVG' in reason_text or 'BULLISH_FVG' in reason_text:
                features['fvg'] = 'PRESENT'
            else:
                features['fvg'] = 'ABSENT'
            
            # ذخیره در دیتافریم
            for key, value in features.items():
                if key not in self.df.columns:
                    self.df[key] = None
                self.df.at[idx, key] = value
    
    def calculate_feature_effectiveness(self) -> Dict:
        """
        محاسبه نرخ موفقیت هر Feature
        
        Returns:
            Dict: نتایج تحلیل هر Feature
        """
        print(f"\n[VALIDATOR] 📊 Calculating feature effectiveness...")
        
        results = {}
        
        for feature_name, feature_info in self.FEATURES_MAP.items():
            col = feature_info['column']
            ftype = feature_info['type']
            
            if col not in self.df.columns:
                results[feature_name] = {'error': 'Column not found'}
                continue
            
            # حذف مقادیر None/NaN
            valid_data = self.df[self.df[col].notna()]
            if len(valid_data) == 0:
                results[feature_name] = {'error': 'No valid data'}
                continue
            
            # محاسبه برای Featureهای عددی
            if ftype == 'numeric':
                # تقسیم به گروه‌های بالا/پایین
                median = valid_data[col].median()
                high_group = valid_data[valid_data[col] >= median]
                low_group = valid_data[valid_data[col] < median]
                
                high_win = len(high_group[high_group['RESULT'] == 'TP1 HIT'])
                low_win = len(low_group[low_group['RESULT'] == 'TP1 HIT'])
                
                results[feature_name] = {
                    'type': 'numeric',
                    'high_win_rate': high_win / len(high_group) * 100 if len(high_group) > 0 else 0,
                    'low_win_rate': low_win / len(low_group) * 100 if len(low_group) > 0 else 0,
                    'high_count': len(high_group),
                    'low_count': len(low_group),
                    'description': feature_info['description'],
                    'effect_size': (high_win / len(high_group) if len(high_group) > 0 else 0) - 
                                  (low_win / len(low_group) if len(low_group) > 0 else 0)
                }
            
            # محاسبه برای Featureهای دسته‌بندی
            else:
                categories = valid_data[col].unique()
                cat_results = {}
                
                for cat in categories:
                    if pd.isna(cat):
                        continue
                    cat_data = valid_data[valid_data[col] == cat]
                    wins = len(cat_data[cat_data['RESULT'] == 'TP1 HIT'])
                    win_rate = wins / len(cat_data) * 100 if len(cat_data) > 0 else 0
                    
                    cat_results[str(cat)] = {
                        'count': len(cat_data),
                        'wins': wins,
                        'win_rate': win_rate
                    }
                
                results[feature_name] = {
                    'type': 'categorical',
                    'categories': cat_results,
                    'description': feature_info['description']
                }
        
        self.analysis_results = results
        return results
    
    def calculate_optimal_weights(self) -> Dict:
        """
        محاسبه وزن‌های بهینه بر اساس داده‌های واقعی
        
        Returns:
            Dict: وزن‌های پیشنهادی برای هر Feature
        """
        print(f"\n[VALIDATOR] ⚖️ Calculating optimal weights...")
        
        weights = {}
        
        for feature_name, result in self.analysis_results.items():
            if 'error' in result:
                continue
            
            if result['type'] == 'numeric':
                # وزن = تفاوت نرخ موفقیت بین گروه بالا و پایین
                effect = result.get('effect_size', 0)
                # نرمال‌سازی به بازه 0-100
                weight = max(0, min(100, effect * 100))
                weights[feature_name] = {
                    'weight': weight,
                    'original_weight': self.FEATURES_MAP[feature_name]['weight'],
                    'effect_size': effect,
                    'description': result['description']
                }
            
            elif result['type'] == 'categorical':
                # برای Featureهای دسته‌بندی، بهترین دسته را پیدا کن
                best_win_rate = 0
                best_category = None
                
                for cat, data in result.get('categories', {}).items():
                    if data['win_rate'] > best_win_rate:
                        best_win_rate = data['win_rate']
                        best_category = cat
                
                # وزن بر اساس بهترین نرخ موفقیت
                weight = max(0, (best_win_rate - 50) * 2)  # 50% = وزن 0
                weights[feature_name] = {
                    'weight': weight,
                    'original_weight': self.FEATURES_MAP[feature_name]['weight'],
                    'best_category': best_category,
                    'best_win_rate': best_win_rate,
                    'description': result['description']
                }
        
        self.feature_weights = weights
        return weights
    
    def generate_report(self) -> None:
        """تولید گزارش کامل Excel و Text"""
        print(f"\n[VALIDATOR] 📝 Generating reports...")
        
        # گزارش Excel
        excel_path = self.output_dir / 'feature_analysis.xlsx'
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            
            # 1. خلاصه کلی
            summary_data = {
                'Feature': [],
                'Type': [],
                'Description': [],
                'Weight': [],
                'Effect_Size': [],
                'Recommendation': []
            }
            
            for feature_name, weight_data in self.feature_weights.items():
                if 'error' in self.analysis_results.get(feature_name, {}):
                    continue
                
                summary_data['Feature'].append(feature_name)
                summary_data['Type'].append(self.analysis_results[feature_name]['type'])
                summary_data['Description'].append(self.analysis_results[feature_name].get('description', ''))
                summary_data['Weight'].append(weight_data.get('weight', 0))
                summary_data['Effect_Size'].append(weight_data.get('effect_size', weight_data.get('best_win_rate', 0)))
                
                # توصیه
                if weight_data.get('weight', 0) > 20:
                    recommendation = '✅ KEEP (High Impact)'
                elif weight_data.get('weight', 0) > 10:
                    recommendation = '⚠️ REVIEW (Medium Impact)'
                else:
                    recommendation = '❌ REMOVE (Low Impact)'
                summary_data['Recommendation'].append(recommendation)
            
            df_summary = pd.DataFrame(summary_data)
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
            
            # 2. تحلیل دقیق هر Feature
            for feature_name, result in self.analysis_results.items():
                if 'error' in result:
                    continue
                
                if result['type'] == 'numeric':
                    detail_data = {
                        'Metric': ['High Group Win Rate', 'Low Group Win Rate', 'High Count', 'Low Count', 'Effect Size'],
                        'Value': [
                            result.get('high_win_rate', 0),
                            result.get('low_win_rate', 0),
                            result.get('high_count', 0),
                            result.get('low_count', 0),
                            result.get('effect_size', 0)
                        ]
                    }
                    df_detail = pd.DataFrame(detail_data)
                    df_detail.to_excel(writer, sheet_name=feature_name[:31], index=False)
                
                elif result['type'] == 'categorical':
                    rows = []
                    for cat, data in result.get('categories', {}).items():
                        rows.append({
                            'Category': cat,
                            'Count': data['count'],
                            'Wins': data['wins'],
                            'Win Rate %': data['win_rate']
                        })
                    df_detail = pd.DataFrame(rows)
                    df_detail.to_excel(writer, sheet_name=feature_name[:31], index=False)
        
        print(f"[VALIDATOR] ✅ Excel report: {excel_path}")
        
        # گزارش Text
        text_path = self.output_dir / 'feature_analysis_report.txt'
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("MEMEHUNTER V8.9 - FEATURE STATISTICAL ANALYSIS\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")
            
            f.write(f"Total Signals Analyzed: {len(self.df)}\n")
            f.write(f"Win Rate: {len(self.df[self.df['RESULT'] == 'TP1 HIT']) / len(self.df) * 100:.1f}%\n\n")
            
            f.write("-" * 70 + "\n")
            f.write("FEATURE EFFECTIVENESS RANKING (HIGH TO LOW)\n")
            f.write("-" * 70 + "\n\n")
            
            # مرتب‌سازی بر اساس وزن
            sorted_weights = sorted(
                self.feature_weights.items(),
                key=lambda x: x[1].get('weight', 0),
                reverse=True
            )
            
            for idx, (feature_name, weight_data) in enumerate(sorted_weights, 1):
                if 'error' in self.analysis_results.get(feature_name, {}):
                    continue
                
                f.write(f"{idx}. {feature_name}\n")
                f.write(f"   Description: {weight_data.get('description', 'N/A')}\n")
                f.write(f"   Weight: {weight_data.get('weight', 0):.1f}\n")
                
                if 'effect_size' in weight_data:
                    f.write(f"   Effect Size: {weight_data['effect_size']:.3f}\n")
                if 'best_win_rate' in weight_data:
                    f.write(f"   Best Category: {weight_data.get('best_category', 'N/A')}\n")
                    f.write(f"   Best Win Rate: {weight_data.get('best_win_rate', 0):.1f}%\n")
                f.write("\n")
            
            f.write("-" * 70 + "\n")
            f.write("RECOMMENDATIONS\n")
            f.write("-" * 70 + "\n\n")
            
            keep = []
            review = []
            remove = []
            
            for feature_name, weight_data in self.feature_weights.items():
                w = weight_data.get('weight', 0)
                if w > 20:
                    keep.append(feature_name)
                elif w > 10:
                    review.append(feature_name)
                else:
                    remove.append(feature_name)
            
            f.write("✅ KEEP (High Impact):\n")
            for k in keep:
                f.write(f"   - {k}\n")
            
            f.write("\n⚠️ REVIEW (Medium Impact):\n")
            for r in review:
                f.write(f"   - {r}\n")
            
            f.write("\n❌ REMOVE (Low Impact):\n")
            for r in remove:
                f.write(f"   - {r}\n")
            
            f.write("\n" + "=" * 70 + "\n")
            f.write("END OF REPORT\n")
        
        print(f"[VALIDATOR] ✅ Text report: {text_path}")
        print(f"[VALIDATOR] 📊 Report generation complete!")
    
    def run(self) -> Dict:
        """اجرای کامل تحلیل آماری"""
        print("\n" + "=" * 70)
        print("PHASE 4: STATISTICAL VALIDATION")
        print("=" * 70 + "\n")
        
        if not self.load_data():
            return {'status': 'error', 'message': 'Failed to load data'}
        
        self.parse_features()
        self.calculate_feature_effectiveness()
        self.calculate_optimal_weights()
        self.generate_report()
        
        print("\n" + "=" * 70)
        print("[VALIDATOR] ✅ Phase 4 Complete!")
        print("=" * 70)
        
        return {
            'status': 'success',
            'total_signals': len(self.df),
            'win_rate': len(self.df[self.df['RESULT'] == 'TP1 HIT']) / len(self.df) * 100,
            'feature_weights': self.feature_weights,
            'reports': {
                'excel': str(self.output_dir / 'feature_analysis.xlsx'),
                'text': str(self.output_dir / 'feature_analysis_report.txt')
            }
        }


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    validator = StatisticalValidator()
    result = validator.run()
    
    if result['status'] == 'success':
        print(f"\n📊 RESULTS:")
        print(f"   Total Signals: {result['total_signals']}")
        print(f"   Win Rate: {result['win_rate']:.1f}%")
        print(f"   Reports: {result['reports']}")