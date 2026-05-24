#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime, date

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'roadmap_data.json')


def load_data():
    if not os.path.exists(DATA_FILE):
        return {'projects': []}
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def parse_date(date_str):
    return datetime.strptime(date_str, '%Y-%m-%d').date()


def format_date(d):
    return d.strftime('%Y-%m-%d')


def search_projects(data, keyword):
    matches = []
    for p in data['projects']:
        if keyword in p['name']:
            matches.append(p)
    return matches


def find_project(data, keyword):
    matches = search_projects(data, keyword)
    if not matches:
        print(f'未找到包含「{keyword}」的项目')
        sys.exit(1)
    if len(matches) == 1:
        return matches[0]
    print(f'找到多个包含「{keyword}」的项目，请选择：')
    for i, p in enumerate(matches, 1):
        print(f'  [{i}] {p["name"]}')
    while True:
        try:
            choice = int(input('请输入序号: '))
            if 1 <= choice <= len(matches):
                return matches[choice - 1]
            print('无效的序号，请重新输入')
        except ValueError:
            print('请输入有效的数字')


def cmd_add_project(args):
    data = load_data()
    for p in data['projects']:
        if p['name'] == args.name:
            print(f'项目「{args.name}」已存在')
            sys.exit(1)

    tech_stack = [t.strip() for t in args.tech_stack.split(',')] if args.tech_stack else []

    project = {
        'name': args.name,
        'tech_stack': tech_stack,
        'goal': args.goal,
        'start_date': args.start_date or format_date(date.today()),
        'expected_end_date': args.expected_end_date,
        'logs': []
    }

    data['projects'].append(project)
    save_data(data)
    print(f'项目「{args.name}」添加成功')
    print(f'  技术栈: {", ".join(tech_stack) if tech_stack else "未指定"}')
    print(f'  目标: {args.goal}')
    print(f'  开始日期: {project["start_date"]}')
    print(f'  预计完成: {args.expected_end_date}')


def cmd_add_log(args):
    data = load_data()
    project = find_project(data, args.project_name)

    log = {
        'date': args.date or format_date(date.today()),
        'hours': args.hours,
        'note': args.note
    }

    project['logs'].append(log)
    save_data(data)

    total_hours = sum(l['hours'] for l in project['logs'])
    print(f'日志已记录到「{project["name"]}」')
    print(f'  日期: {log["date"]}')
    print(f'  时长: {args.hours} 小时')
    print(f'  内容: {args.note}')
    print(f'  累计: {total_hours:.1f} 小时')


def cmd_status(args):
    data = load_data()
    today = date.today()
    active_projects = data['projects'][:]

    if not active_projects:
        print('没有进行中的项目')
        return

    print(f'=== 进行中的项目 ({len(active_projects)}) ===\n')

    for i, p in enumerate(active_projects, 1):
        total_hours = sum(l['hours'] for l in p['logs'])
        end_date = parse_date(p['expected_end_date'])
        start_date = parse_date(p['start_date'])
        days_left = (end_date - today).days
        days_passed = (today - start_date).days

        print(f'[{i}] {p["name"]}')
        print(f'    技术栈: {", ".join(p["tech_stack"]) if p["tech_stack"] else "未指定"}')
        print(f'    目标: {p["goal"]}')
        print(f'    时间范围: {p["start_date"]} ~ {p["expected_end_date"]}')
        print(f'    已进行: {days_passed} 天')
        if days_left < 0:
            print(f'    已超期 {abs(days_left)} 天')
        else:
            print(f'    还剩 {days_left} 天')
        print(f'    日志次数: {len(p["logs"])} 次')
        print(f'    总学习时长: {total_hours:.1f} 小时')
        if days_passed > 0:
            print(f'    日均学习: {total_hours / days_passed:.2f} 小时/天')
        print()


def cmd_list_projects(args):
    data = load_data()
    if not data['projects']:
        print('还没有项目，使用 add-project 添加第一个项目吧')
        return

    print(f'=== 所有项目 ({len(data["projects"])}) ===\n')
    for i, p in enumerate(data['projects'], 1):
        total_hours = sum(l['hours'] for l in p['logs'])
        end_date = parse_date(p['expected_end_date'])
        today = date.today()
        status = '进行中' if end_date >= today else '已结束'
        print(f'[{i}] {p["name"]} ({status})')
        print(f'    技术栈: {", ".join(p["tech_stack"]) if p["tech_stack"] else "未指定"}')
        print(f'    总时长: {total_hours:.1f} 小时')
        print(f'    预计完成: {p["expected_end_date"]}')
        print()


def cmd_show_project(args):
    data = load_data()
    project = find_project(data, args.name)

    total_hours = sum(l['hours'] for l in project['logs'])
    end_date = parse_date(project['expected_end_date'])
    start_date = parse_date(project['start_date'])
    today = date.today()
    days_left = (end_date - today).days
    days_passed = (today - start_date).days

    print(f'=== 项目详情: {project["name"]} ===\n')
    print(f'技术栈: {", ".join(project["tech_stack"]) if project["tech_stack"] else "未指定"}')
    print(f'目标: {project["goal"]}')
    print(f'开始日期: {project["start_date"]}')
    print(f'预计完成: {project["expected_end_date"]}')
    print(f'已进行: {days_passed} 天')
    if days_left < 0:
        print(f'已超期 {abs(days_left)} 天')
    else:
        print(f'还剩 {days_left} 天')
    print(f'总学习时长: {total_hours:.1f} 小时')
    print()

    if project['logs']:
        print(f'--- 学习日志 ({len(project["logs"])} 条) ---')
        sorted_logs = sorted(project['logs'], key=lambda x: x['date'], reverse=True)
        for log in sorted_logs:
            print(f'  {log["date"]} | {log["hours"]:>4.1f}h | {log["note"]}')
    else:
        print('还没有学习日志')


def main():
    parser = argparse.ArgumentParser(description='个人技术学习路线追踪工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    p_add = subparsers.add_parser('add-project', help='添加新项目')
    p_add.add_argument('name', help='项目名')
    p_add.add_argument('--tech-stack', help='技术栈，逗号分隔')
    p_add.add_argument('--goal', required=True, help='目标描述')
    p_add.add_argument('--start-date', help='开始日期 YYYY-MM-DD，默认今天')
    p_add.add_argument('--expected-end-date', required=True, help='预计完成日期 YYYY-MM-DD')

    p_log = subparsers.add_parser('add-log', help='记录学习日志')
    p_log.add_argument('project_name', help='项目名')
    p_log.add_argument('--hours', type=float, required=True, help='学习时长（小时）')
    p_log.add_argument('--note', required=True, help='今天学了什么')
    p_log.add_argument('--date', help='日期 YYYY-MM-DD，默认今天')

    subparsers.add_parser('status', help='显示进行中项目状态')

    subparsers.add_parser('list', help='列出所有项目')

    p_show = subparsers.add_parser('show', help='显示项目详情')
    p_show.add_argument('name', help='项目名')

    args = parser.parse_args()

    if args.command == 'add-project':
        cmd_add_project(args)
    elif args.command == 'add-log':
        cmd_add_log(args)
    elif args.command == 'status':
        cmd_status(args)
    elif args.command == 'list':
        cmd_list_projects(args)
    elif args.command == 'show':
        cmd_show_project(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
