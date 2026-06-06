from typing import List, Dict, Any, Tuple
from data_loader import DataRecord


def judge_hour_condition(
    record: DataRecord,
    thresholds: Dict[str, Any],
    standard_values: Dict[str, Any],
) -> Tuple[str, Dict[str, Any]]:
    red_kiln_temp = thresholds.get('red_kiln_temp', 380)
    shell_warning_temp = thresholds.get('shell_temp_warning', 320)
    std_current = standard_values.get('main_motor_current', 380)
    std_kiln_speed = standard_values.get('kiln_speed', 3.2)

    max_shell_temp = max(record.shell_temps)

    params = {
        'kiln_head_temp': record.kiln_head_temp,
        'kiln_tail_temp': record.kiln_tail_temp,
        'max_shell_temp': max_shell_temp,
        'kiln_speed': record.kiln_speed,
        'main_motor_current': record.main_motor_current,
        'shell_temps': record.shell_temps,
    }

    if max_shell_temp >= red_kiln_temp:
        return '红窑报警', params

    if record.kiln_head_temp > 1350 and record.kiln_speed < std_kiln_speed * 0.9:
        return '过烧', params

    if record.kiln_tail_temp < 850 and record.main_motor_current < std_current * 0.8:
        return '欠烧', params

    return '正常', params


def detect_ring_warning(
    records: List[DataRecord],
    thresholds: Dict[str, Any],
) -> List[Dict[str, Any]]:
    warning_temp = thresholds.get('shell_temp_warning', 320)
    warnings = []

    for zone_idx in range(6):
        zone_name = f"T{zone_idx + 1}"
        consecutive_hours = 0
        start_hour = None

        for i, record in enumerate(records):
            temp = record.shell_temps[zone_idx]
            if temp > warning_temp:
                if consecutive_hours == 0:
                    start_hour = record.hour
                consecutive_hours += 1
            else:
                if consecutive_hours >= 3:
                    warnings.append({
                        'zone': zone_name,
                        'start_hour': start_hour,
                        'end_hour': record.hour - 1,
                        'duration': consecutive_hours,
                        'max_temp': max(r.shell_temps[zone_idx] for r in records[start_hour:record.hour]),
                    })
                consecutive_hours = 0
                start_hour = None

        if consecutive_hours >= 3:
            end_idx = len(records) - 1
            warnings.append({
                'zone': zone_name,
                'start_hour': start_hour,
                'end_hour': records[end_idx].hour,
                'duration': consecutive_hours,
                'max_temp': max(r.shell_temps[zone_idx] for r in records[start_hour:end_idx + 1]),
            })

    return warnings


def analyze_conditions(
    records: List[DataRecord],
    thresholds: Dict[str, Any],
    standard_values: Dict[str, Any],
) -> Dict[str, Any]:
    hour_conditions = []
    for record in records:
        condition, params = judge_hour_condition(record, thresholds, standard_values)
        hour_conditions.append({
            'hour': record.hour,
            'time': record.time,
            'condition': condition,
            'params': params,
        })

    ring_warnings = detect_ring_warning(records, thresholds)

    events = []

    current_event = None
    for hc in hour_conditions:
        cond = hc['condition']
        if cond != '正常':
            if current_event is None or current_event['type'] != cond:
                if current_event is not None:
                    events.append(current_event)
                current_event = {
                    'type': cond,
                    'start_time': hc['time'],
                    'end_time': hc['time'],
                    'duration': 1,
                    'params': hc['params'],
                }
            else:
                current_event['end_time'] = hc['time']
                current_event['duration'] += 1
                p = hc['params']
                cp = current_event['params']
                cp['kiln_head_temp'] = max(cp['kiln_head_temp'], p['kiln_head_temp'])
                cp['kiln_tail_temp'] = min(cp['kiln_tail_temp'], p['kiln_tail_temp'])
                cp['max_shell_temp'] = max(cp['max_shell_temp'], p['max_shell_temp'])
        else:
            if current_event is not None:
                events.append(current_event)
                current_event = None

    if current_event is not None:
        events.append(current_event)

    for rw in ring_warnings:
        events.append({
            'type': '结圈预警',
            'start_time': f"{rw['start_hour']:02d}:00",
            'end_time': f"{rw['end_hour']:02d}:00",
            'duration': rw['duration'],
            'params': {
                'zone': rw['zone'],
                'max_temp': rw['max_temp'],
            },
        })

    events.sort(key=lambda e: e['start_time'])

    condition_counts = {}
    for hc in hour_conditions:
        cond = hc['condition']
        condition_counts[cond] = condition_counts.get(cond, 0) + 1

    return {
        'hour_conditions': hour_conditions,
        'events': events,
        'condition_counts': condition_counts,
        'ring_warnings': ring_warnings,
    }
