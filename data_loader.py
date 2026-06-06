import csv
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any


class DataRecord:
    def __init__(self, row: Dict[str, str]):
        self.time = row['时间']
        self.hour = int(self.time.split(':')[0])
        self.kiln_output = float(row['窑产量(吨/小时)'])
        self.cumulative_output = float(row['熟料累计产量(吨)'])
        self.coal_consumption = float(row['煤耗(吨/小时)'])
        self.power_consumption = float(row['电耗(kWh/小时)'])
        self.kiln_head_temp = float(row['窑头温度(℃)'])
        self.kiln_tail_temp = float(row['窑尾温度(℃)'])
        self.shell_temps = [
            float(row['T1(℃)']),
            float(row['T2(℃)']),
            float(row['T3(℃)']),
            float(row['T4(℃)']),
            float(row['T5(℃)']),
            float(row['T6(℃)']),
        ]
        self.kiln_speed = float(row['窑速(转/分)'])
        self.main_motor_current = float(row['主电机电流(A)'])
        self.mill_operation_rate = float(row['磨机运转率(%)'])
        self.cement_output = float(row['水泥产量(吨/小时)'])
        self.flue_gas_temp = float(row['排放烟气温度(℃)'])
        self.nox_concentration = float(row['NOx排放浓度(mg/m³)'])
        self.dust_concentration = float(row['粉尘排放浓度(mg/m³)'])


def load_csv(filepath: str) -> List[DataRecord]:
    records = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(DataRecord(row))
    return records


def load_config(filepath: str) -> Dict[str, Any]:
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_history_data(history_dir: str, date_str: str, days: int = 7) -> List[Dict[str, Any]]:
    history = []
    try:
        current_date = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        current_date = datetime.strptime(date_str, '%Y%m%d')

    for i in range(1, days + 1):
        target_date = current_date - timedelta(days=i)
        date_str_fmt = target_date.strftime('%Y%m%d')
        filename = f"{date_str_fmt}.csv"
        filepath = os.path.join(history_dir, filename)

        if os.path.exists(filepath):
            try:
                records = load_csv(filepath)
                daily = compute_daily_summary(records, date_str_fmt)
                history.append(daily)
            except Exception:
                pass

    history.sort(key=lambda x: x['date'])
    return history


def compute_daily_summary(records: List[DataRecord], date_str: str) -> Dict[str, Any]:
    total_kiln_output = sum(r.kiln_output for r in records)
    total_cement_output = sum(r.cement_output for r in records)
    total_coal = sum(r.coal_consumption for r in records)
    total_power = sum(r.power_consumption for r in records)

    coal_per_ton = total_coal / total_kiln_output if total_kiln_output > 0 else 0
    power_per_ton = total_power / total_kiln_output if total_kiln_output > 0 else 0

    operating_hours = sum(1 for r in records if r.kiln_output > 0)
    kiln_operation_rate = operating_hours / 24 * 100

    avg_mill_rate = sum(r.mill_operation_rate for r in records) / len(records) if records else 0

    avg_nox = sum(r.nox_concentration for r in records) / len(records) if records else 0
    avg_dust = sum(r.dust_concentration for r in records) / len(records) if records else 0

    return {
        'date': date_str,
        'total_kiln_output': total_kiln_output,
        'total_cement_output': total_cement_output,
        'total_coal': total_coal,
        'total_power': total_power,
        'coal_per_ton': coal_per_ton,
        'power_per_ton': power_per_ton,
        'kiln_operation_rate': kiln_operation_rate,
        'avg_mill_rate': avg_mill_rate,
        'avg_nox': avg_nox,
        'avg_dust': avg_dust,
    }
