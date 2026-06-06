import csv
from typing import List, Dict, Any, Tuple


def validate_csv(filepath: str) -> Dict[str, Any]:
    issues = []
    passed = True

    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    except Exception as e:
        return {
            'passed': False,
            'issues': [f'无法读取文件: {str(e)}'],
            'row_count': 0,
        }

    row_count = len(rows)
    if row_count != 24:
        passed = False
        issues.append(f'数据行数不正确：期望24行，实际{row_count}行')

    if row_count == 0:
        return {
            'passed': False,
            'issues': issues + ['文件为空'],
            'row_count': 0,
        }

    expected_columns = [
        '时间', '窑产量(吨/小时)', '熟料累计产量(吨)', '煤耗(吨/小时)', '电耗(kWh/小时)',
        '窑头温度(℃)', '窑尾温度(℃)',
        'T1(℃)', 'T2(℃)', 'T3(℃)', 'T4(℃)', 'T5(℃)', 'T6(℃)',
        '窑速(转/分)', '主电机电流(A)', '磨机运转率(%)', '水泥产量(吨/小时)',
        '排放烟气温度(℃)', 'NOx排放浓度(mg/m³)', '粉尘排放浓度(mg/m³)'
    ]

    actual_columns = list(rows[0].keys()) if rows else []
    missing_cols = [col for col in expected_columns if col not in actual_columns]
    if missing_cols:
        passed = False
        issues.append(f'缺少列: {", ".join(missing_cols)}')

    for i, row in enumerate(rows, start=1):
        for col in expected_columns:
            if col not in row or row[col] is None or row[col].strip() == '':
                passed = False
                issues.append(f'第{i}行 [{col}] 存在缺失值')
                continue

            if col == '时间':
                continue

            try:
                val = float(row[col])
            except ValueError:
                passed = False
                issues.append(f'第{i}行 [{col}] 数值格式错误: {row[col]}')
                continue

            if '温度' in col or 'T1' in col or 'T2' in col or 'T3' in col or 'T4' in col or 'T5' in col or 'T6' in col:
                if val < -50 or val > 1500:
                    passed = False
                    issues.append(f'第{i}行 [{col}] 温度超出合理范围(-50~1500℃): {val}')

            if '产量' in col or '煤耗' in col or '电耗' in col:
                if val < 0:
                    passed = False
                    issues.append(f'第{i}行 [{col}] 数值不能为负: {val}')

            if 'NOx' in col or '粉尘' in col:
                if val < 0:
                    passed = False
                    issues.append(f'第{i}行 [{col}] 排放浓度不能为负: {val}')

            if '运转率' in col:
                if val < 0 or val > 100:
                    passed = False
                    issues.append(f'第{i}行 [{col}] 运转率超出范围(0~100%): {val}')

    return {
        'passed': passed,
        'issues': issues,
        'row_count': row_count,
    }


def format_validate_report(result: Dict[str, Any], filepath: str) -> str:
    lines = []
    lines.append('=' * 60)
    lines.append('数据校验报告')
    lines.append('=' * 60)
    lines.append(f'文件路径: {filepath}')
    lines.append(f'数据行数: {result["row_count"]} 行')
    lines.append(f'校验结果: {"通过" if result["passed"] else "不通过"}')
    lines.append('-' * 60)

    if result['issues']:
        lines.append(f'发现 {len(result["issues"])} 个问题:')
        for i, issue in enumerate(result['issues'], 1):
            lines.append(f'  {i}. {issue}')
    else:
        lines.append('数据完整且合理，未发现问题。')

    lines.append('=' * 60)
    return '\n'.join(lines)
