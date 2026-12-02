# -*- coding: utf-8 -*-
"""反向对照：故意破坏素材，证明校验脚本会变红（而不是永远 PASS）。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_docs as cd

rv = cd.reverse_measure()
checks = [
    ('AC1', '删掉功能一 1 张截图 → 该功能截图数', 2, rv['shots_func1'],
     cd.constraint_ok([('AC1', '活动方案截图张数', '3', str(rv['shots_func1']), 'inline')]) != []),
    ('AC2', '删掉第 10 条 → 检查清单条数', 9, rv['checklist'],
     cd.constraint_ok([('AC2', '审批检查清单条数', '10', str(rv['checklist']), 'inline')]) != []),
    ('AC3', '删掉 4 页 → 课件页数', 14, rv['course'],
     cd.constraint_ok([('AC3', '课件页数', '15-20', str(rv['course']), 'inline')]) != []),
    ('AC4', '删掉 1 种报错 → 覆盖种类数', 4, rv['errors'], rv['errors'] == 4),
]

ok = True
for ac, desc, expected, got, flagged in checks:
    good = (got == expected and flagged)
    if not good:
        ok = False
    print('%s | %s | 期望污化值=%d 实测=%d | 校验判定=%s' % (
        ac, desc, expected, got, '不合格(红)' if flagged else '合格(绿, 不符预期)'))
print('REVERSE_CONTROL: ' + ('PASS (4/4 均按预期变红)' if ok else 'FAIL'))
sys.exit(0 if ok else 1)
