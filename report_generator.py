from typing import List, Dict, Any
from data_loader import DataRecord
import svg_chart


def _css_styles() -> str:
    return """
    <style>
        body {
            font-family: "Microsoft YaHei", "SimHei", Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
            color: #333;
        }
        h1 {
            color: #1976D2;
            text-align: center;
            border-bottom: 3px solid #1976D2;
            padding-bottom: 10px;
        }
        h2 {
            color: #333;
            border-left: 4px solid #1976D2;
            padding-left: 10px;
            margin-top: 30px;
            background: #e3f2fd;
            padding: 8px 12px;
            border-radius: 4px;
        }
        h3 {
            color: #555;
            margin-top: 20px;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 10px 0;
            background: white;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        th, td {
            border: 1px solid #ddd;
            padding: 10px 12px;
            text-align: center;
        }
        th {
            background-color: #1976D2;
            color: white;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        tr:hover {
            background-color: #f0f4ff;
        }
        .best {
            background-color: #4CAF50 !important;
            color: white !important;
            font-weight: bold;
        }
        .best td {
            color: white !important;
            font-weight: bold;
        }
        .worst {
            background-color: #FFCDD2 !important;
            color: #c62828 !important;
        }
        .worst td {
            color: #c62828 !important;
        }
        .warning-text {
            color: #F44336;
            font-weight: bold;
        }
        .success-text {
            color: #4CAF50;
            font-weight: bold;
        }
        .info-box {
            background: #e3f2fd;
            border: 1px solid #90caf9;
            padding: 15px;
            border-radius: 6px;
            margin: 10px 0;
        }
        .warning-box {
            background: #ffebee;
            border: 1px solid #ef9a9a;
            padding: 15px;
            border-radius: 6px;
            margin: 10px 0;
        }
        .success-box {
            background: #e8f5e9;
            border: 1px solid #a5d6a7;
            padding: 15px;
            border-radius: 6px;
            margin: 10px 0;
        }
        .chart-container {
            text-align: center;
            margin: 15px 0;
            background: white;
            padding: 15px;
            border-radius: 6px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .section {
            background: white;
            padding: 15px 20px;
            border-radius: 8px;
            margin: 15px 0;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .event-red {
            background-color: #ffebee;
        }
        .event-orange {
            background-color: #fff3e0;
        }
        .event-yellow {
            background-color: #fffde7;
        }
        .suggestion-item {
            padding: 10px;
            margin: 8px 0;
            border-left: 4px solid #FF9800;
            background: #fff8e1;
            border-radius: 4px;
        }
        .date-info {
            text-align: center;
            color: #666;
            font-size: 16px;
            margin-bottom: 20px;
        }
        .metric-card {
            display: inline-block;
            width: 30%;
            margin: 1%;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        }
        .metric-card .value {
            font-size: 28px;
            font-weight: bold;
        }
        .metric-card .label {
            font-size: 14px;
            opacity: 0.9;
            margin-top: 5px;
        }
    </style>
    """


def generate_daily_report(
    records: List[DataRecord],
    config: Dict[str, Any],
    overview: Dict[str, Any],
    shift_data: Dict[str, Any],
    progress_data: Dict[str, Any],
    equipment_data: Dict[str, Any],
    condition_data: Dict[str, Any],
    energy_data: Dict[str, Any],
    emission_data: Dict[str, Any],
    suggestions: List[Dict[str, str]],
    output_path: str,
) -> None:
    date_str = config['date']
    red_kiln_temp = config['thresholds']['red_kiln_temp']

    html_parts = []
    html_parts.append('<!DOCTYPE html>')
    html_parts.append('<html lang="zh-CN">')
    html_parts.append('<head>')
    html_parts.append('<meta charset="UTF-8">')
    html_parts.append(f'<title>水泥厂生产日报 - {date_str}</title>')
    html_parts.append(_css_styles())
    html_parts.append('</head>')
    html_parts.append('<body>')

    html_parts.append(f'<h1>🏭 水泥厂生产日报</h1>')
    html_parts.append(f'<div class="date-info">报告日期：{date_str}</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>📊 生产总况</h2>')
    html_parts.append(_render_overview_table(overview))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>🕐 班次明细</h2>')
    html_parts.append(_render_shift_table(shift_data))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>📈 产量完成情况</h2>')
    html_parts.append(_render_progress_section(progress_data))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>⚙️ 设备运行分析</h2>')
    html_parts.append(_render_equipment_section(equipment_data))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>🔥 工况判定</h2>')
    html_parts.append(_render_condition_section(condition_data))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>⚡ 能耗对标分析</h2>')
    html_parts.append(_render_energy_section(energy_data))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>🌿 环保排放监控</h2>')
    html_parts.append(_render_emission_section(emission_data))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>🌡️ 温度趋势图</h2>')
    html_parts.append('<div class="chart-container">')
    html_parts.append(svg_chart.temperature_chart(records, red_kiln_temp))
    html_parts.append('</div>')
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>⚠️ 异常汇总与建议</h2>')
    html_parts.append(_render_suggestions(suggestions))
    html_parts.append('</div>')

    html_parts.append('</body>')
    html_parts.append('</html>')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(html_parts))


