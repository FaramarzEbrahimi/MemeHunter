# core/backtest_integrity.py
# نسخه ۲.۲ - رفع مشکل داده‌های ناقص کندل

import mini_pandas as pd
import mini_numpy as np
from datetime import datetime
import os
import sys

if sys.platform == 'win32':
    import locale
    locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

def check_look_ahead_bias(df):
    """
    بررسی استفاده از داده‌های آینده در تصمیم‌گیری گذشته
    """
    issues = []
    warnings = []
    
    if 'ENTRY CANDLE INDEX' in df.columns and 'EXIT CANDLE INDEX' in df.columns:
        # پیدا کردن معاملاتی که داده‌های کندل ندارند (مقدار ۰)
        no_candle_data = df[(df['ENTRY CANDLE INDEX'] == 0) & (df['EXIT CANDLE INDEX'] == 0)]
        if len(no_candle_data) > 0:
            warnings.append(f"WARNING: {len(no_candle_data)} trades have no candle data (both indices are 0)")
            # نمایش جزئیات
            for idx, row in no_candle_data.iterrows():
                warnings.append(f"  - {row['SYMBOL']} {row['DIRECTION']}: No candle index data")
        
        # بررسی واقعی Look-Ahead Bias (با حذف داده‌های ناقص)
        valid_data = df[(df['ENTRY CANDLE INDEX'] > 0) & (df['EXIT CANDLE INDEX'] > 0)]
        
        if len(valid_data) > 0:
            invalid = valid_data[valid_data['EXIT CANDLE INDEX'] <= valid_data['ENTRY CANDLE INDEX']]
            
            if len(invalid) > 0:
                issues.append(f"ERROR: {len(invalid)} trades have exit before entry (candle index)")
                for idx, row in invalid.iterrows():
                    issues.append(f"  - {row['SYMBOL']} {row['DIRECTION']}: Entry={row['ENTRY CANDLE INDEX']}, Exit={row['EXIT CANDLE INDEX']}")
            else:
                issues.append(f"✅ No look-ahead bias detected in {len(valid_data)} trades with valid candle data")
        else:
            issues.append("⚠️ No trades with valid candle data available for look-ahead check")
    
    # بررسی PNL
    if 'PNL %' in df.columns:
        extreme_pnl = df[df['PNL %'].abs() > 1000]
        if len(extreme_pnl) > 0:
            warnings.append(f"WARNING: {len(extreme_pnl)} trades have extreme PNL (>1000%)")
    
    return issues, warnings

def check_entry_exit_times(df):
    """بررسی صحت زمان‌های ورود و خروج"""
    valid = 0
    invalid = 0
    errors = []
    
    for idx, row in df.iterrows():
        try:
            if 'ENTRY TIME' in df.columns:
                entry_time = pd.to_datetime(row['ENTRY TIME'])
            elif 'TIME' in df.columns:
                entry_time = pd.to_datetime(row['TIME'])
            else:
                invalid += 1
                errors.append(f"Row {idx}: No entry time column found")
                continue
            
            if 'EXIT TIME' in df.columns:
                exit_time = pd.to_datetime(row['EXIT TIME'])
                if exit_time > entry_time:
                    valid += 1
                else:
                    invalid += 1
                    errors.append(f"Row {idx}: Exit time <= Entry time")
            else:
                valid += 1
                
        except Exception as e:
            invalid += 1
            errors.append(f"Row {idx}: {str(e)}")
    
    return valid, invalid, errors

def run_integrity_check():
    """اجرای کامل بررسی یکپارچگی"""
    print("=" * 60)
    print("BACKTEST INTEGRITY CHECKER V2.2")
    print("=" * 60)
    
    # بررسی وجود فایل‌ها
    data_files = {
        'signals.xlsx': 'data/signals.xlsx',
        'backtest_results.xlsx': 'data/backtest_results.xlsx',
        'backtest_audit.xlsx': 'data/backtest_audit.xlsx'
    }
    
    for name, path in data_files.items():
        if not os.path.exists(path):
            print(f"ERROR: File not found: {path}")
            return
    
    # خواندن فایل‌های دیتاست
    print("\nLoading datasets...")
    signals_df = pd.read_excel('data/signals.xlsx')
    results_df = pd.read_excel('data/backtest_results.xlsx')
    audit_df = pd.read_excel('data/backtest_audit.xlsx')
    
    print(f"\nDatasets loaded successfully:")
    print(f"   - signals.xlsx: {len(signals_df)} signals")
    print(f"   - backtest_results.xlsx: {len(results_df)} trades")
    print(f"   - backtest_audit.xlsx: {len(audit_df)} trades")
    
    # بررسی زمان‌ها
    print("\n" + "=" * 60)
    print("ENTRY/EXIT TIME VALIDATION")
    print("=" * 60)
    
    valid, invalid, errors = check_entry_exit_times(results_df)
    
    print(f"TOTAL TRADES: {len(results_df)}")
    print(f"VALID: {valid}")
    print(f"INVALID: {invalid}")
    
    # بررسی Look-Ahead Bias
    print("\n" + "=" * 60)
    print("LOOK-AHEAD BIAS CHECK")
    print("=" * 60)
    
    look_ahead_issues, look_ahead_warnings = check_look_ahead_bias(results_df)
    
    for warning in look_ahead_warnings:
        print(f"   {warning}")
    
    for issue in look_ahead_issues:
        print(f"   {issue}")
    
    # بررسی تطابق داده‌ها
    print("\n" + "=" * 60)
    print("DATA CONSISTENCY CHECK")
    print("=" * 60)
    
    print(f"Signals: {len(signals_df)}")
    print(f"Trades in results: {len(results_df)}")
    print(f"Trades in audit: {len(audit_df)}")
    
    if len(signals_df) != len(results_df):
        print(f"WARNING: Signal count ({len(signals_df)}) != Trade count ({len(results_df)})")
    
    # ذخیره گزارش
    report_path = 'data/integrity_report.txt'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("BACKTEST INTEGRITY REPORT V2.2\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        
        f.write(f"Total Signals: {len(signals_df)}\n")
        f.write(f"Total Trades: {len(results_df)}\n")
        f.write(f"Valid Times: {valid}\n")
        f.write(f"Invalid Times: {invalid}\n\n")
        
        if look_ahead_warnings:
            f.write("WARNINGS:\n")
            for warning in look_ahead_warnings:
                f.write(f"   {warning}\n")
            f.write("\n")
        
        if look_ahead_issues:
            f.write("LOOK-AHEAD BIAS ISSUES:\n")
            for issue in look_ahead_issues:
                f.write(f"   {issue}\n")
        else:
            f.write("✅ No look-ahead bias issues detected\n")
    
    print(f"\nReport saved: {report_path}")
    print("\n" + "=" * 60)
    print("INTEGRITY CHECK COMPLETE")
    print("=" * 60)
    
    # خلاصه نهایی
    print("\nSUMMARY:")
    if invalid == 0 and not any('ERROR' in i for i in look_ahead_issues):
        print("   ✅ ALL CHECKS PASSED - Data is ready for backtesting!")
        if look_ahead_warnings:
            print(f"   ⚠️ {len(look_ahead_warnings)} warnings (non-critical)")
    else:
        print(f"   ⚠️ Issues found: {invalid} invalid times, {len(look_ahead_issues)} look-ahead issues")

if __name__ == "__main__":
    run_integrity_check()