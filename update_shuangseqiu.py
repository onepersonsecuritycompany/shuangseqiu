#!/usr/bin/env python3
"""
双色球数据自动更新脚本
从 https://www.zhcw.com/kjxx/ssq/ 获取最新开奖数据
"""

import csv
import json
import os
import re
import sys
from datetime import datetime, timedelta
from urllib.request import urlopen, Request
from urllib.error import URLError
from html.parser import HTMLParser

# CSV 文件路径
CSV_FILE = "shuangseqiu_history_infomation.csv"

class SSQDataParser(HTMLParser):
    """解析双色球开奖数据"""
    
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_row = False
        self.in_cell = False
        self.current_cell = ""
        self.current_row = []
        self.rows = []
        self.cell_count = 0
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        if tag == 'table':
            if 'class' in attrs_dict and 'zstable2' in attrs_dict['class']:
                self.in_table = True
                
        elif self.in_table and tag == 'tr':
            self.in_row = True
            self.current_row = []
            self.cell_count = 0
            
        elif self.in_row and tag in ['td', 'th']:
            self.in_cell = True
            self.current_cell = ""
            
    def handle_endtag(self, tag):
        if self.in_cell and tag in ['td', 'th']:
            self.in_cell = False
            self.current_row.append(self.current_cell.strip())
            self.cell_count += 1
            
        elif self.in_row and tag == 'tr':
            self.in_row = False
            if len(self.current_row) >= 6 and self.current_row[0]:
                self.rows.append(self.current_row)
                
        elif self.in_table and tag == 'table':
            self.in_table = False
            
    def handle_data(self, data):
        if self.in_cell:
            self.current_cell += data


def fetch_latest_data():
    """从网站获取最新开奖数据"""
    url = "https://www.zhcw.com/kjxx/ssq/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        req = Request(url, headers=headers, timeout=30)
        with urlopen(req) as response:
            html = response.read().decode('utf-8')
            
        parser = SSQDataParser()
        parser.feed(html)
        return parser.rows
    except Exception as e:
        print(f"Error fetching data: {e}")
        return []


def parse_ball_numbers(row):
    """解析红球和蓝球号码"""
    result = {}
    
    for cell in row:
        match = re.search(r'20\d{5}', cell)
        if match:
            result['issue'] = match.group()
            break
    
    numbers = []
    for cell in row:
        nums = re.findall(r'\b(\d{1,2})\b', cell)
        numbers.extend([int(n) for n in nums if 1 <= int(n) <= 33])
    
    if len(numbers) >= 7:
        result['red_balls'] = sorted(numbers[:6])
        result['blue_ball'] = numbers[6]
    
    for cell in row:
        match = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', cell)
        if match:
            result['date'] = f"{match.group(1)}-{match.group(2).zfill(2)}-{match.group(3).zfill(2)}"
            break
    
    return result if 'issue' in result and 'red_balls' in result else None


def load_existing_data():
    if not os.path.exists(CSV_FILE):
        return []
    
    data = []
    with open(CSV_FILE, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    return data


def save_data(data):
    fieldnames = ['期号', '开奖日期', '红球1', '红球2', '红球3', '红球4', '红球5', '红球6', '蓝球']
    
    with open(CSV_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Saved {len(data)} records to {CSV_FILE}")


def is_draw_day():
    weekday = datetime.now().weekday()
    return weekday in [1, 3, 6]


def is_holiday():
    today = datetime.now()
    month, day = today.month, today.day
    
    if month == 1 and day >= 25:
        return True
    if month == 2 and day <= 15:
        return True
    if month == 10 and day >= 1 and day <= 7:
        return True
    
    return False


def main():
    print(f"[{datetime.now()}] Starting shuangseqiu data update...")
    
    if not is_draw_day():
        print("Today is not a draw day (Tue/Thu/Sun). Skipping.")
        return 0
    
    if is_holiday():
        print("Holiday period detected. Checking if data is available...")
    
    print("Fetching data from zhcw.com...")
    rows = fetch_latest_data()
    
    if not rows:
        print("No data fetched. May be holiday or website issue. Skipping update.")
        return 0
    
    new_records = []
    for row in rows[:5]:
        parsed = parse_ball_numbers(row)
        if parsed:
            record = {
                '期号': parsed.get('issue', ''),
                '开奖日期': parsed.get('date', ''),
                '红球1': parsed['red_balls'][0] if len(parsed.get('red_balls', [])) > 0 else '',
                '红球2': parsed['red_balls'][1] if len(parsed.get('red_balls', [])) > 1 else '',
                '红球3': parsed['red_balls'][2] if len(parsed.get('red_balls', [])) > 2 else '',
                '红球4': parsed['red_balls'][3] if len(parsed.get('red_balls', [])) > 3 else '',
                '红球5': parsed['red_balls'][4] if len(parsed.get('red_balls', [])) > 4 else '',
                '红球6': parsed['red_balls'][5] if len(parsed.get('red_balls', [])) > 5 else '',
                '蓝球': parsed.get('blue_ball', '')
            }
            new_records.append(record)
    
    if not new_records:
        print("No valid records parsed. Skipping update.")
        return 0
    
    existing_data = load_existing_data()
    existing_issues = {r.get('期号', '') for r in existing_data}
    
    added_count = 0
    for record in new_records:
        if record['期号'] and record['期号'] not in existing_issues:
            existing_data.append(record)
            existing_issues.add(record['期号'])
            added_count += 1
    
    if added_count == 0:
        print("No new records to add. Data is up to date.")
        return 0
    
    existing_data.sort(key=lambda x: x.get('期号', ''), reverse=True)
    save_data(existing_data)
    print(f"Added {added_count} new record(s).")
    
    return added_count


if __name__ == '__main__':
    sys.exit(main())