def _render_overview_table(overview: Dict[str, Any]) -> str:
    rows = [
        ('当日熟料产量', f"{overview['total_kiln_output']:.2f} 吨"),
        ('当日水泥产量', f"{overview['total_cement_output']:.2f} 吨"),
        ('当日煤耗总量', f"{overview['total_coal']:.2f} 吨"),
        ('当日电耗总量', f"{overview['total_power']:.1f} kWh"),
        ('吨熟料标煤耗', f"{overview['coal_per_ton']:.4f} t/t"),
        ('吨熟料电耗', f"{overview['power_per_ton']:.2f} kWh/t"),
    ]

    html = '<table>'
    html += '<tr><th>指标</th><th>数值</th></tr>'
    for name, value in rows:
        html += f'<tr><td>{name}</td><td>{value}</td></tr>'
    html += '</table>'
    return html


def _render_shift_table(shift_data: Dict[str, Any]) -> str:
    shifts = shift_data['shifts']
    best_shift = shift_data['best_shift']
    worst_shift = shift_data['worst_shift']

    html = '<table>'
    html += '<tr><th>班次</th><th>熟料产量(吨)</th><th>煤耗总量(吨)</th><th>电耗总量(kWh)</th><th>吨煤耗(t/t)</th><th>吨电耗(kWh/t)</th><th>评价</th></tr>'

    for shift_name, data in shifts.items():
        row_class = ''
        label = ''
        if shift_name == best_shift:
            row_class = ' class="best"'
            label = '效率最高'
        elif shift_name == worst_shift:
            row_class = ' class="worst"'
            label = '效率最低'

        html += f'<tr{row_class}>'
        html += f'<td>{shift_name}</td>'
        html += f'<td>{data["total_output"]:.2f}</td>'
        html += f'<td>{data["total_coal"]:.2f}</td>'
        html += f'<td>{data["total_power"]:.1f}</td>'
        html += f'<td>{data["coal_per_ton"]:.4f}</td>'
        html += f'<td>{data["power_per_ton"]:.2f}</td>'
        html += f'<td>{label}</td>'
        html += '</tr>'

    html += '</table>'
    return html


