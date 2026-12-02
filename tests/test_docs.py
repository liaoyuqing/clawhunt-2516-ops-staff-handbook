# -*- coding: utf-8 -*-
"""文档交付校验测试：正向断言 + 反向对照（故意少一/删一 → 校验应变红）。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

import check_docs as cd


def test_manual_three_features():
    m = cd.analyze_manual()
    assert m['feature_count'] == 3


def test_each_feature_three_screenshots():
    m = cd.analyze_manual()
    assert len(m['shots_per_func']) == 3
    for n in m['shots_per_func']:
        assert n >= 3
    assert m['total_shots'] == 9


def test_checklist_exactly_ten_and_checkable():
    ck = cd.analyze_checklist()
    assert ck['count'] == 10
    assert ck['checked_rows'] == 10


def test_course_pages_between_15_and_20():
    co = cd.analyze_course()
    assert 15 <= co['pages'] <= 20


def test_exam_ten_questions_with_answers():
    ex = cd.analyze_exam()
    assert ex['questions'] == 10
    assert ex['answers'] == 10


def test_five_error_types_covered():
    m = cd.analyze_manual()
    assert m['error_count'] == 5
    assert len(m['found_errors']) == 5


def test_screenshots_exist_nonempty():
    sb = cd.shot_bytes()
    assert len(sb) == 9
    for name, size in sb:
        assert size > 0, name


def test_office_files_exist():
    for name in ['操作手册.docx', '主管审批检查清单.docx', '培训课件.pptx', '考核题与答案.docx']:
        p = cd.DOCS / name
        assert p.exists() and p.stat().st_size > 0, name


def test_pptx_slide_count_18():
    from pptx import Presentation
    prs = Presentation(str(cd.DOCS / '培训课件.pptx'))
    assert len(prs.slides) == 18


def test_manual_docx_embeds_nine_images():
    from docx import Document
    doc = Document(str(cd.DOCS / '操作手册.docx'))
    assert len(doc.inline_shapes) == 9


# ---- 反向对照：故意破坏后校验必然变红 ----

def test_reverse_checklist_missing_one_fails():
    md = cd.read(cd.DOCS / '主管审批检查清单.md')
    lines = md.splitlines()
    removed = False
    out = []
    for line in lines:
        s = line.strip()
        if s.startswith('| 10 |') and not removed:
            removed = True
            continue
        out.append(line)
    broken = '\n'.join(out)
    assert removed is True
    ck = cd.analyze_checklist(broken)
    assert ck['count'] == 9
    # 断言校验逻辑会把 9 判为不合格
    rows = [('AC2', '审批检查清单条数', '10', str(ck['count']), 'inline')]
    assert cd.constraint_ok(rows) != []


def test_reverse_manual_missing_screenshot_fails():
    md = cd.read(cd.DOCS / '操作手册.md')
    # 删除功能一的第一张截图引用
    broken = md.replace('![图2-1 活动方案生成与编辑](assets/screenshots/01_fangan_editor.png)', '', 1)
    m = cd.analyze_manual(broken)
    assert m['shots_per_func'][0] < 3


def test_reverse_course_out_of_range_fails():
    md = cd.read(cd.DOCS / '培训课件.md')
    # 去掉最后 3 页 → 15 页仍合规；再删 1 页 → 14 不合规
    for k in (18, 17, 16, 15):
        md = md.replace('## 第 %d 页' % k, '## 备用页 %d' % k)
    co = cd.analyze_course(md)
    assert co['pages'] == 14
    rows = [('AC3', '课件页数', '15-20', '%d' % co['pages'], 'inline')]
    assert cd.constraint_ok(rows) != []