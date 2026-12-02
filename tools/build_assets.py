# -*- coding: utf-8 -*-
"""生成 mock 截图（PNG）与 Word/PPTX 交付物。全部使用虚构数据。"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
SHOTS = DOCS / 'assets' / 'screenshots'

FONT_CANDIDATES = [
    'C:/Windows/Fonts/msyh.ttc',
    'C:/Windows/Fonts/msyhbd.ttc',
    'C:/Windows/Fonts/simhei.ttf',
    'C:/Windows/Fonts/simsun.ttc',
]

def load_font(size, bold=False):
    cands = FONT_CANDIDATES if not bold else ['C:/Windows/Fonts/msyhbd.ttc'] + FONT_CANDIDATES
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

W, H = 1000, 640
NAVY = (24, 45, 84)
ACCENT = (0, 122, 204)
LIGHT = (244, 247, 251)
GREY = (90, 98, 110)
GREEN = (22, 130, 93)

def wrap_cn(text, font, max_w, draw):
    lines = []
    cur = ''
    for ch in text:
        t = cur + ch
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines

def draw_screen(filename, func_name, screen_title, rows, badge):
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)
    f_title = load_font(26, True)
    f_sub = load_font(16)
    f_nav = load_font(18)
    f_label = load_font(17, True)
    f_val = load_font(17)
    f_foot = load_font(15, True)
    # top bar
    d.rectangle([0, 0, W, 64], fill=NAVY)
    d.text((22, 18), '会员空间平台 · 运营辅助工作台', font=f_title, fill='white')
    d.text((W - 210, 24), '示例科技有限公司', font=f_sub, fill=(200, 214, 235))
    # left nav
    d.rectangle([0, 64, 190, H], fill=LIGHT)
    navs = ['活动方案', '渠道文案', '会后总结', '复核队列']
    y = 96
    for i, n in enumerate(navs):
        active = (n == func_name)
        if active:
            d.rectangle([0, y - 8, 190, y + 30], fill=(214, 232, 250))
        d.text((26, y), n, font=f_nav, fill=(ACCENT if active else GREY))
        y += 52
    # content title
    d.text((214, 88), screen_title, font=f_title, fill=NAVY)
    d.line([214, 128, W - 24, 128], fill=(220, 226, 234), width=2)
    # rows
    cy = 148
    for label, value in rows:
        if cy > H - 96:
            break
        d.text((218, cy), label, font=f_label, fill=NAVY)
        vl = wrap_cn(value, f_val, W - 340, d)
        vy = cy
        for ln in vl:
            d.text((360, vy), ln, font=f_val, fill=(40, 46, 56))
            vy += 26
        cy = max(cy + 34, vy + 10)
    # footer badge
    d.rectangle([0, H - 46, W, H], fill=(232, 240, 236))
    d.text((22, H - 34), badge, font=f_foot, fill=GREEN)
    out = SHOTS / filename
    img.save(out)
    return out

SCREENS = [
    ('01_fangan_editor.png', '活动方案', '活动方案 · 生成与编辑', [
        ('活动主题', '2026 春季会员企业资源对接沙龙'),
        ('时间地点', '2026-03-20 14:00 / 示例科技园 A 座多功能厅'),
        ('目标人群', '会员企业负责人、市场与商务负责人（拟定 60 人）'),
        ('方案要点', '议程草案、嘉宾拟邀名单、物料清单、预算事项（仅列项，不计算金额）'),
        ('生成来源', '知识库模板 K-031 + 员工输入要点'),
    ], '复核状态：L1 员工确认 · 已进入复核队列，系统不直接对外发送'),

    ('02_fangan_review.png', '活动方案', '活动方案 · 提交复核', [
        ('复核级别', 'L1 员工确认（起草人自检后提交）'),
        ('校验结果', 'Schema 合格 · FACT 检查未见金额当作事实'),
        ('提示', 'AI 输出中的时间地点需人工核对，禁止未核实直接引用'),
        ('下一步', '主管在复核队列中查看并标记通过 / 退回'),
        ('对接点', 'S5-GW 复核队列（演示使用 mock 队列）'),
    ], '复核状态：L1 员工确认 · 审批人不得为起草人'),

    ('03_fangan_detail.png', '活动方案', '活动方案 · 详情与版本', [
        ('文档编号', 'PLAN-2026-0320-01（虚构）'),
        ('版本', 'v2 · 起草人：运营一组'),
        ('复核记录', 'L1 员工确认 通过；L2 主管审批 待处理'),
        ('禁止事项', '未经复核不得复制外发；闭门会不生成回顾稿'),
        ('导出', 'Markdown / Word 供内部评审'),
    ], '复核状态：L2 主管审批待处理 · 系统不直接对外发送'),

    ('04_wenan_generate.png', '渠道文案', '渠道文案 · 生成', [
        ('渠道', '公众号推文 / 社群通知 / 短信提纲'),
        ('主题', '会员企业春季资源对接沙龙报名'),
        ('字数', '公众号 480 字 · 社群 120 字（示例）'),
        ('合规提示', '不含真实联系方式；不得编造嘉宾与数据'),
        ('生成来源', '品牌口径库 + 活动方案 PLAN-2026-0320-01'),
    ], '复核状态：L1 员工确认 · 已进入复核队列，系统不直接对外发送'),

    ('05_wenan_variants.png', '渠道文案', '渠道文案 · 多版本对比', [
        ('版本 A', '偏正式：突出议程与嘉宾构成'),
        ('版本 B', '偏轻松：突出交流与资源对接'),
        ('差异标记', '高亮不同措辞，便于员工挑选'),
        ('禁忌检查', '未出现未经复核即外发提示 / 未出现真实个人信息'),
        ('选择', '员工勾选版本后进入复核队列'),
    ], '复核状态：L1 员工确认 · 审批人不得为起草人'),

    ('06_wenan_export.png', '渠道文案', '渠道文案 · 提交复核与导出', [
        ('复核级别', 'L1 员工确认'),
        ('校验结果', 'Schema 合格 · 无疑似注入'),
        ('导出', '复制到内部草稿箱（非直接外发）'),
        ('提示', '文案中的数字与金额不得当作事实使用'),
        ('对接点', 'S5-GW 复核队列（mock）'),
    ], '复核状态：L1 员工确认 · 系统不直接对外发送'),

    ('07_summary_input.png', '会后总结', '会后总结 · 会议纪要输入', [
        ('会议', '2026 春季资源对接沙龙（虚构）'),
        ('输入材料', '会议纪要要点、议程、签到统计（均为虚构）'),
        ('闭门环节', '已标记闭门会，按规则不生成回顾稿'),
        ('范围', '仅生成公开环节的会后总结'),
        ('生成来源', '纪要要点 + 模板 S-014'),
    ], '复核状态：L1 员工确认 · 闭门会不生成回顾稿'),

    ('08_summary_draft.png', '会后总结', '会后总结 · 生成草稿', [
        ('摘要', '本次沙龙围绕资源对接展开，参会企业就合作方向交流'),
        ('要点提炼', '3 条共识、2 项后续跟进（示例）'),
        ('数字处理', '签到人数等数字标注为待人工核实'),
        ('合规提示', 'AI 不计算金额；金额类结论需人工确认'),
        ('下一步', '员工确认后提交复核队列'),
    ], '复核状态：L1 员工确认 · AI 输出中的数字不能当作事实'),

    ('09_summary_publish.png', '会后总结', '会后总结 · 复核与归档', [
        ('复核级别', 'L2 主管审批（对外发布前）'),
        ('审批人', '主管（不得为起草人）'),
        ('归档', '通过后归档到知识库，供后续活动参考'),
        ('记录', '保留复核轨迹：起草 / 员工确认 / 主管审批'),
        ('对接点', 'S5-GW 复核队列（mock）'),
    ], '复核状态：L2 主管审批 · 系统不直接对外发送'),
]

def build_screenshots():
    SHOTS.mkdir(parents=True, exist_ok=True)
    made = []
    for fn, func, title, rows, badge in SCREENS:
        p = draw_screen(fn, func, title, rows, badge)
        made.append(p)
    return made

def main():
    made = build_screenshots()
    for p in made:
        print('screenshot', p.name, p.stat().st_size, 'bytes')
    import build_office
    build_office.build_all()
    print('DONE')

if __name__ == '__main__':
    main()