def _render_progress_section(progress: Dict[str, Any]) -> str:
    html = ''
    html += f'<div class="info-box">'
    html += f'<div style="font-size: 16px; margin-bottom: 10px;">'
    html += f'月累计产量：<b>{progress["cumulative_total"]:.2f}</b> 吨 / 计划 <b>{progress["monthly_plan"]:.0f}</b> 吨'
    html += f'</div>'
    html += svg_chart.progress_chart(progress['cumulative_total'], progress['monthly_plan'])
    html += '</div>'

    html += '<h3>月底产量预测</h3>'
    html += '<table>'
    html += '<tr><th>预测项目</th><th>数值</th></tr>'
    html += f'<tr><td>本月剩余天数</td><td>{progress["remaining_days"]} 天</td></tr>'
    html += f'<tr><td>近7天日均产量</td><td>{progress["recent_avg"]:.2f} 吨</td></tr>'
    html += f'<tr><td>月底预计产量</td><td>{progress["predicted_end"]:.2f} 吨</td></tr>'

    if progress['will_complete']:
        gap_text = f'<span class="success-text">超额 {progress["gap"]:.2f} 吨</span>'
    else:
        gap_text = f'<span class="warning-text">缺口 {abs(progress["gap"]):.2f} 吨</span>'

    html += f'<tr><td>与计划差距</td><td>{gap_text}</td></tr>'
    html += '</table>'

    if not progress['will_complete']:
        html += '<div class="warning-box">'
        html += '<b>⚠️ 预警：</b>按当前日均产量预测，月底将无法完成月度计划目标，建议采取增产措施。'
        html += '</div>'
    else:
        html += '<div class="success-box">'
        html += '<b>✅ 良好：</b>按当前进度预计可完成月度计划目标。'
        html += '</div>'

    return html


def _render_equipment_section(equipment: Dict[str, Any]) -> str:
    html = '<table>'
    html += '<tr><th>指标</th><th>数值</th><th>状态</th></tr>'

    html += f'<tr><td>窑运转率</td><td>{equipment["kiln_operation_rate"]:.1f}%</td><td>{"正常" if equipment["kiln_operation_rate"] >= 90 else "偏低"}</td></tr>'
    html += f'<tr><td>磨机平均运转率</td><td>{equipment["avg_mill_rate"]:.1f}%</td><td>-</td></tr>'
    html += f'<tr><td>平均窑速</td><td>{equipment["avg_kiln_speed"]:.2f} 转/分</td><td>-</td></tr>'

    speed_status = '<span class="warning-text">波动较大</span>' if equipment['kiln_speed_unstable'] else '正常'
    html += f'<tr><td>窑速标准差</td><td>{equipment["kiln_speed_std"]:.4f}</td><td>{speed_status}</td></tr>'

    current_status = '<span class="warning-text">波动较大</span>' if equipment['current_unstable'] else '正常'
    html += f'<tr><td>主电机电流标准差</td><td>{equipment["current_std"]:.2f} A</td><td>{current_status}</td></tr>'

    html += '</table>'

    if equipment['shutdown_periods']:
        html += '<h3>停机记录</h3>'
        html += '<table>'
        html += '<tr><th>开始时间</th><th>结束时间</th><th>持续时长(小时)</th></tr>'
        for period in equipment['shutdown_periods']:
            html += f'<tr><td>{period["start"]}</td><td>{period["end"]}</td><td>{period["duration"]}</td></tr>'
        html += f'<tr style="font-weight: bold;"><td colspan="2">合计停机</td><td>{equipment["total_shutdown_hours"]} 小时</td></tr>'
        html += '</table>'

    return html


def _render_condition_section(condition_data: Dict[str, Any]) -> str:
    events = condition_data['events']
    counts = condition_data['condition_counts']

    html = '<h3>工况统计</h3>'
    html += '<table>'
    html += '<tr><th>工况类型</th><th>时长(小时)</th><th>占比</th></tr>'

    total_hours = sum(counts.values()) if counts else 24
    for cond, hours in counts.items():
        pct = hours / total_hours * 100
        html += f'<tr><td>{cond}</td><td>{hours}</td><td>{pct:.1f}%</td></tr>'
    html += '</table>'

    if events:
        html += '<h3>工况事件记录</h3>'
        html += '<table>'
        html += '<tr><th>开始时间</th><th>结束时间</th><th>工况类型</th><th>持续时长</th><th>关联参数</th></tr>'

        for event in events:
            event_class = ''
            if event['type'] == '红窑报警':
                event_class = ' class="event-red"'
            elif event['type'] == '过烧':
                event_class = ' class="event-orange"'
            elif event['type'] == '欠烧':
                event_class = ' class="event-yellow"'
            elif event['type'] == '结圈预警':
                event_class = ' class="event-orange"'

            params_str = _format_event_params(event)

            html += f'<tr{event_class}>'
            html += f'<td>{event["start_time"]}</td>'
            html += f'<td>{event["end_time"]}</td>'
            html += f'<td>{event["type"]}</td>'
            html += f'<td>{event["duration"]} 小时</td>'
            html += f'<td style="text-align: left; font-size: 12px;">{params_str}</td>'
            html += '</tr>'

        html += '</table>'
    else:
        html += '<div class="success-box">✅ 当日窑况正常，无异常工况事件。</div>'

    return html


