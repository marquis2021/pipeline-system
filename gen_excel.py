"""生成企业流程域 Skill 规划 Excel"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()

# 样式
header_font = Font(name='微软雅黑', bold=True, size=12, color='FFFFFF')
header_fill = PatternFill(start_color='1D2129', end_color='1D2129', fill_type='solid')
sub_fill = PatternFill(start_color='E8F3FF', end_color='E8F3FF', fill_type='solid')
cell_font = Font(name='微软雅黑', size=10)
thin = Border(
    left=Side(style='thin', color='E5E6EB'),
    right=Side(style='thin', color='E5E6EB'),
    top=Side(style='thin', color='E5E6EB'),
    bottom=Side(style='thin', color='E5E6EB')
)
wrap = Alignment(wrap_text=True, vertical='top')

def style_header(ws, row, cols, widths):
    for c, (col, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row=row, column=c, value=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin
        cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.column_dimensions[get_column_letter(c)].width = w

def write_cell(ws, row, col, val, bold=False, color=None):
    cell = ws.cell(row=row, column=col, value=val)
    cell.font = Font(name='微软雅黑', bold=bold, size=10, color=color or '000000')
    cell.border = thin
    cell.alignment = wrap
    return cell

# ===== Sheet 1: 总览 =====
ws1 = wb.active
ws1.title = '流程域总览'
style_header(ws1, 1, ['缩写', '全称', '中文名', '适用场景', '阶段数', '典型岗位'], [14,28,24,45,10,30])

domains = [
    ['L2C', 'Lead to Cash', '从线索到回款', '销售全流程：获客→跟进→报价→签约→交付→回款', 6, '销售、销售主管、商务'],
    ['I2P', 'Idea to Publish', '从创意到发布', '内容生产全流程：选题→文案→脚本→剪辑→发布', 5, '文案、脚本、剪辑、发布'],
    ['L2D', 'Lead to Deal', '从线索到成交', '销售线索培育转化，强调成交环节', 4, '销售、电话销售'],
    ['H2R', 'Hire to Retire', '从入职到离职', 'HR全生命周期：招聘→入职→培训→考核→薪酬→离职', 6, 'HR、HRBP'],
    ['T2E', 'Ticket to Escalation', '从工单到升级', '客服工单处理：创建→处理→同步→升级→关闭', 5, '客服、技术支持'],
    ['P2P', 'Procure to Pay', '从采购到付款', '采购全流程：需求→寻源→合同→收货→对账→付款', 6, '采购、财务'],
    ['A2C', 'Acquire to Cultivate', '从获客到留存', '客户生命周期：获客→转化→履约→留存→裂变', 5, '市场、销售、客户成功'],
    ['O2F', 'Order to Fulfill', '从订单到履约', '订单→备货→物流→签收→售后', 5, '运营、仓储、物流'],
    ['M2M', 'Marketing to Measure', '从营销到度量', '营销活动：策划→执行→监测→优化→复盘', 5, '市场、运营'],
    ['I2R', 'Idea to Release', '从创意到上线', '产品研发：需求→设计→开发→测试→发布→迭代', 6, '产品、开发、测试'],
]

for i, d in enumerate(domains, 2):
    for j, v in enumerate(d, 1):
        c = write_cell(ws1, i, j, v, bold=(j==1), color='165DFF' if j==1 else None)

ws1.auto_filter.ref = f'A1:F{len(domains)+1}'

# ===== Sheet 2: L2C =====
ws2 = wb.create_sheet('L2C-销售全流程')
ws2.cell(row=1, column=1, value='L2C (Lead to Cash) 从线索到回款 — 企业销售全流程').font = Font(name='微软雅黑', bold=True, size=13)
ws2.merge_cells('A1:E1')
style_header(ws2, 2, ['阶段', '阶段名', '核心任务', 'WorkBot介入点', '输出物'], [8,16,45,45,22])

l2c = [
    ['1', '线索获取', '多渠道收集潜客信息（广告/转介绍/展会）', '自动抓取线索、去重、初筛分类', '线索清单'],
    ['2', '线索跟进', '联系客户、确认需求、判断意向', '自动触达、记录通话、意向标签', '意向分级表'],
    ['3', '方案报价', '出方案和报价', '自动生成报价方案', '报价单'],
    ['4', '签约', '谈判、签合同', '自动生成合同、审核条款', '已签合同'],
    ['5', '交付履约', '按合同交付', '跟踪交付进度、提醒里程碑', '交付确认'],
    ['6', '回款管理', '催款、收款', '自动催款、对账提醒', '回款记录'],
]
for i, row in enumerate(l2c, 3):
    for j, v in enumerate(row, 1):
        write_cell(ws2, i, j, v)

# ===== Sheet 3: I2P（你的场景） =====
ws3 = wb.create_sheet('I2P-内容生产(你的)')
ws3.cell(row=1, column=1, value='I2P (Idea to Publish) 从创意到发布 — 短视频内容生产').font = Font(name='微软雅黑', bold=True, size=13)
ws3.merge_cells('A1:E1')
style_header(ws3, 2, ['阶段', '阶段名', '核心任务', 'WorkBot介入点', '输出物'], [8,16,45,45,22])

i2p = [
    ['1', '选题策划', '定选题、搜集素材、定调性', 'AI分析热点、自动生成选题', '选题单'],
    ['2', '文案撰写', '写口播文案', 'AI生成初稿 → 人审改', '文案终稿'],
    ['3', '脚本分镜', '文案转拍摄脚本', 'AI自动转脚本 → 人审核', '拍摄脚本'],
    ['4', '拍摄剪辑', '拍摄、剪辑成片', '自动初剪、字幕、封面', '成片视频'],
    ['5', '发布推广', '多平台发布、监测数据', '自动同步多平台', '发布记录'],
]
for i, row in enumerate(i2p, 3):
    for j, v in enumerate(row, 1):
        write_cell(ws3, i, j, v)

# ===== Sheet 4: 其他流程 =====
ws4 = wb.create_sheet('其他流程域详解')
ws4.cell(row=1, column=1, value='其他流程域详细阶段拆解').font = Font(name='微软雅黑', bold=True, size=13)
ws4.merge_cells('A1:D1')
style_header(ws4, 2, ['流程域', '阶段名', '核心任务', 'WorkBot介入点'], [18,16,45,40])

others = [
    ['L2D-线索到成交', '线索获取', '多渠道收集潜客', '自动抓取+初筛'],
    ['', '线索培育', '持续触达、建立信任', '自动发培育内容+意向判断'],
    ['', '转化跟进', '一对一沟通、推动购买', '生成跟进话术+提醒'],
    ['', '成交', '促单、签约、收款', '自动合同+催款'],
    ['', '', '', ''],
    ['H2R-人力资源', '招聘', '发布职位、筛简历、面试', '自动筛选简历+邀约'],
    ['', '入职', '办理入职、开账号', '自动发送入职指南'],
    ['', '培训', '新人培训、技能提升', '知识库问答+培训提醒'],
    ['', '绩效考核', 'KPI设定、评估', '自动收集数据+生成报告'],
    ['', '薪酬福利', '算薪、发薪', '自动算薪+推送'],
    ['', '离职', '面谈、交接、注销', '自动发起离职流程'],
    ['', '', '', ''],
    ['T2E-客服工单', '工单创建', '接收反馈、创建工单', '自动分类+分配'],
    ['', '工单处理', '解决问题', '知识库推荐答案'],
    ['', '进展同步', '同步处理进度', '自动发送进度'],
    ['', '升级', '解决不了就升级', '判断条件+通知主管'],
    ['', '关闭回访', '满意度回访', '自动发回访问卷'],
    ['', '', '', ''],
    ['P2P-采购付款', '需求提出', '提交采购需求', '自动审批规则判断'],
    ['', '寻源比价', '找供应商、比价', '自动比价+推荐'],
    ['', '合同下单', '签合同', 'AI审核条款'],
    ['', '收货验收', '到货核对', '自动生成验收单'],
    ['', '对账付款', '核对发票、付款', '自动对账+提醒'],
    ['', '', '', ''],
    ['A2C-获客留存', '获客引流', '各渠道获取流量', '自动标记来源'],
    ['', '转化成交', '推动首次购买', '话术辅助+自动跟进'],
    ['', '服务履约', '交付产品/服务', '跟踪进度'],
    ['', '留存复购', '持续服务、引导复购', '关怀消息+复购提醒'],
    ['', '裂变推荐', '老带新', '自动发起推荐奖励'],
]

for i, row in enumerate(others, 3):
    for j, v in enumerate(row, 1):
        is_domain_header = (j == 1 and v and not row[1])
        write_cell(ws4, i, j, v, bold=is_domain_header,
                   color='165DFF' if is_domain_header else None)

# ===== Sheet 5: Skill模板 =====
ws5 = wb.create_sheet('Skill标准化模板')
ws5.cell(row=1, column=1, value='Skill 标准化模板').font = Font(name='微软雅黑', bold=True, size=13)
ws5.merge_cells('A1:C1')
style_header(ws5, 2, ['字段', '说明', '示例'], [22,40,40])

sk = [
    ['name', 'Skill名称（小写+短横线）', 'copywriting-helper'],
    ['display_name', '展示名称', '文案助手'],
    ['description', '一句话描述', 'AI辅助生成短视频口播文案'],
    ['version', '版本号', '1.0.0'],
    ['author', '作者', '马坤'],
    ['type', '类型（agent/tool/workflow）', 'agent'],
    ['tags', '标签（数组）', '文案, 短视频, 内容创作'],
    ['inputs', '输入参数', 'topic, style'],
    ['outputs', '输出说明', '文案内容'],
    ['dependencies', '依赖其他Skill', '无'],
    ['flow_domain', '所属流程域', 'I2P-内容生产'],
    ['trigger', '触发条件', '需要写文案时'],
    ['human_review', '是否需要人工审核', '是'],
]

for i, row in enumerate(sk, 3):
    for j, v in enumerate(row, 1):
        write_cell(ws5, i, j, v, bold=(j==1), color='165DFF' if j==1 else None)

# 模板示例
ws5.cell(row=18, column=1, value='skill.md 标准格式示例').font = Font(name='微软雅黑', bold=True, size=11)
ws5.merge_cells('A18:C18')
example = '''---
name: copywriting-helper
display_name: 文案助手
description: AI辅助生成短视频口播文案
version: 1.0.0
author: 马坤
type: agent
tags:
  - 文案
  - 短视频
  - 内容创作
inputs:
  - topic: 主题描述
  - style: 风格要求
outputs:
  - 文案内容
dependencies: []
flow_domain: I2P-内容生产
human_review: true
---

## 功能
根据主题生成短视频口播文案

## 接入方式
1. 输入主题和风格
2. AI生成初稿
3. 人工审核修改
4. 定稿传给下一环节（脚本）'''
cell = ws5.cell(row=19, column=1, value=example)
cell.font = Font(name='Consolas', size=9)
cell.alignment = wrap

# ===== Sheet 6: 你的产品体系 =====
ws6 = wb.create_sheet('你的产品体系')
ws6.cell(row=1, column=1, value='马坤 · 产品体系总览').font = Font(name='微软雅黑', bold=True, size=13)
ws6.merge_cells('A1:E1')
style_header(ws6, 2, ['产品线', '核心工具', '交付形态', '状态', '下一步'], [22,30,30,14,40])

prod = [
    ['1 企业智能体开发', '企微+WorkBot+Skills', '在企微里串Skills做自动化', '进行中', '整理Skills+确定串联场景'],
    ['2 RAG知识库', '我写代码/Dify/开源', '丢文档→AI问答', '待启动', '先跑通demo'],
    ['3 GitHub开源包装', '选中的开源项目', '包装成商用产品', '延后', '等前两条跑通再说'],
]
for i, row in enumerate(prod, 3):
    for j, v in enumerate(row, 1):
        write_cell(ws6, i, j, v, bold=(j==1), color='165DFF' if j==1 else None)

# 保存
import os
out_dir = r'C:\Users\marquismk\Desktop\2026年5月23日_Claude_Code未完成'
os.makedirs(out_dir, exist_ok=True)
filepath = os.path.join(out_dir, '企业流程域_Skill规划.xlsx')
wb.save(filepath)
print(f'OK: {filepath}')
