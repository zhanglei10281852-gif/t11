import math
from datetime import datetime
from typing import List, Dict, Any, Tuple
from data_loader import DataRecord


def analyze_overview(records: List[DataRecord]) -> Dict[str, Any]:
    total_kiln_output = sum(r.kiln_output for r in records)
    total_cement_output = sum(r.cement_output for r in records)
    total_coal = sum(r.coal_consumption for r in records)
    total_power = sum(r.power_consumption for r in records)

    coal_per_ton = total_coal / total_kiln_output if total_kiln_output > 0 else 0
    power_per_ton = total_power / total_kiln_output if total_kiln_output > 0 else 0

    return {
        'total_kiln_output': total_kiln_output,
        'total_cement_output': total_cement_output,
        'total_coal': total_coal,
        'total_power': total_power,
        'coal_per_ton': coal_per_ton,
        'power_per_ton': power_per_ton,
    }


def analyze_shifts(records: List[DataRecord], shifts: Dict[str, List[int]]) -> Dict[str, Any]:
    shift_data = {}

    for shift_name, (start_hour, end_hour) in shifts.items():
        shift_records = [r for r in records if start_hour <= r.hour < end_hour]

        total_output = sum(r.kiln_output for r in shift_records)
        total_coal = sum(r.coal_consumption for r in shift_records)
        total_power = sum(r.power_consumption for r in shift_records)

        coal_per_ton = total_coal / total_output if total_output > 0 else 0
        power_per_ton = total_power / total_output if total_output > 0 else 0

        shift_data[shift_name] = {
            'total_output': total_output,
            'total_coal': total_coal,
            'total_power': total_power,
            'coal_per_ton': coal_per_ton,
            'power_per_ton': power_per_ton,
            'hours': len(shift_records),
        }

    best_shift = None
    worst_shift = None
    min_coal_per_ton = float('inf')
    max_coal_per_ton = 0

    for shift_name, data in shift_data.items():
        if data['coal_per_ton'] < min_coal_per_ton and data['total_output'] > 0:
            min_coal_per_ton = data['coal_per_ton']
            best_shift = shift_name
        if data['coal_per_ton'] > max_coal_per_ton and data['total_output'] > 0:
            max_coal_per_ton = data['coal_per_ton']
            worst_shift = shift_name

    return {
        'shifts': shift_data,
        'best_shift': best_shift,
        'worst_shift': worst_shift,
    }


def analyze_production_progress(
    today_output: float,
    monthly_plan: float,
    cumulative_before: float,
    history_data: List[Dict[str, Any]],
    date_str: str,
) -> Dict[str, Any]:
    cumulative_total = cumulative_before + today_output
    progress = cumulative_total / monthly_plan * 100 if monthly_plan > 0 else 0

    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        dt = datetime.strptime(date_str, '%Y%m%d')

    day_of_month = dt.day
    days_in_month = 30

    remaining_days = days_in_month - day_of_month

    recent_avg = 0
    if history_data:
        recent_outputs = [d['total_kiln_output'] for d in history_data[-7:]]
        recent_avg = sum(recent_outputs) / len(recent_outputs) if recent_outputs else 0
    else:
        recent_avg = today_output

    predicted_end = cumulative_total + remaining_days * recent_avg
    gap = predicted_end - monthly_plan
    will_complete = gap >= 0

    return {
        'cumulative_total': cumulative_total,
        'monthly_plan': monthly_plan,
        'progress': progress,
        'remaining_days': remaining_days,
        'recent_avg': recent_avg,
        'predicted_end': predicted_end,
        'gap': gap,
        'will_complete': will_complete,
    }


