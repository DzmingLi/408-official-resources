"""Extract classified content into a disposable source tree, without compiling PDFs."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy

MIN_YEAR = 2009
MAX_YEAR = 2026
# Classification rule: keep each question whole and assign it to the last
# actually examined topic in syllabus order, not to background/distractor terms.
PLAN_DIR = Path(__file__).resolve().parent.parent / '真题分类汇编'
PLANS = {}
PLANS.update(runpy.run_path(str(PLAN_DIR / 'graph-collection-plan.py'))['PLANS'])
CN = runpy.run_path(str(PLAN_DIR / 'cn-collection-plan.py'))
PLANS.update(CN['PLANS'])
EXCLUDED_NETWORK_QUESTIONS = CN['EXCLUDED_NETWORK_QUESTIONS']

PLANS.update(runpy.run_path(str(PLAN_DIR / 'os-collection-plan.py'))['PLANS'])
COA = runpy.run_path(str(PLAN_DIR / 'coa-collection-plan.py'))
PLANS.update(COA['PLANS'])
EXCLUDED_COA_QUESTIONS = COA['EXCLUDED_COA_QUESTIONS']
DS = runpy.run_path(str(PLAN_DIR / 'ds-collection-plan.py'))
PLANS.update(DS['PLANS'])


def select_plans(from_year=MIN_YEAR, through_year=MAX_YEAR):
    """Filter copies of the full classification without editing source files."""
    if not MIN_YEAR <= from_year <= through_year <= MAX_YEAR:
        raise ValueError(f'年份须满足 {MIN_YEAR} <= 起始年份 <= 截止年份 <= {MAX_YEAR}')
    selected = {}
    for title, plan in PLANS.items():
        sections = {leaf: [entry for entry in entries if from_year <= entry[0] <= through_year]
                    for leaf, entries in plan['sections'].items()}
        if any(sections.values()):
            selected[title] = dict(plan, sections=sections)
    return selected


def questions(source, expected=47, command='question'):
    """Read complete top-level #question bodies, respecting strings and raw code."""
    text = source.read_text()
    result = []
    for match in re.finditer(r'^#' + re.escape(command) + r'\[', text, re.MULTILINE):
        start = i = match.end()
        depth = 1
        while i < len(text):
            c = text[i]
            if c == '\\':
                i += 2
                continue
            if text.startswith('//', i):
                end = text.find('\n', i)
                i = len(text) if end < 0 else end + 1
                continue
            if c == '`':
                ticks = len(text[i:]) - len(text[i:].lstrip('`'))
                end = text.find('`' * ticks, i + ticks)
                if end < 0:
                    raise ValueError(f'{source}: unterminated raw block')
                i = end + ticks
                continue
            if c == '"':
                i += 1
                while i < len(text):
                    if text[i] == '\\':
                        i += 2
                    elif text[i] == '"':
                        i += 1
                        break
                    else:
                        i += 1
                continue
            if c == '[':
                depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0:
                    result.append(text[start:i])
                    break
            i += 1
        else:
            raise ValueError(f'{source}: unclosed question')
    if len(result) != expected:
        raise ValueError(f'{source}: expected {expected} questions, got {len(result)}')
    return result


def rebase_images(body, source, target):
    def replace(match):
        path = match.group(2)
        if path.startswith(('/', 'http:', 'https:')):
            raise ValueError(f'Unexpected image path: {path}')
        absolute = (source.parent / path).resolve()
        relative = os.path.relpath(absolute, target.parent)
        if path.endswith("/"):
            relative += "/"
        return match.group(1) + relative + '"'
    return re.sub(r'(\bimage\s*\(\s*")([^"\n]+)"', replace, body)


