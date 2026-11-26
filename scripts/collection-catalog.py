"""Collection target metadata in syllabus order."""
from pathlib import Path
import re
import unicodedata


COLLECTION_SUBJECTS = {'数据结构': 'ds', '计算机组成原理': 'coa', '操作系统': 'os', '计算机网络': 'cn'}


def collection_catalog(root, plans):
    """Describe the Nix targets and release names for each lecture."""
    rows = []
    for title, plan in plans.items():
        directory = Path(plan['directory'])
        subject, chapter = directory.parts[:2]
        years = sorted({entry[0] for entries in plan['sections'].values() for entry in entries})
        rows.append(dict(
            subject=subject, chapter=chapter, title=title,
            question=str(directory.parent / f'{title}-题目.pdf'),
            answer=str(directory.parent / f'{title}-answers.pdf'),
            members=[dict(title=title, directory=plan['directory'], years=years)],
        ))
    groups = []
    for subject, prefix in COLLECTION_SUBJECTS.items():
        normalize = lambda text: unicodedata.normalize('NFKC', text).replace(' ', '').replace('／', '/')
        syllabus = (root / '考试大纲' / (subject + '.org')).read_text()
        headings = [re.sub(r'^(?:[一二三四五六七八九十]+、|\([一二三四五六七八九十]+\))', '', normalize(line))
                    for line in re.findall(r'^\*+\s+(.+)', syllabus, re.MULTILINE)]

        def position(name):
            name = {'输入输出管理': '输入/输出(I/O)管理'}.get(name, name)
            name = normalize(name)
            return headings.index(name) if name in headings else len(headings)

        def order(row):
            title = row['title']
            topics = (title, *plans[title]['sections'])
            return position(row['chapter']), min(position(topic) for topic in topics)

        selected = sorted((r for r in rows if r['subject'] == subject), key=order)
        chapters = list(dict.fromkeys(row['chapter'] for row in selected))
        numbers = {}
        for row in selected:
            chapter = row['chapter']
            numbers[chapter] = numbers.get(chapter, 0) + 1
            code = f'{prefix}-{chapters.index(chapter) + 1:02d}-{numbers[chapter]:02d}'
            row['question_name'] = code + '-questions.pdf'
            row['answer_name'] = code + '-answers.pdf'
            row['code'] = code
            heading = row['title'].replace('／', '/')
            if subject == '计算机网络' and heading != '计算机网络概述':
                heading = row['chapter'] + ' · ' + ('设备' if heading == '数据链路层设备' else heading)
            elif subject == '数据结构' and row['chapter'] == '图':
                heading = '图 · ' + heading
            row['heading'] = heading
        groups.append(dict(subject=subject, prefix=prefix, tag='collection-' + subject,
                           title=subject + '真题分类汇编', rows=selected))
    return groups