def analyze_equipment(records: List[DataRecord], thresholds: Dict[str, Any], standard_values: Dict[str, Any]) -> Dict[str, Any]:
    operating_hours = sum(1 for r in records if r.kiln_output > 0)
    kiln_operation_rate = operating_hours / 24 * 100

    mill_rates = [r.mill_operation_rate for r in records]
    avg_mill_rate = sum(mill_rates) / len(mill_rates) if mill_rates else 0

    kiln_speeds = [r.kiln_speed for r in records if r.kiln_output > 0]
    if kiln_speeds:
        avg_speed = sum(kiln_speeds) / len(kiln_speeds)
        variance = sum((s - avg_speed) ** 2 for s in kiln_speeds) / len(kiln_speeds)
        kiln_speed_std = math.sqrt(variance)
    else:
        avg_speed = 0
        kiln_speed_std = 0

    speed_std_threshold = thresholds.get('kiln_speed_std', 0.3)
    kiln_speed_unstable = kiln_speed_std > speed_std_threshold

    currents = [r.main_motor_current for r in records if r.kiln_output > 0]
    if currents:
        avg_current = sum(currents) / len(currents)
        variance = sum((c - avg_current) ** 2 for c in currents) / len(currents)
        current_std = math.sqrt(variance)
    else:
        avg_current = 0
        current_std = 0

    std_current = standard_values.get('main_motor_current', 380)
    current_std_ratio = current_std / std_current if std_current > 0 else 0
    current_std_threshold = thresholds.get('current_std_ratio', 0.1)
    current_unstable = current_std_ratio > current_std_threshold

    shutdown_periods = []
    in_shutdown = False
    shutdown_start = 0
    total_shutdown_hours = 0

    for r in records:
        if r.kiln_output <= 0 and not in_shutdown:
            in_shutdown = True
            shutdown_start = r.hour
        elif r.kiln_output > 0 and in_shutdown:
            in_shutdown = False
            duration = r.hour - shutdown_start
            shutdown_periods.append({
                'start': f"{shutdown_start:02d}:00",
                'end': f"{r.hour:02d}:00",
                'duration': duration,
            })
            total_shutdown_hours += duration

    if in_shutdown:
        duration = 24 - shutdown_start
        shutdown_periods.append({
            'start': f"{shutdown_start:02d}:00",
            'end': "24:00",
            'duration': duration,
        })
        total_shutdown_hours += duration

    return {
        'kiln_operation_rate': kiln_operation_rate,
        'avg_mill_rate': avg_mill_rate,
        'avg_kiln_speed': avg_speed,
        'kiln_speed_std': kiln_speed_std,
        'kiln_speed_unstable': kiln_speed_unstable,
        'avg_current': avg_current,
        'current_std': current_std,
        'current_std_ratio': current_std_ratio,
        'current_unstable': current_unstable,
        'shutdown_periods': shutdown_periods,
        'total_shutdown_hours': total_shutdown_hours,
    }


def analyze_energy_benchmark(
    coal_per_ton: float,
    power_per_ton: float,
    benchmarks: Dict[str, float],
    history_data: List[Dict[str, Any]],
) -> Dict[str, Any]:
    benchmark_coal = benchmarks.get('coal_per_ton', 0.145)
    benchmark_power = benchmarks.get('power_per_ton', 62)

    coal_deviation = (coal_per_ton - benchmark_coal) / benchmark_coal * 100 if benchmark_coal > 0 else 0
    power_deviation = (power_per_ton - benchmark_power) / benchmark_power * 100 if benchmark_power > 0 else 0

    coal_trend = []
    power_trend = []
    if history_data:
        for d in history_data[-7:]:
            coal_trend.append({'date': d['date'], 'value': d['coal_per_ton']})
            power_trend.append({'date': d['date'], 'value': d['power_per_ton']})

    return {
        'coal_per_ton': coal_per_ton,
        'power_per_ton': power_per_ton,
        'benchmark_coal': benchmark_coal,
        'benchmark_power': benchmark_power,
        'coal_deviation': coal_deviation,
        'power_deviation': power_deviation,
        'coal_trend': coal_trend,
        'power_trend': power_trend,
    }