def _format_event_params(event: Dict[str, Any]) -> str:
    params = event['params']
    ptype = event['type']

    if ptype == '红窑报警':
        return f"最高筒体温度: {params['max_shell_temp']:.1f}℃"
    elif ptype == '过烧':
        return f"窑头温度: {params['kiln_head_temp']:.1f}℃, 窑速: {params['kiln_speed']:.2f}rpm"
    elif ptype == '欠烧':
        return f"窑尾温度: {params['kiln_tail_temp']:.1f}℃, 电流: {params['main_motor_current']:.1f}A"
    elif ptype == '结圈预警':
        return f"测温区: {params['zone']}, 最高温度: {params['max_temp']:.1f}℃"
    else:
        return ''


def _render_energy_section(energy_data: Dict[str, Any]) -> str:
    html = '<table>'
    html += '<tr><th>指标</th><th>今日值</th><th>标杆值</th><th>偏差</th></tr>'

    coal_color = 'warning-text' if energy_data['coal_deviation'] > 0 else 'success-text'
    power_color = 'warning-text' if energy_data['power_deviation'] > 0 else 'success-text'

    html += f'<tr><td>吨熟料煤耗</td><td>{energy_data["coal_per_ton"]:.4f} t/t</td><td>{energy_data["benchmark_coal"]:.4f} t/t</td>'
    html += f'<td><span class="{coal_color}">{energy_data["coal_deviation"]:+.1f}%</span></td></tr>'

    html += f'<tr><td>吨熟料电耗</td><td>{energy_data["power_per_ton"]:.2f} kWh/t</td><td>{energy_data["benchmark_power"]:.2f} kWh/t</td>'
    html += f'<td><span class="{power_color}">{energy_data["power_deviation"]:+.1f}%</span></td></tr>'

    html += '</table>'

    if energy_data['coal_trend'] and len(energy_data['coal_trend']) > 1:
        html += '<h3>近7天能耗趋势</h3>'
        html += '<div class="chart-container">'
        html += svg_chart.energy_trend_chart(
            energy_data['coal_trend'],
            energy_data['power_trend'],
            energy_data['coal_per_ton'],
            energy_data['power_per_ton'],
            '今日',
        )
        html += '</div>'

    return html


def _render_emission_section(emission_data: Dict[str, Any]) -> str:
    html = '<table>'
    html += '<tr><th>指标</th><th>日均浓度</th><th>限值</th><th>是否达标</th><th>超标次数</th></tr>'

    nox_ok = emission_data['avg_nox'] <= emission_data['nox_limit']
    dust_ok = emission_data['avg_dust'] <= emission_data['dust_limit']

    nox_status = '<span class="success-text">达标</span>' if nox_ok else '<span class="warning-text">超标</span>'
    dust_status = '<span class="success-text">达标</span>' if dust_ok else '<span class="warning-text">超标</span>'

    html += f'<tr><td>NOx排放浓度</td><td>{emission_data["avg_nox"]:.2f} mg/m³</td><td>{emission_data["nox_limit"]} mg/m³</td>'
    html += f'<td>{nox_status}</td><td>{len(emission_data["nox_exceed_events"])} 次</td></tr>'

    html += f'<tr><td>粉尘排放浓度</td><td>{emission_data["avg_dust"]:.2f} mg/m³</td><td>{emission_data["dust_limit"]} mg/m³</td>'
    html += f'<td>{dust_status}</td><td>{len(emission_data["dust_exceed_events"])} 次</td></tr>'

    html += '</table>'

    all_exceed = emission_data['nox_exceed_events'] + emission_data['dust_exceed_events']
    if all_exceed:
        html += '<h3>超标事件明细</h3>'
        html += '<table>'
        html += '<tr><th>时间</th><th>污染物</th><th>实际值</th><th>限值</th><th>超标倍数</th></tr>'

        for evt in emission_data['nox_exceed_events']:
            html += f'<tr class="event-red">'
            html += f'<td>{evt["time"]}</td>'
            html += f'<td>NOx</td>'
            html += f'<td>{evt["value"]:.2f} mg/m³</td>'
            html += f'<td>{evt["limit"]} mg/m³</td>'
            html += f'<td>{evt["exceed_ratio"]:.1f}%</td>'
            html += '</tr>'

        for evt in emission_data['dust_exceed_events']:
            html += f'<tr class="event-orange">'
            html += f'<td>{evt["time"]}</td>'
            html += f'<td>粉尘</td>'
            html += f'<td>{evt["value"]:.2f} mg/m³</td>'
            html += f'<td>{evt["limit"]} mg/m³</td>'
            html += f'<td>{evt["exceed_ratio"]:.1f}%</td>'
            html += '</tr>'

        html += '</table>'

    return html


