import argparse
import os
import sys

from data_loader import load_csv, load_config, load_history_data, compute_daily_summary
from analyzer import (
    analyze_overview,
    analyze_shifts,
    analyze_production_progress,
    analyze_equipment,
    analyze_energy_benchmark,
    analyze_emissions,
    generate_suggestions,
)
from condition_judge import analyze_conditions
from report_generator import generate_daily_report, generate_compare_report, generate_trend_report
from validator import validate_csv, format_validate_report


def cmd_generate(args):
    csv_path = args.csv
    config_path = args.config
    output_path = args.output

    if not os.path.exists(csv_path):
        print(f"错误：CSV文件不存在 - {csv_path}")
        sys.exit(1)

    if not os.path.exists(config_path):
        print(f"错误：配置文件不存在 - {config_path}")
        sys.exit(1)

    print(f"正在读取数据: {csv_path}")
    records = load_csv(csv_path)
    config = load_config(config_path)

    print(f"正在读取历史数据...")
    history_dir = config.get('history_dir', './data/history')
    if not os.path.isabs(history_dir):
        history_dir = os.path.join(os.path.dirname(config_path), history_dir)
    history_data = load_history_data(history_dir, config['date'], days=7)

    print("正在分析生产数据...")
    overview = analyze_overview(records)
    shift_data = analyze_shifts(records, config['shifts'])
    progress_data = analyze_progression_progress(
        overview['total_kiln_output'],
        config['monthly_plan'],
        config['cumulative_before_today'],
        history_data,
        config['date'],
    )
    equipment_data = analyze_equipment(
        records,
        config['thresholds'],
        config['standard_values'],
    )
    condition_data = analyze_conditions(
        records,
        config['thresholds'],
        config['standard_values'],
    )
    energy_data = analyze_energy_benchmark(
        overview['coal_per_ton'],
        overview['power_per_ton'],
        config['benchmarks'],
        history_data,
    )
    emission_data = analyze_emissions(records, config['thresholds'])
    suggestions = generate_suggestions(
        condition_data['events'],
        energy_data,
        emission_data,
        equipment_data,
    )

    print(f"正在生成报告: {output_path}")
    generate_daily_report(
        records,
        config,
        overview,
        shift_data,
        progress_data,
        equipment_data,
        condition_data,
        energy_data,
        emission_data,
        suggestions,
        output_path,
    )

    print(f"✅ 日报生成完成！已保存到: {output_path}")
    print(f"   共发现 {len(suggestions)} 条异常/建议")


def cmd_validate(args):
    csv_path = args.csv

    if not os.path.exists(csv_path):
        print(f"错误：CSV文件不存在 - {csv_path}")
        sys.exit(1)

    print(f"正在校验数据: {csv_path}")
    result = validate_csv(csv_path)
    print()
    print(format_validate_report(result, csv_path))

    if not result['passed']:
        sys.exit(1)


def cmd_compare(args):
    csv1 = args.csv1
    csv2 = args.csv2
    output_path = args.output

    if not os.path.exists(csv1):
        print(f"错误：CSV文件不存在 - {csv1}")
        sys.exit(1)
    if not os.path.exists(csv2):
        print(f"错误：CSV文件不存在 - {csv2}")
        sys.exit(1)

    print(f"正在读取第一天数据: {csv1}")
    records1 = load_csv(csv1)
    print(f"正在读取第二天数据: {csv2}")
    records2 = load_csv(csv2)

    day1_summary = compute_daily_summary(records1, os.path.basename(csv1).replace('.csv', ''))
    day2_summary = compute_daily_summary(records2, os.path.basename(csv2).replace('.csv', ''))

    from condition_judge import analyze_conditions as _analyze_cond
    config_dummy = {
        'thresholds': {
            'red_kiln_temp': 380,
            'shell_temp_warning': 320,
            'kiln_speed_std': 0.3,
            'current_std_ratio': 0.1,
        },
        'standard_values': {
            'kiln_speed': 3.2,
            'main_motor_current': 380,
        },
    }
    cond1 = _analyze_cond(records1, config_dummy['thresholds'], config_dummy['standard_values'])
    cond2 = _analyze_cond(records2, config_dummy['thresholds'], config_dummy['standard_values'])

    day1_summary['condition_counts'] = cond1['condition_counts']
    day2_summary['condition_counts'] = cond2['condition_counts']

    label1 = args.label1 if args.label1 else os.path.basename(csv1).replace('.csv', '')
    label2 = args.label2 if args.label2 else os.path.basename(csv2).replace('.csv', '')

    print(f"正在生成对比报告: {output_path}")
    generate_compare_report(day1_summary, day2_summary, label1, label2, output_path)

    print(f"✅ 对比报告生成完成！已保存到: {output_path}")


