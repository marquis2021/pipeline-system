"""生成7大流程域 - 文件夹结构 + Excel"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import os

BASE = r'C:\Users\marquismk\Desktop\任务2：skills的串联'
os.makedirs(BASE, exist_ok=True)

# 样式
hfont = Font(name='微软雅黑', bold=True, size=11, color='FFFFFF')
hfill = PatternFill(start_color='1D2129', end_color='1D2129', fill_type='solid')
cfont = Font(name='微软雅黑', size=10)
thin = Border(left=Side(style='thin',color='00CCCCCC'),right=Side(style='thin',color='00CCCCCC'),top=Side(style='thin',color='00CCCCCC'),bottom=Side(style='thin',color='00CCCCCC'))
wrap = Alignment(wrap_text=True, vertical='top')

def style_header(ws, row, headers, widths):
    for c, (h, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row=row, column=c, value=h)
        cell.font = hfont; cell.fill = hfill; cell.border = thin
        cell.alignment = Alignment(horizontal='center', vertical='center')
        from openpyxl.utils import get_column_letter
        ws.column_dimensions[get_column_letter(c)].width = w

def wcell(ws, r, c, v, bold=False, color=None):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = Font(name='微软雅黑', bold=bold, size=10, color=color or '000000')
    cell.border = thin; cell.alignment = wrap
    return cell

# ========== 7大流程域定义 ==========
domains = {
    'L2C-从线索到回款': {
        'name': 'L2C (Lead to Cash) 从线索到回款',
        'desc': '销售全流程管理，从获取客户到完成回款',
        'tool': '企微 + WorkBot',
        'stages': [
            ('01', '线索挖掘', '自动搜索潜客、生成问题链', '024-智能客户勘探\n022-销售线索延展', '潜在客户清单'),
            ('02', '客户分析', '深度诊断、碎片整理、读懂意图', '029-沟通前深度分析\n001-企业诊断\n005-碎片信息结构化\n006-沟通四层解读', '客户画像+诊断报告'),
            ('03', '商机评估', '验证诊断、逻辑分层、打分排序', '002-诊断验证\n003-逻辑层次区分\n004-混沌问题拆解\n037-商机评分排序', 'A/B/C/D分级列表'),
            ('04', '策略话术', '破局演示、个性化话术、陪跑脚本', '032-企业初步碰撞\n033-HR话术\n025-陪跑脚本\n038-跟客策略生成', '跟客策略+话术包'),
            ('05', '跟进执行', '记录跟进、识别信号、更新状态', '034-人才培训\n039-跟进执行助手', '跟进记录+状态更新'),
            ('06', '复盘沉淀', '判断成交时机、沉淀经验', '040-复盘与成交推进', '成交方案/调整建议'),
        ]
    },
    'I2P-从创意到发布': {
        'name': 'I2P (Idea to Publish) 从创意到发布',
        'desc': '内容生产全流程：选题→文案→脚本→剪辑→发布',
        'tool': 'WorkBot + IMA + 企微',
        'stages': [
            ('01', '选题策划', '定选题、搜集素材、定调性', '020-短视频对标账号搜索\n(需开发:热点分析Skill)', '选题单'),
            ('02', '文案撰写', '写口播文案', '019-老板视角文章审核\n021-文章审核后优化\n030-写作包工头', '文案终稿'),
            ('03', '脚本分镜', '文案转拍摄脚本', '025-陪跑脚本生成术\n(需开发: 脚本分镜Skill)', '拍摄脚本'),
            ('04', '拍摄剪辑', '拍摄、剪辑成片', '(需开发: 剪辑助手Skill)', '成片视频'),
            ('05', '发布复盘', '多平台发布、数据复盘', '(需开发: 多平台发布Skill)', '发布记录+数据'),
        ]
    },
    'H2R-从入职到离职': {
        'name': 'H2R (Hire to Retire) 从入职到离职',
        'desc': '人力资源管理全生命周期',
        'tool': '企微 + WorkBot',
        'stages': [
            ('01', '招聘', '发布职位、筛选简历、面试安排', '033-HR话术生成\n(需开发:简历筛选Skill)', '候选人清单'),
            ('02', '入职', '办理入职、开通账号', '(需开发:入职流程Skill)', '入职完成'),
            ('03', '培训', '新人培训、技能提升', '034-人才培训课纲\n(需开发:培训助手Skill)', '培训记录'),
            ('04', '绩效考核', 'KPI设定、评估反馈', '(需开发:绩效评估Skill)', '绩效报告'),
            ('05', '薪酬福利', '算薪、发薪', '(需开发:薪酬计算Skill)', '工资条'),
            ('06', '离职', '离职面谈、交接', '(需开发:离职流程Skill)', '离职完成'),
        ]
    },
    'T2E-从工单到升级': {
        'name': 'T2E (Ticket to Escalation) 从工单到升级',
        'desc': '客服工单全流程管理',
        'tool': '企微 + WorkBot',
        'stages': [
            ('01', '工单创建', '接收反馈、自动创建工单', '(需开发:工单创建Skill)', '工单记录'),
            ('02', '工单分配', '按技能/忙闲自动分配', '(需开发:工单分配Skill)', '已分配工单'),
            ('03', '工单处理', '解决问题、知识库推荐', '(需开发:客服助手Skill)', '处理记录'),
            ('04', '升级管理', '判断升级条件、通知主管', '(需开发:升级判断Skill)', '升级记录'),
            ('05', '关闭回访', '满意度回访、归档', '(需开发:回访Skill)', '回访记录'),
        ]
    },
    'P2P-从采购到付款': {
        'name': 'P2P (Procure to Pay) 从采购到付款',
        'desc': '采购全流程管理',
        'tool': '企微 + WorkBot',
        'stages': [
            ('01', '需求提出', '业务部门提采购需求', '(需开发:采购需求Skill)', '需求单'),
            ('02', '寻源比价', '找供应商、比价', '(需开发:比价助手Skill)', '比价表'),
            ('03', '合同下单', '签合同、下单', '(需开发:合同审核Skill)', '已签合同'),
            ('04', '收货验收', '到货核对、质检', '(需开发:验收Skill)', '验收单'),
            ('05', '对账付款', '对账、付款', '(需开发:对账Skill)', '付款记录'),
        ]
    },
    'A2C-从获客到留存': {
        'name': 'A2C (Acquire to Cultivate) 从获客到留存',
        'desc': '客户生命周期管理',
        'tool': '企微 + WorkBot',
        'stages': [
            ('01', '获客引流', '多渠道获取流量/潜客', '024-智能客户勘探', '潜客清单'),
            ('02', '转化成交', '推动首次购买', 'L2C全套技能可用', '成交记录'),
            ('03', '服务履约', '交付产品/服务', '(需开发:履约跟踪Skill)', '交付确认'),
            ('04', '留存复购', '持续服务、引导复购', '(需开发:复购提醒Skill)', '复购记录'),
            ('05', '裂变推荐', '老带新', '(需开发:转介绍Skill)', '推荐记录'),
        ]
    },
    'BASE-底层通用技能': {
        'name': 'BASE 底层通用技能（跨域共用）',
        'desc': '所有流程域都需要的底层的思维/分析方法技能',
        'tool': 'WorkBot',
        'stages': [
            ('通用', '诊断分析', '企业诊断、矛盾溯源、验证追问', '001-企业诊断\n002-诊断验证\n003-逻辑层次区分\n004-混沌问题拆解',  '诊断报告'),
            ('通用', '信息处理', '碎片整理、深度分析、沟通解读', '005-碎片信息结构化\n006-沟通四层解读\n029-客户深度分析', '结构化信息'),
            ('通用', '学习方法', '陌生领域建模、委托式学习、任务确认', '009-陌生领域建模\n010-委托式学习\n012-任务确认三问\n011-深度溯源', '学习成果'),
            ('通用', '效率提升', '一次多产、对比迭代、模板封装', '008-效率跃迁\n013-模仿封装\n014-内容结构设计\n036-Skill标准模板', '效率工具'),
            ('通用', '元认知', '双我对话、隐性观察、细节捕捉', '015-元认知嵌套\n016-双我对话\n017-隐性观察\n018-关键细节捕捉', '认知提升'),
        ]
    }
}

# ========== 创建文件夹 & 生成Excel ==========
for folder_name, info in domains.items():
    domain_dir = os.path.join(BASE, folder_name)
    skills_dir = os.path.join(domain_dir, 'skills')
    os.makedirs(skills_dir, exist_ok=True)

    # 创建Excel
    wb = openpyxl.Workbook()

    # Sheet 1: 全景图
    ws = wb.active
    ws.title = '全景图'
    ws.cell(row=1, column=1, value=info['name']).font = Font(name='微软雅黑', bold=True, size=13)
    ws.merge_cells('A1:F1')
    ws.cell(row=2, column=1, value=f'适用工具: {info["tool"]}  |  {info["desc"]}').font = Font(name='微软雅黑', size=10, color='666666')
    ws.merge_cells('A2:F2')

    style_header(ws, 4, ['阶段', '阶段名称', '核心任务', '已有/需开发Skills', '输出物', '状态'], [8,18,40,45,25,12])

    for i, stage in enumerate(info['stages'], 5):
        for j, v in enumerate(stage, 1):
            status = '已有' if '需开发' not in v and '已创建' in str(v) else ('部分已有' if 'SKILL' in str(v) or 'Skill' in str(v) or '技能' in str(v) or len(str(v)) > 5 else '需开发')
            if j < 6:
                wcell(ws, i, j, v)
            else:
                wcell(ws, i, j, status)

    # Sheet 2: Skill清单
    ws2 = wb.create_sheet('Skill清单')
    style_header(ws2, 1, ['编号', 'Skill名称', '来源', '功能描述', '所属阶段', '标准化状态'], [8,35,15,55,15,15])

    skill_count = 0
    for stage in info['stages']:
        skills_text = stage[3]
        for skill_line in skills_text.split('\n'):
            skill_line = skill_line.strip()
            if not skill_line or skill_line.startswith('(需开发') or skill_line.startswith('需开发'):
                continue
            skill_count += 1
            parts = skill_line.split('-', 1)
            skill_id = parts[0].strip() if parts[0].strip().isdigit() else ''
            skill_name = parts[1].strip() if len(parts) > 1 else skill_line
            wcell(ws2, skill_count+1, 1, skill_id)
            wcell(ws2, skill_count+1, 2, skill_name)
            wcell(ws2, skill_count+1, 3, 'workbuddy')
    wcell(ws2, 1, 6, f'共{skill_count}个已有Skill')  # overwrite header for count

    # Sheet 3: 需开发的Skill
    ws3 = wb.create_sheet('待开发清单')
    style_header(ws3, 1, ['阶段', 'Skill名称', '优先级', '开发思路', '关联现有资源'], [15,35,10,50,30])

    dev_row = 2
    for stage in info['stages']:
        skills_text = stage[3]
        for skill_line in skills_text.split('\n'):
            skill_line = skill_line.strip()
            if '(需开发:' in skill_line or skill_line.startswith('需开发'):
                name = skill_line.replace('(需开发:', '').replace('需开发:', '').replace(')', '').strip()
                wcell(ws3, dev_row, 1, stage[1])
                wcell(ws3, dev_row, 2, name)
                wcell(ws3, dev_row, 3, '中')
                wcell(ws3, dev_row, 4, '待规划')
                wcell(ws3, dev_row, 5, '')
                dev_row += 1

    # 自动调整列宽
    filepath = os.path.join(domain_dir, f'{folder_name}_流程地图.xlsx')
    wb.save(filepath)
    print(f'[OK] {folder_name}')

print(f'\n全部生成完毕！共 {len(domains)} 个流程域')