def _render_suggestions(suggestions: List[Dict[str, str]]) -> str:
    if not suggestions:
        return '<div class="success-box">✅ 未发现明显异常，生产运行状况良好。</div>'

    html = ''
    for i, s in enumerate(suggestions, 1):
        html += '<div class="suggestion-item">'
        html += f'<b>{i}. [{s["category"]}] {s["issue"]}</b><br>'
        html += f'&nbsp;&nbsp;&nbsp;&nbsp;💡 建议：{s["suggestion"]}'
        html += '</div>'

    return html


def generate_compare_report(
    day1_data: Dict[str, Any],
    day2_data: Dict[str, Any],
    day1_label: str,
    day2_label: str,
    output_path: str,
) -> None:
    html_parts = []
    html_parts.append('<!DOCTYPE html>')
    html_parts.append('<html lang="zh-CN">')
    html_parts.append('<head>')
    html_parts.append('<meta charset="UTF-8">')
    html_parts.append(f'<title>生产数据对比报告 - {day1_label} vs {day2_label}</title>')
    html_parts.append(_css_styles())
    html_parts.append('</head>')
    html_parts.append('<body>')

    html_parts.append(f'<h1>📊 生产数据对比报告</h1>')
    html_parts.append(f'<div class="date-info">{day1_label} 与 {day2_label} 对比</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>📈 关键指标对比</h2>')
    html_parts.append(_render_compare_table(day1_data, day2_data, day1_label, day2_label))
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>🔥 工况事件对比</h2>')
    html_parts.append(_render_condition_compare(day1_data, day2_data, day1_label, day2_label))
    html_parts.append('</div>')

    html_parts.append('</body>')
    html_parts.append('</html>')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(html_parts))


def _render_compare_table(
    day1: Dict[str, Any],
    day2: Dict[str, Any],
    label1: str,
    label2: str,
) -> str:
    metrics = [
        ('熟料产量', 'total_kiln_output', '吨', False),
        ('水泥产量', 'total_cement_output', '吨', False),
        ('煤耗总量', 'total_coal', '吨', False),
        ('电耗总量', 'total_power', 'kWh', False),
        ('吨熟料煤耗', 'coal_per_ton', 't/t', True),
        ('吨熟料电耗', 'power_per_ton', 'kWh/t', True),
        ('窑运转率', 'kiln_operation_rate', '%', False),
        ('磨机平均运转率', 'avg_mill_rate', '%', False),
        ('日均NOx', 'avg_nox', 'mg/m³', True),
        ('日均粉尘', 'avg_dust', 'mg/m³', True),
    ]

    html = '<table>'
    html += '<tr><th>指标</th><th>单位</th>'
    html += f'<th>{label1}</th><th>{label2}</th><th>变化量</th><th>变化率</th><th>趋势</th>'
    html += '</tr>'

    for name, key, unit, lower_is_better in metrics:
        v1 = day1.get(key, 0)
        v2 = day2.get(key, 0)

        diff = v2 - v1
        pct = (diff / v1 * 100) if v1 != 0 else 0

        improved = (not lower_is_better and diff > 0) or (lower_is_better and diff < 0)
        worsened = (not lower_is_better and diff < 0) or (lower_is_better and diff > 0)

        if improved:
            color = 'success-text'
            arrow = '↓ 改善' if lower_is_better else '↑ 改善'
        elif worsened:
            color = 'warning-text'
            arrow = '↑ 恶化' if lower_is_better else '↓ 恶化'
        else:
            color = ''
            arrow = '— 持平'

        html += '<tr>'
        html += f'<td>{name}</td>'
        html += f'<td>{unit}</td>'
        html += f'<td>{v1:.2f}</td>'
        html += f'<td>{v2:.2f}</td>'
        html += f'<td><span class="{color}">{diff:+.2f}</span></td>'
        html += f'<td><span class="{color}">{pct:+.2f}%</span></td>'
        html += f'<td><span class="{color}">{arrow}</span></td>'
        html += '</tr>'

    html += '</table>'
    return html


