import csv
import os
import random
from datetime import datetime, timedelta


def generate_day_data(date_str, has_red_kiln=False, has_nox_exceed=False):
    rows = []
    base_kiln_output = 125.0
    base_coal = 18.5
    base_power = 7800.0
    base_kiln_head_temp = 1280.0
    base_kiln_tail_temp = 920.0
    base_kiln_speed = 3.2
    base_current = 380.0
    base_mill_rate = 85.0
    base_cement = 110.0
    base_flue_temp = 145.0
    base_nox = 260.0
    base_dust = 18.0
    base_shell_temps = [280, 290, 300, 295, 285, 275]

    for hour in range(24):
        hour_factor = 1.0 + 0.03 * random.uniform(-1, 1)
        kiln_output = round(base_kiln_output * hour_factor, 2)

        if hour == 0:
            cum_output = kiln_output
        else:
            cum_output = round(rows[-1][2] + kiln_output, 2)

        coal = round(base_coal * hour_factor * random.uniform(0.95, 1.05), 2)
        power = round(base_power * hour_factor * random.uniform(0.95, 1.05), 1)
        kiln_head_temp = round(base_kiln_head_temp + random.uniform(-30, 30), 1)
        kiln_tail_temp = round(base_kiln_tail_temp + random.uniform(-25, 25), 1)

        shell_temps = []
        for i in range(6):
            t = base_shell_temps[i] + random.uniform(-15, 15)
            if has_red_kiln and 8 <= hour <= 14 and i == 2:
                t = 370 + (hour - 8) * 3 + random.uniform(-5, 5)
                if hour >= 11:
                    t = max(t, 385 + random.uniform(0, 10))
            shell_temps.append(round(t, 1))

        kiln_speed = round(base_kiln_speed + random.uniform(-0.2, 0.2), 2)
        current = round(base_current + random.uniform(-40, 40), 1)
        mill_rate = round(base_mill_rate + random.uniform(-10, 10), 1)
        if mill_rate > 100:
            mill_rate = 100.0
        if mill_rate < 50:
            mill_rate = 50.0

        cement = round(base_cement * hour_factor * random.uniform(0.9, 1.1), 2)
        flue_temp = round(base_flue_temp + random.uniform(-15, 15), 1)

        nox = round(base_nox + random.uniform(-40, 40), 1)
        if has_nox_exceed and 10 <= hour <= 13:
            nox = 350 + (hour - 10) * 20 + random.uniform(-10, 10)

        dust = round(base_dust + random.uniform(-5, 5), 1)
        if dust < 5:
            dust = 5.0

        row = [
            f"{hour:02d}:00",
            kiln_output,
            cum_output,
            coal,
            power,
            kiln_head_temp,
            kiln_tail_temp,
            shell_temps[0],
            shell_temps[1],
            shell_temps[2],
            shell_temps[3],
            shell_temps[4],
            shell_temps[5],
            kiln_speed,
            current,
            mill_rate,
            cement,
            flue_temp,
            nox,
            dust
        ]
        rows.append(row)

    return rows


def write_csv(filepath, rows):
    headers = [
        "时间", "窑产量(吨/小时)", "熟料累计产量(吨)", "煤耗(吨/小时)", "电耗(kWh/小时)",
        "窑头温度(℃)", "窑尾温度(℃)",
        "T1(℃)", "T2(℃)", "T3(℃)", "T4(℃)", "T5(℃)", "T6(℃)",
        "窑速(转/分)", "主电机电流(A)", "磨机运转率(%)", "水泥产量(吨/小时)",
        "排放烟气温度(℃)", "NOx排放浓度(mg/m³)", "粉尘排放浓度(mg/m³)"
    ]
    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"Generated: {filepath}")


def main():
    random.seed(42)
    data_dir = os.path.dirname(os.path.abspath(__file__))
    history_dir = os.path.join(data_dir, 'history')

    base_date = datetime(2024, 6, 13)
    days_config = [
        (0, False, False),
        (1, False, False),
        (2, True, True),
    ]

    for offset, has_red_kiln, has_nox_exceed in days_config:
        date = base_date + timedelta(days=offset)
        date_str = date.strftime('%Y%m%d')
        filename = f"{date_str}.csv"
        filepath = os.path.join(history_dir, filename)
        rows = generate_day_data(date_str, has_red_kiln, has_nox_exceed)
        write_csv(filepath, rows)

    latest_file = os.path.join(data_dir, 'today.csv')
    latest_rows = generate_day_data('20240615', True, True)
    write_csv(latest_file, latest_rows)

    print("Sample data generation complete.")


if __name__ == '__main__':
    main()
