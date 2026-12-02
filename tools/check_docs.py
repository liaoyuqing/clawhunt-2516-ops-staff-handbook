# -*- coding: utf-8 -*-
"""统计并校验文档素材：功能数 / 截图数 / 清单条数 / 课件页数 / 题数 / 报错种类。
输出 docs/checks/check_docs.json 与 docs/checks/ac-states.log（固定 5 列）。
被 pytest 复用，可做反向对照。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
CHECKS = DOCS / 'checks'
SHOTS = DOCS / 'assets' / 'screenshots'

FUNCS = ['活动方案', '渠道文案', '会后总结']
ERRORS = ['配额用尽', '生成超时', 'Schema 不合格', 'FACT_MISMATCH', 'INJECTION_SUSPECTED']


def read(p):
    return Path(p).read_text(encoding='utf-8')


def split_function_sections(md):
    """按 '## 二/三/四、功能X：名称' 切出每个功能段落。"""
    parts = re.split(r'^##\s+[一二三四五六七八九十]+、功能[一二三]：', md, flags=re.M)
    return [p for p in parts[1:]] if len(parts) > 1 else []


def analyze_manual(md=None):
    md = md if md is not None else read(DOCS / '操作手册.md')
    sections = split_function_sections(md)
    feature_count = len(sections)
    shots_per_func = []
    for sec in sections:
        shots_per_func.append(len(re.findall(r'!\[[^\]]*\]\(assets/screenshots/[^)]+\)', sec)))
    # 报错表：定位 '常见报错' 之后的第一张表的数据行
    err_rows = []
    m = re.search(r'常见报错[^\n]*\n(.*)', md, flags=re.S)
    if m:
        tbl = m.group(1)
        for line in tbl.splitlines():
            s = line.strip()
            if s.startswith('|'):
                if re.match(r'^\|[\s\-:|]+\|?$', s):
                    continue
                cells = [c.strip() for c in s.strip('|').split('|')]
                if cells and cells[0] in ('报错', '序号'):
                    continue
                if cells:
                    err_rows.append(cells[0])
    found_errors = [e for e in ERRORS if e in err_rows]
    return {
        'feature_count': feature_count,
        'shots_per_func': shots_per_func,
        'total_shots': sum(shots_per_func),
        'error_rows': err_rows,
        'error_count': len(err_rows),
        'found_errors': found_errors,
    }


def analyze_checklist(md=None):
    md = md if md is not None else read(DOCS / '主管审批检查清单.md')
    rows = []
    for line in md.splitlines():
        s = line.strip()
        if not s.startswith('|'):
            continue
        if re.match(r'^\|[\s\-:|]+\|?$', s):
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if cells and cells[0] == '序号':
            continue
        if cells and re.match(r'^\d+$', cells[0]):
            rows.append(cells)
    checked = sum(1 for r in rows if len(r) >= 4 and ('☐' in r[-1] or '□' in r[-1]))
    return {'count': len(rows), 'checked_rows': checked, 'rows': rows}


def analyze_course(md=None):
    md = md if md is not None else read(DOCS / '培训课件.md')
    pages = re.findall(r'^##\s+第\s*(\d+)\s*页', md, flags=re.M)
    return {'pages': len(pages)}


def analyze_exam(md=None):
    md = md if md is not None else read(DOCS / '考核题与答案.md')
    qs = re.findall(r'^(\d+)\.\s', md, flags=re.M)
    answers = re.findall(r'答：', md)
    return {'questions': len(qs), 'answers': len(answers)}


def shot_bytes():
    out = []
    if SHOTS.exists():
        for p in sorted(SHOTS.glob('*.png')):
            out.append((p.name, p.stat().st_size))
    return out


def pptx_slide_count():
    from pptx import Presentation
    p = DOCS / '培训课件.pptx'
    if not p.exists():
        return -1
    return len(Presentation(str(p)).slides)


def docx_image_count(name):
    from docx import Document
    p = DOCS / name
    if not p.exists():
        return -1
    return len(Document(str(p)).inline_shapes)


def reverse_measure():
    """故意破坏素材，返回破坏后的实测值；用于证明校验会变红。"""
    md = read(DOCS / '主管审批检查清单.md')
    lines = [l for l in md.splitlines() if not l.strip().startswith('| 10 |')]
    ck = analyze_checklist('\n'.join(lines))

    man = read(DOCS / '操作手册.md')
    broken = man.replace('![图2-1 活动方案生成与编辑](assets/screenshots/01_fangan_editor.png)', '', 1)
    m1 = analyze_manual(broken)

    course = read(DOCS / '培训课件.md')
    for k in (18, 17, 16, 15):
        course = course.replace('## 第 %d 页' % k, '## 备用页 %d' % k)
    co = analyze_course(course)

    broken2 = man.replace('INJECTION_SUSPECTED', '未知异常')
    m2 = analyze_manual(broken2)
    return {
        'checklist': ck['count'],
        'shots_func1': m1['shots_per_func'][0],
        'course': co['pages'],
        'errors': len(m2['found_errors']),
    }


def build_states():
    man = analyze_manual()
    ck = analyze_checklist()
    co = analyze_course()
    ex = analyze_exam()
    sb = shot_bytes()
    pos = sum(1 for _, s in sb if s > 0)
    pages = co['pages']
    rows = []  # (ac, item, expected, measured, evidence)

    # AC1
    rows.append(('AC1', '手册覆盖功能数', '3', str(man['feature_count']), 'docs/操作手册.md'))
    names = ['活动方案', '渠道文案', '会后总结']
    for i, n in enumerate(man['shots_per_func']):
        ev = 'docs/assets/screenshots/' + ';'.join(
            f'{k+1:02d}' for k in [])
        rows.append(('AC1', f'{names[i]}截图张数', '3', str(n), 'docs/assets/screenshots/'))
    rows.append(('AC1', '截图文件总数', '9', str(man['total_shots']), 'docs/assets/screenshots/'))
    rows.append(('AC1', '截图字节数全部大于0', f'{len(sb)}/{len(sb)}', f'{pos}/{len(sb)}', 'docs/checks/screenshots-bytes.log'))

    rows.append(('AC1', 'Word手册内嵌截图数', '9', str(docx_image_count('操作手册.docx')), 'docs/操作手册.docx'))

    # AC2
    rows.append(('AC2', '审批检查清单条数', '10', str(ck['count']), 'docs/主管审批检查清单.md'))
    rows.append(('AC2', '每条含勾选框', '10', str(ck['checked_rows']), 'docs/主管审批检查清单.md'))

    # AC3
    page_ok = 15 <= pages <= 20
    rows.append(('AC3', '课件页数', f'{pages}(15-20内)' if page_ok else '15-20',
                 f'{pages}(15-20内)' if page_ok else f'{pages}', 'docs/培训课件.md'))
    rows.append(('AC3', 'PPTX实际页数', '18', str(pptx_slide_count()), 'docs/培训课件.pptx'))
    rows.append(('AC3', '考核题数', '10', str(ex['questions']), 'docs/考核题与答案.md'))
    rows.append(('AC3', '每题有答案', '10', str(ex['answers']), 'docs/考核题与答案.md'))

    # AC4
    rows.append(('AC4', '常见报错5种全部覆盖', '5/5', f"{len(man['found_errors'])}/5", 'docs/操作手册.md'))
    rows.append(('AC4', '常见报错表数据行数', '5', str(man['error_count']), 'docs/操作手册.md'))

    # 反向对照：故意破坏后必须落到预期的降级值
    rv = reverse_measure()
    rows.append(('AC1', '反向:删1张截图→功能一截图数', '2', str(rv['shots_func1']), 'docs/checks/reverse_control.log'))
    rows.append(('AC2', '反向:删第10条→清单条数', '9', str(rv['checklist']), 'docs/checks/reverse_control.log'))
    rows.append(('AC3', '反向:删4页→课件页数', '14', str(rv['course']), 'docs/checks/reverse_control.log'))
    rows.append(('AC4', '反向:删1种报错→覆盖数', '4/5', f"{rv['errors']}/5", 'docs/checks/reverse_control.log'))
    return rows, man, ck, co, ex, sb


def constraint_ok(rows):
    bad = []
    for ac, item, exp, mea, ev in rows:
        if ac == 'AC1' and item in ('活动方案截图张数', '渠道文案截图张数', '会后总结截图张数'):
            if int(mea) < 3:
                bad.append((ac, item, exp, mea))
        if ac == 'AC3' and item == '课件页数':
            if '15-20内' not in mea:
                bad.append((ac, item, exp, mea))
        if exp != mea:
            bad.append((ac, item, exp, mea))
    return bad


def main():
    CHECKS.mkdir(parents=True, exist_ok=True)
    rows, man, ck, co, ex, sb = build_states()
    # screenshots bytes log
    lines = ['screenshot|bytes']
    for name, sz in sb:
        lines.append(f'{name}|{sz}')
    (CHECKS / 'screenshots-bytes.log').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    # ac-states.log 固定 5 列
    out = ['AC编号|状态项|期望值|实测值|证据文件']
    for ac, item, exp, mea, ev in rows:
        out.append(f'{ac}|{item}|{exp}|{mea}|{ev}')
    (CHECKS / 'ac-states.log').write_text('\n'.join(out) + '\n', encoding='utf-8')
    # json
    data = {
        'manual': man,
        'checklist': {'count': ck['count'], 'checked_rows': ck['checked_rows']},
        'course': co,
        'exam': ex,
        'screenshots': sb,
    }
    (CHECKS / 'check_docs.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    for ac, item, exp, mea, ev in rows:
        print(f'{ac} {item}: expected={exp} measured={mea}')
    bad = constraint_ok(rows)
    if bad:
        print('RESULT: FAIL')
        for b in bad:
            print('  MISMATCH', b)
        return 1
    print('RESULT: PASS')
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())