def _render_condition_compare(
    day1: Dict[str, Any],
    day2: Dict[str, Any],
    label1: str,
    label2: str,
) -> str:
    cond1 = day1.get('condition_counts', {})
    cond2 = day2.get('condition_counts', {})

    all_types = set(list(cond1.keys()) + list(cond2.keys()))
    all_types.discard('正常')

    if not all_types:
        return '<div class="success-box">✅ 两天均无异常工况事件。</div>'

    html = '<table>'
    html += '<tr><th>工况类型</th><th>事件数量</th></tr>'

    for ctype in sorted(all_types):
        c1 = cond1.get(ctype, 0)
        c2 = cond2.get(ctype, 0)
        diff = c2 - c1

        if diff > 0:
            diff_str = f'<span class="warning-text">+{diff} ↑</span>'
        elif diff < 0:
            diff_str = f'<span class="success-text">{diff} ↓</span>'
        else:
            diff_str = '持平'

        html += '<tr>'
        html += f'<td>{ctype}</td>'
        html += f'<td>{label1}: {c1}次 | {label2}: {c2}次 | {diff_str}</td>'
        html += '</tr>'

    html += '</table>'
    return html


def generate_trend_report(
    trend_data: List[Dict[str, Any]],
    monthly_plan: float,
    cumulative_before: float,
    output_path: str,
    abnormal_days: List[str] = None,
) -> None:
    if abnormal_days is None:
        abnormal_days = []

    html_parts = []
    html_parts.append('<!DOCTYPE html>')
    html_parts.append('<html lang="zh-CN">')
    html_parts.append('<head>')
    html_parts.append('<meta charset="UTF-8">')
    html_parts.append('<title>生产趋势分析报告</title>')
    html_parts.append(_css_styles())
    html_parts.append('</head>')
    html_parts.append('<body>')

    html_parts.append(f'<h1>📈 生产趋势分析报告</h1>')
    if trend_data:
        html_parts.append(f'<div class="date-info">分析周期：{trend_data[0]["date"]} ~ {trend_data[-1]["date"]}（共{len(trend_data)}天）</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>🏭 日产量趋势</h2>')
    html_parts.append('<div class="chart-container">')
    html_parts.append(svg_chart.production_trend_chart(trend_data))
    html_parts.append('</div>')
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>⚡ 吨煤耗趋势</h2>')
    html_parts.append('<div class="chart-container">')
    html_parts.append(svg_chart.coal_per_ton_trend_chart(trend_data, abnormal_days))
    html_parts.append('</div>')
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>⚙️ 设备运转率趋势</h2>')
    html_parts.append('<div class="chart-container">')
    html_parts.append(svg_chart.operation_rate_trend_chart(trend_data))
    html_parts.append('</div>')
    html_parts.append('</div>')

    html_parts.append('<div class="section">')
    html_parts.append('<h2>📊 月度累计产量进度</h2>')
    html_parts.append('<div class="chart-container">')
    html_parts.append(svg_chart.cumulative_progress_chart(trend_data, monthly_plan, cumulative_before, ''))
    html_parts.append('</div>')
    html_parts.append('</div>')

    html_parts.append('</body>')
    html_parts.append('</html>')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(html_parts))
