from typing import List, Dict, Any, Tuple


def _scale_value(value: float, min_val: float, max_val: float, height: float) -> float:
    if max_val == min_val:
        return height / 2
    return height - ((value - min_val) / (max_val - min_val)) * height


def _generate_x_labels(labels: List[str], count: int = 6) -> List[Tuple[int, str]]:
    if len(labels) <= count:
        return [(i, l) for i, l in enumerate(labels)]
    step = len(labels) / (count - 1)
    result = []
    for i in range(count):
        idx = int(i * step)
        if idx >= len(labels):
            idx = len(labels) - 1
        result.append((idx, labels[idx]))
    return result


def line_chart(
    series_list: List[Dict[str, Any]],
    x_labels: List[str],
    width: int = 800,
    height: int = 350,
    title: str = "",
    y_label: str = "",
    show_legend: bool = True,
    threshold: float = None,
    threshold_color: str = "#ff0000",
    highlight_zones: List[Dict[str, Any]] = None,
) -> str:
    padding_top = 40 if title else 15
    padding_bottom = 50
    padding_left = 70
    padding_right = 20
    chart_width = width - padding_left - padding_right
    chart_height = height - padding_top - padding_bottom

    all_values = []
    for series in series_list:
        all_values.extend(series['data'])
    if threshold is not None:
        all_values.append(threshold)

    if not all_values:
        all_values = [0, 1]

    min_val = min(all_values)
    max_val = max(all_values)
    if min_val == max_val:
        min_val = min_val * 0.9
        max_val = max_val * 1.1

    value_range = max_val - min_val
    min_val -= value_range * 0.05
    max_val += value_range * 0.05

    x_step = chart_width / (len(x_labels) - 1) if len(x_labels) > 1 else chart_width

    def x_pos(idx: int) -> float:
        return padding_left + idx * x_step

    def y_pos(val: float) -> float:
        return padding_top + _scale_value(val, min_val, max_val, chart_height)

    svg_parts = []
    svg_parts.append(f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">')
    svg_parts.append('<style>')
    svg_parts.append('.chart-title { font-size: 16px; font-weight: bold; fill: #333; font-family: Arial, sans-serif; }')
    svg_parts.append('.axis-label { font-size: 12px; fill: #666; font-family: Arial, sans-serif; }')
    svg_parts.append('.grid-line { stroke: #e0e0e0; stroke-width: 1; }')
    svg_parts.append('.axis-line { stroke: #999; stroke-width: 1; }')
    svg_parts.append('.legend-text { font-size: 11px; fill: #333; font-family: Arial, sans-serif; }')
    svg_parts.append('</style>')

    if title:
        svg_parts.append(f'<text x="{width/2}" y="25" text-anchor="middle" class="chart-title">{title}</text>')

    if highlight_zones:
        for zone in highlight_zones:
            x1 = x_pos(zone['start_idx'])
            x2 = x_pos(zone['end_idx'])
            color = zone.get('color', 'rgba(255,0,0,0.1)')
            svg_parts.append(f'<rect x="{x1}" y="{padding_top}" width="{x2 - x1}" height="{chart_height}" fill="{color}" />')

    y_ticks = 5
    for i in range(y_ticks + 1):
        y_val = min_val + (max_val - min_val) * i / y_ticks
        y = y_pos(y_val)
        svg_parts.append(f'<line x1="{padding_left}" y1="{y}" x2="{padding_left + chart_width}" y2="{y}" class="grid-line" />')
        svg_parts.append(f'<text x="{padding_left - 8}" y="{y + 4}" text-anchor="end" class="axis-label">{y_val:.1f}</text>')

    svg_parts.append(f'<line x1="{padding_left}" y1="{padding_top}" x2="{padding_left}" y2="{padding_top + chart_height}" class="axis-line" />')
    svg_parts.append(f'<line x1="{padding_left}" y1="{padding_top + chart_height}" x2="{padding_left + chart_width}" y2="{padding_top + chart_height}" class="axis-line" />')

    x_ticks = _generate_x_labels(x_labels)
    for idx, label in x_ticks:
        x = x_pos(idx)
        svg_parts.append(f'<text x="{x}" y="{padding_top + chart_height + 20}" text-anchor="middle" class="axis-label">{label}</text>')

    if y_label:
        svg_parts.append(f'<text x="15" y="{padding_top + chart_height / 2}" text-anchor="middle" class="axis-label" transform="rotate(-90, 15, {padding_top + chart_height / 2})">{y_label}</text>')

    if threshold is not None:
        y = y_pos(threshold)
        svg_parts.append(f'<line x1="{padding_left}" y1="{y}" x2="{padding_left + chart_width}" y2="{y}" stroke="{threshold_color}" stroke-width="1.5" stroke-dasharray="5,3" />')
        svg_parts.append(f'<text x="{padding_left + chart_width - 5}" y="{y - 5}" text-anchor="end" class="axis-label" fill="{threshold_color}">阈值 {threshold:.0f}</text>')

    colors = ['#2196F3', '#F44336', '#4CAF50', '#FF9800', '#9C27B0', '#00BCD4', '#FFEB3B', '#795548']

    for si, series in enumerate(series_list):
        color = series.get('color', colors[si % len(colors)])
        data = series['data']

        points = []
        for i, val in enumerate(data):
            x = x_pos(i)
            y = y_pos(val)
            points.append(f"{x},{y}")

        path_d = f"M {points[0]}"
        for p in points[1:]:
            path_d += f" L {p}"

        svg_parts.append(f'<path d="{path_d}" fill="none" stroke="{color}" stroke-width="2" />')

        if series.get('show_dots', True):
            for i, val in enumerate(data):
                x = x_pos(i)
                y = y_pos(val)
                svg_parts.append(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{color}" />')

    if show_legend and series_list:
        legend_y = padding_top + chart_height + 35
        legend_x = padding_left
        item_width = chart_width / len(series_list)
        for si, series in enumerate(series_list):
            color = series.get('color', colors[si % len(colors)])
            x = legend_x + si * item_width + item_width / 2
            name = series.get('name', f'Series {si + 1}')
            svg_parts.append(f'<line x1="{x - 15}" y1="{legend_y}" x2="{x + 15}" y2="{legend_y}" stroke="{color}" stroke-width="2" />')
            svg_parts.append(f'<circle cx="{x}" cy="{legend_y}" r="4" fill="{color}" />')
            svg_parts.append(f'<text x="{x}" y="{legend_y + 16}" text-anchor="middle" class="legend-text">{name}</text>')

    svg_parts.append('</svg>')
    return '\n'.join(svg_parts)


def temperature_chart(records: List[Any], red_kiln_temp: float = 380) -> str:
    x_labels = [r.time for r in records]

    kiln_head_data = [r.kiln_head_temp for r in records]
    kiln_tail_data = [r.kiln_tail_temp for r in records]
    t1_data = [r.shell_temps[0] for r in records]
    t2_data = [r.shell_temps[1] for r in records]
    t3_data = [r.shell_temps[2] for r in records]
    t4_data = [r.shell_temps[3] for r in records]
    t5_data = [r.shell_temps[4] for r in records]
    t6_data = [r.shell_temps[5] for r in records]

    highlight_zones = []
    in_red_zone = False
    start_idx = 0
    for i, r in enumerate(records):
        max_temp = max(r.shell_temps)
        if max_temp >= red_kiln_temp and not in_red_zone:
            in_red_zone = True
            start_idx = i
        elif max_temp < red_kiln_temp and in_red_zone:
            in_red_zone = False
            highlight_zones.append({
                'start_idx': max(0, start_idx - 1),
                'end_idx': min(len(records) - 1, i),
                'color': 'rgba(255,0,0,0.15)',
            })

    if in_red_zone:
        highlight_zones.append({
            'start_idx': max(0, start_idx - 1),
            'end_idx': len(records) - 1,
            'color': 'rgba(255,0,0,0.15)',
        })

    series_list = [
        {'name': '窑头温度', 'data': kiln_head_data, 'color': '#F44336'},
        {'name': '窑尾温度', 'data': kiln_tail_data, 'color': '#FF9800'},
        {'name': 'T1', 'data': t1_data, 'color': '#4CAF50'},
        {'name': 'T2', 'data': t2_data, 'color': '#8BC34A'},
        {'name': 'T3', 'data': t3_data, 'color': '#CDDC39'},
        {'name': 'T4', 'data': t4_data, 'color': '#00BCD4'},
        {'name': 'T5', 'data': t5_data, 'color': '#2196F3'},
        {'name': 'T6', 'data': t6_data, 'color': '#9C27B0'},
    ]

    return line_chart(
        series_list=series_list,
        x_labels=x_labels,
        width=900,
        height=420,
        title='温度趋势图',
        y_label='温度 (℃)',
        show_legend=True,
        threshold=red_kiln_temp,
        threshold_color='#d32f2f',
        highlight_zones=highlight_zones,
    )


def energy_trend_chart(
    coal_trend: List[Dict[str, Any]],
    power_trend: List[Dict[str, Any]],
    today_coal: float,
    today_power: float,
    date_str: str,
) -> str:
    dates = [d['date'] for d in coal_trend] + [date_str[-4:]]
    coal_values = [d['value'] for d in coal_trend] + [today_coal]
    power_values = [d['value'] for d in power_trend] + [today_power]

    short_dates = [d[-4:] if len(d) == 8 else d for d in dates]

    coal_series = {'name': '吨煤耗(t/t)', 'data': coal_values, 'color': '#F44336'}
    power_series = {'name': '吨电耗(kWh/t)', 'data': power_values, 'color': '#2196F3'}

    return line_chart(
        series_list=[coal_series, power_series],
        x_labels=short_dates,
        width=750,
        height=320,
        title='近7天能耗趋势',
        y_label='数值',
        show_legend=True,
    )


def production_trend_chart(trend_data: List[Dict[str, Any]]) -> str:
    dates = [d['date'] for d in trend_data]
    values = [d['total_kiln_output'] for d in trend_data]
    short_dates = [d[-4:] if len(d) == 8 else d for d in dates]

    series = [{'name': '日产量(吨)', 'data': values, 'color': '#4CAF50'}]

    return line_chart(
        series_list=series,
        x_labels=short_dates,
        width=750,
        height=300,
        title='日产量趋势',
        y_label='产量 (吨)',
        show_legend=False,
    )


def coal_per_ton_trend_chart(trend_data: List[Dict[str, Any]], abnormal_days: List[str] = None) -> str:
    dates = [d['date'] for d in trend_data]
    values = [d['coal_per_ton'] for d in trend_data]
    short_dates = [d[-4:] if len(d) == 8 else d for d in dates]

    series = [{'name': '吨煤耗(t/t)', 'data': values, 'color': '#FF9800'}]

    svg = line_chart(
        series_list=series,
        x_labels=short_dates,
        width=750,
        height=300,
        title='吨煤耗趋势',
        y_label='吨煤耗 (t/t)',
        show_legend=False,
    )

    if abnormal_days:
        pass

    return svg


def operation_rate_trend_chart(trend_data: List[Dict[str, Any]]) -> str:
    dates = [d['date'] for d in trend_data]
    kiln_rates = [d['kiln_operation_rate'] for d in trend_data]
    mill_rates = [d['avg_mill_rate'] for d in trend_data]
    short_dates = [d[-4:] if len(d) == 8 else d for d in dates]

    series_list = [
        {'name': '窑运转率(%)', 'data': kiln_rates, 'color': '#9C27B0'},
        {'name': '磨机运转率(%)', 'data': mill_rates, 'color': '#00BCD4'},
    ]

    return line_chart(
        series_list=series_list,
        x_labels=short_dates,
        width=750,
        height=300,
        title='设备运转率趋势',
        y_label='运转率 (%)',
        show_legend=True,
    )


def progress_chart(
    cumulative: float,
    plan: float,
    width: int = 700,
    height: int = 80,
) -> str:
    bar_height = 30
    bar_width = width - 120
    progress = min(cumulative / plan, 1.0) if plan > 0 else 0
    fill_width = bar_width * progress

    svg_parts = []
    svg_parts.append(f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">')
    svg_parts.append('<style>')
    svg_parts.append('.progress-label { font-size: 13px; fill: #333; font-family: Arial, sans-serif; }')
    svg_parts.append('.progress-value { font-size: 13px; font-weight: bold; font-family: Arial, sans-serif; }')
    svg_parts.append('</style>')

    svg_parts.append(f'<text x="0" y="25" class="progress-label">月度进度</text>')

    svg_parts.append(f'<rect x="0" y="35" width="{bar_width}" height="{bar_height}" fill="#e0e0e0" rx="4" />')

    color = '#4CAF50' if progress >= 0.8 else '#FF9800' if progress >= 0.5 else '#F44336'
    svg_parts.append(f'<rect x="0" y="35" width="{fill_width}" height="{bar_height}" fill="{color}" rx="4" />')

    svg_parts.append(f'<text x="{bar_width + 10}" y="55" class="progress-value" fill="{color}">{progress*100:.1f}%</text>')

    svg_parts.append(f'<text x="0" y="75" class="progress-label">累计 {cumulative:.0f} / 计划 {plan:.0f} 吨</text>')

    svg_parts.append('</svg>')
    return '\n'.join(svg_parts)


def cumulative_progress_chart(
    trend_data: List[Dict[str, Any]],
    monthly_plan: float,
    cumulative_before: float,
    date_str: str,
) -> str:
    cumulative = cumulative_before
    cum_values = []
    dates = []

    for d in trend_data:
        cumulative += d['total_kiln_output']
        cum_values.append(cumulative)
        dates.append(d['date'][-4:] if len(d['date']) == 8 else d['date'])

    if not trend_data or trend_data[-1]['date'] != date_str:
        pass

    plan_values = [monthly_plan] * len(dates) if dates else [monthly_plan]

    series_list = [
        {'name': '累计产量(吨)', 'data': cum_values, 'color': '#4CAF50'},
        {'name': '月度计划(吨)', 'data': plan_values, 'color': '#F44336'},
    ]

    return line_chart(
        series_list=series_list,
        x_labels=dates,
        width=750,
        height=300,
        title='月度累计产量进度',
        y_label='产量 (吨)',
        show_legend=True,
    )