def cmd_trend(args):
    dir_path = args.dir
    output_path = args.output
    days = args.days

    if not os.path.isdir(dir_path):
        print(f"错误：目录不存在 - {dir_path}")
        sys.exit(1)

    print(f"正在读取历史数据目录: {dir_path}")

    import glob
    csv_files = sorted(glob.glob(os.path.join(dir_path, '*.csv')))
    if not csv_files:
        print("错误：目录中没有CSV文件")
        sys.exit(1)

    if days and days > 0:
        csv_files = csv_files[-days:]

    print(f"找到 {len(csv_files)} 个数据文件")

    trend_data = []
    for csv_file in csv_files:
        try:
            records = load_csv(csv_file)
            date_str = os.path.basename(csv_file).replace('.csv', '')
            summary = compute_daily_summary(records, date_str)
            trend_data.append(summary)
            print(f"  ✓ {date_str}")
        except Exception as e:
            print(f"  ✗ {os.path.basename(csv_file)}: {e}")

    monthly_plan = args.monthly_plan if args.monthly_plan else 18000
    cumulative_before = args.cumulative_before if args.cumulative_before else 0

    print(f"正在生成趋势分析报告: {output_path}")
    generate_trend_report(
        trend_data,
        monthly_plan,
        cumulative_before,
        output_path,
    )

    print(f"✅ 趋势分析报告生成完成！已保存到: {output_path}")


def analyze_progression_progress(*args, **kwargs):
    from analyzer import analyze_production_progress
    return analyze_production_progress(*args, **kwargs)


def main():
    parser = argparse.ArgumentParser(
        description='水泥厂生产日报生成工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest='command', help='子命令')

    gen_parser = subparsers.add_parser('generate', help='生成日报')
    gen_parser.add_argument('-c', '--csv', required=True, help='当日采集数据CSV文件路径')
    gen_parser.add_argument('-f', '--config', required=True, help='配置JSON文件路径')
    gen_parser.add_argument('-o', '--output', default='daily_report.html', help='输出HTML文件路径')

    val_parser = subparsers.add_parser('validate', help='校验CSV数据')
    val_parser.add_argument('-c', '--csv', required=True, help='待校验的CSV文件路径')

    cmp_parser = subparsers.add_parser('compare', help='对比两天数据')
    cmp_parser.add_argument('--csv1', required=True, help='第一天CSV文件')
    cmp_parser.add_argument('--csv2', required=True, help='第二天CSV文件')
    cmp_parser.add_argument('--label1', help='第一天标签')
    cmp_parser.add_argument('--label2', help='第二天标签')
    cmp_parser.add_argument('-o', '--output', default='compare_report.html', help='输出HTML文件路径')

    trend_parser = subparsers.add_parser('trend', help='生成趋势分析')
    trend_parser.add_argument('-d', '--dir', required=True, help='包含多天CSV的目录路径')
    trend_parser.add_argument('-n', '--days', type=int, default=0, help='使用最近N天数据')
    trend_parser.add_argument('-o', '--output', default='trend_report.html', help='输出HTML文件路径')
    trend_parser.add_argument('--monthly-plan', type=float, help='月度计划产量(吨)')
    trend_parser.add_argument('--cumulative-before', type=float, help='月初至首日之前累计产量(吨)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == 'generate':
        cmd_generate(args)
    elif args.command == 'validate':
        cmd_validate(args)
    elif args.command == 'compare':
        cmd_compare(args)
    elif args.command == 'trend':
        cmd_trend(args)


if __name__ == '__main__':
    main()