def render(root, title, plan, output_root=None):
    target = (output_root or root) / '真题分类汇编' / plan['directory'] / (title + '-题目.typ')
    template = os.path.relpath(root / 'template.typ', target.parent)
    lines = [
        '// 自动提取完整题干；分类由 scripts/extract-collections.py 人工维护。',
        f'#import "{template}": choices, subquestions, statements, inline-node',
        '#import "@preview/ezexam:0.3.1": question, answer-state',
        '#import "@preview/cetz:0.5.2" as cetz',
        '#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge',
        '#answer-state.update(false)',
        '#let emphasis = underline.with(stroke: (thickness: 0.07em, dash: (array: (0pt, 1em), phase: 0.5em), cap: "round"), offset: 0.16em)',
        f'= 真题分类汇编：{title.replace("／", "/")}',
        '',
    ]
    if plan['directory'].startswith('数据结构/'):
        lines += ['#let exam-diagram = diagram.with(node-stroke: 0.065em, node-fill: white, edge-stroke: 0.065em)', '']
    seen = set()
    for section, ids in plan['sections'].items():
        if not ids:
            continue
        if plan.get('section_headings', True):
            lines += [f'== {section}', '']
        for entry in ids:
            year, number = entry[:2]
            kind = entry[2] if len(entry) == 3 else 'paper'
            if kind != 'paper':
                raise ValueError(f'Invalid question kind: {kind}')
            if not 2009 <= year <= MAX_YEAR or (kind, year, number) in seen:
                raise ValueError(f'Invalid/duplicate classification: {year}-{number}')
            seen.add((kind, year, number))
            source = root / '历年真题+参考解答' / str(year) / f'{year}.typ'
            body = questions(source)[number - 1]
            label = f'{year} {number}'
            if year == 2014 and number == 43 and kind == 'paper':
                background = questions(source)[41].split('请回答下列问题。')[0]
                background = re.sub(r'^\s*（10分）', '', background)
                body = ('\n原卷第42题的共用背景（仅附题干与图表，不收录其小问）：\n\n'
                        + background + '\n' + body)
            if year == 2016 and kind == 'paper' and 34 <= number <= 41:
                # Reuse the shared drawing from question 33 in the source paper.
                shared_drawing = questions(source)[32].split('// 题33～41共用图结束', 1)[0]
                body = ('\n原卷题33～41共用下图，本题仍依据该图回答。\n'
                        + shared_drawing + '\n' + body)
            if plan['directory'].startswith('操作系统/') and kind == 'paper':
                shared = {(2014, 45): (44,), (2017, 45): (43, 44),
                          (2018, 45): (44,), (2019, 46): (45,)}
                if (year, number) in shared:
                    stems = questions(source)
                    backgrounds = []
                    for previous in shared[year, number]:
                        background = stems[previous - 1].split('#subquestions')[0]
                        background = re.sub(r'^\s*（\d+分）', '', background)
                        background = re.sub(r'(?:请回答|根据题44图回答)[^\n]*', '', background)
                        backgrounds.append(f'原卷第{previous}题共用背景（不含小问）：\n\n' + background)
                    body = '\n' + '\n\n'.join(backgrounds) + '\n\n' + body
            if plan['directory'].startswith('计算机组成原理/') and kind == 'paper':
                shared = {(2014, 45): 44, (2015, 44): 43, (2017, 44): 43,
                          (2023, 44): 43, (2024, 44): 43,
                          (2025, 44): 43, (2026, 44): 43}
                if ((year, number) in shared
                        and ('paper', year, shared[year, number]) not in seen):
                    previous = shared[year, number]
                    original = questions(source)[previous - 1]
                    background = original.split('#subquestions')[0]
                    # The 2015 datapath drawing is placed inside q43's second
                    # subquestion in the source. Include the drawing alone.
                    if (year, number) == (2015, 44):
                        drawing = original[original.index('#align(center, cetz.canvas'):]
                        background += drawing.split('\n+ 控制信号SRout')[0]
                    background = re.sub(r'^\s*（\d+分）', '', background)
                    background = re.sub(r'请回答下列问题[。．]?', '', background)
                    body = (f'\n原卷第{previous}题共用背景（不含小问）：\n\n'
                            + background + '\n\n' + body)
            body = rebase_images(body, source, target)
            if title == '网络层设备' and year == 2014 and number == 43:
                # The shared LSI table and topology fit with this question on
                # a fresh page; avoid the table reaching into the footer.
                lines += ['#pagebreak(weak: true)', '']
            if (kind == 'paper' and (
                    (title == '控制器的功能和工作原理' and (year, number) in ((2015, 44), (2022, 43)))
                    or (title == '虚拟存储器' and (year, number) == (2018, 44)))):
                # Keep a large figure's opening stem on the same page as the
                # figure, rather than leaving a lone introduction at the foot.
                lines += ['#pagebreak(weak: true)', '']
            if number <= 40 and plan['directory'].startswith(('操作系统/', '计算机组成原理/', '数据结构/')):
                lines += [f'#block(breakable: false)[#question(label: n => [{label}])[{body}]]', '']
            elif ((title == 'WWW' and year == 2014 and number == 40)
                    or (title == '网络层设备' and year == 2015 and number == 38)
                    or (title == '介质访问控制' and year == 2020 and number == 37)):
                # Keep these short MCQs' options with their stems and tables.
                lines += [f'#block(breakable: false)[#question(label: n => [{label}])[{body}]]', '']
            elif title == '图的基本概念' and year == 2021 and number == 41:
                # This complete short algorithm-design question fits on a page;
                # keep its last one-line requirement from forming a lone page.
                lines += [f'#block(breakable: false)[#question(label: n => [{label}])[{body}]]', '']
            else:
                lines += [f'#question(label: n => [{label}])[{body}]', '']
    return target, '\n'.join(lines).rstrip() + '\n', len(seen)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--catalog', action='store_true', help='Print the Nix target catalog as JSON')
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--output', type=Path, help='Write disposable Typst sources here')
    parser.add_argument('--collection', help='Stable lecture code, such as cn-01-01')
    parser.add_argument('--answers', action='store_true')
    parser.add_argument('--from-year', type=int, default=MIN_YEAR)
    parser.add_argument('--through-year', type=int, default=MAX_YEAR)
    args = parser.parse_args()
    root = args.root.resolve()
    catalog_module = runpy.run_path(str(Path(__file__).with_name('collection-catalog.py')))
    catalog = catalog_module['collection_catalog'](root, PLANS)
    serialized = json.dumps(catalog, ensure_ascii=False, indent=2) + '\n'
    if args.catalog:
        print(serialized, end='')
        return
    if args.check or args.output:
        target = root / '真题分类汇编/collections.json'
        if target.read_text() != serialized:
            raise SystemExit('分类目录需要更新：python3 scripts/extract-collections.py --catalog > 真题分类汇编/collections.json')
    if args.check:
        print('Collection target catalog matches the classification.')
        return
    rows = [row for group in catalog for row in group['rows'] if row['code'] == args.collection]
    if len(rows) != 1:
        parser.error('--collection must identify one lecture code from collections.json')
    try:
        selected = select_plans(args.from_year, args.through_year)
    except ValueError as error:
        parser.error(str(error))
    row = rows[0]
    title = row['title']
    plan = selected.get(title)
    if plan is None:
        parser.error('No questions match this lecture and year range')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if args.answers:
        module = runpy.run_path(str(Path(__file__).with_name('extract-collection-answers.py')))
        contents = module['outputs'](root, {title: plan}, output_root=output)
    else:
        target, text, _ = render(root, title, plan, output_root=output)
        contents = ((target, text),)
    for target, text in contents:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    template = os.path.relpath(root / '真题分类汇编/template.typ', output)
    suffix = 'answers' if args.answers else '题目'
    lines = [f'#import "{template}": collection',
             f'#show: collection.with(title: "{row["subject"]}真题分类汇编", subject: "{row["heading"]}", solutions: {str(args.answers).lower()})',
             f'#include "真题分类汇编/{plan["directory"]}/{title}-{suffix}.typ"']
    (output / 'entry.typ').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