def analyze_emissions(records: List[DataRecord], thresholds: Dict[str, Any]) -> Dict[str, Any]:
    nox_limit = thresholds.get('nox_limit', 320)
    dust_limit = thresholds.get('dust_limit', 30)

    nox_records = [r.nox_concentration for r in records]
    dust_records = [r.dust_concentration for r in records]

    avg_nox = sum(nox_records) / len(nox_records) if nox_records else 0
    avg_dust = sum(dust_records) / len(dust_records) if dust_records else 0

    nox_exceed_events = []
    for r in records:
        if r.nox_concentration > nox_limit:
            exceed_ratio = (r.nox_concentration - nox_limit) / nox_limit * 100
            nox_exceed_events.append({
                'time': r.time,
                'value': r.nox_concentration,
                'limit': nox_limit,
                'exceed_ratio': exceed_ratio,
            })

    dust_exceed_events = []
    for r in records:
        if r.dust_concentration > dust_limit:
            exceed_ratio = (r.dust_concentration - dust_limit) / dust_limit * 100
            dust_exceed_events.append({
                'time': r.time,
                'value': r.dust_concentration,
                'limit': dust_limit,
                'exceed_ratio': exceed_ratio,
            })

    return {
        'avg_nox': avg_nox,
        'avg_dust': avg_dust,
        'nox_limit': nox_limit,
        'dust_limit': dust_limit,
        'nox_exceed_events': nox_exceed_events,
        'dust_exceed_events': dust_exceed_events,
        'has_nox_exceed': len(nox_exceed_events) > 0,
        'has_dust_exceed': len(dust_exceed_events) > 0,
    }


def generate_suggestions(
    condition_events: List[Dict[str, Any]],
    energy_data: Dict[str, Any],
    emission_data: Dict[str, Any],
    equipment_data: Dict[str, Any],
) -> List[Dict[str, str]]:
    suggestions = []

    event_types = set(e['type'] for e in condition_events)

    if '红窑报警' in event_types:
        suggestions.append({
            'category': '工况异常',
            'issue': '检测到红窑报警',
            'suggestion': '建议立即降速减料，密切观察筒体温度变化，必要时停窑检查耐火砖情况。'
        })

    if '过烧' in event_types:
        suggestions.append({
            'category': '工况异常',
            'issue': '存在过烧工况',
            'suggestion': '建议适当降低喂煤量，检查窑速是否匹配，防止熟料过烧影响质量。'
        })

    if '欠烧' in event_types:
        suggestions.append({
            'category': '工况异常',
            'issue': '存在欠烧工况',
            'suggestion': '建议检查火嘴燃烧状态，优化通风系统，适当增加喂煤量。'
        })

    if '结圈预警' in event_types:
        suggestions.append({
            'category': '工况预警',
            'issue': '检测到结圈预警',
            'suggestion': '建议调整煅烧制度，适当变化窑速和喂煤量，防止结圈形成。'
        })

    if energy_data['coal_deviation'] > 10:
        suggestions.append({
            'category': '能耗偏高',
            'issue': f'吨煤耗高于标杆值{energy_data["coal_deviation"]:.1f}%',
            'suggestion': '建议优化配料方案，检查煤粉质量和燃烧效率，降低煤耗。'
        })

    if energy_data['power_deviation'] > 10:
        suggestions.append({
            'category': '能耗偏高',
            'issue': f'吨电耗高于标杆值{energy_data["power_deviation"]:.1f}%',
            'suggestion': '建议检查设备运行效率，优化用电负荷分配，采用峰谷电价策略。'
        })

    if emission_data['has_nox_exceed']:
        suggestions.append({
            'category': '环保排放',
            'issue': f"NOx超标 {len(emission_data['nox_exceed_events'])} 次",
            'suggestion': '建议检查脱硝系统运行状态，优化燃烧工况，确保NOx达标排放。'
        })

    if emission_data['has_dust_exceed']:
        suggestions.append({
            'category': '环保排放',
            'issue': f"粉尘超标 {len(emission_data['dust_exceed_events'])} 次",
            'suggestion': '建议检查除尘器运行状态，及时更换滤袋，确保粉尘达标排放。'
        })

    if equipment_data['kiln_speed_unstable']:
        suggestions.append({
            'category': '设备运行',
            'issue': '窑速波动较大',
            'suggestion': '建议检查窑传动系统和托轮状况，确保窑体平稳运行。'
        })

    if equipment_data['current_unstable']:
        suggestions.append({
            'category': '设备运行',
            'issue': '主电机电流波动较大',
            'suggestion': '建议检查电机和减速箱运行状态，关注窑内物料负荷变化。'
        })

    if equipment_data['total_shutdown_hours'] > 0:
        suggestions.append({
            'category': '设备运行',
            'issue': f"窑停机 {equipment_data['total_shutdown_hours']} 小时",
            'suggestion': '建议分析停机原因，制定设备维护计划，减少非计划停机。'
        })

    return suggestions
