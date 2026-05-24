"""
多域流水线配置 - 定义每个企业流程域的环节、SKILL映射、流转规则
"""

import os

# SKILL.md 文件根目录（任务2的路径）
SKILL_BASE = os.path.expanduser(
    "~/Desktop/任务2：skills的串联"
)

# ==================== 域定义 ====================

DOMAINS = {
    "I2P": {
        "name": "从创意到发布",
        "description": "内容创作全流程：从选题策划到多平台发布复盘",
        "path": "I2P-从创意到发布",
        "roles": {
            "A": {
                "name": "选题策划",
                "skills": ["101.热点选题分析"],
                "next": "B",
                "prompt_template": (
                    "你是一个内容策划专家。请根据以下信息进行热点选题分析，输出选题方案。"
                ),
            },
            "B": {
                "name": "脚本创作",
                "skills": ["102.脚本分镜转换"],
                "next": "C",
                "prompt_template": (
                    "你是一个短视频脚本导演。请根据通过的文案，输出可执行的分镜拍摄脚本。"
                ),
            },
            "C": {
                "name": "视频剪辑",
                "skills": ["103.视频初剪助手"],
                "next": "D",
                "prompt_template": (
                    "你是一个视频剪辑师。请根据分镜脚本和素材，输出初剪方案和剪辑指导。"
                ),
            },
            "D": {
                "name": "发布运营",
                "skills": ["104.多平台发布助手"],
                "next": "done",
                "prompt_template": (
                    "你是一个多平台运营专家。请根据成片内容，适配各平台并输出发布方案。"
                ),
            },
        },
        "review_skills": [
            "019.老板视角公众号文章审核（转化型内容）",
            "105.内容数据复盘",
        ],
    },
    "L2C": {
        "name": "从线索到回款",
        "description": "销售全流程：从线索挖掘到成交回款",
        "path": "L2C-从线索到回款",
        "roles": {
            "A": {
                "name": "线索挖掘",
                "skills": ["024.智能客户勘探", "022.销售线索延展与结构化提问生成"],
                "next": "B",
                "prompt_template": (
                    "你是一个销售线索挖掘专家。请根据目标客户画像，输出潜在客户清单和初步分析。"
                ),
            },
            "B": {
                "name": "企业诊断",
                "skills": [
                    "001.企业诊断与矛盾溯源",
                    "002.诊断验证与关键追问",
                ],
                "next": "C",
                "prompt_template": (
                    "你是一个企业诊断顾问。请根据客户信息，输出企业诊断报告。"
                ),
            },
            "C": {
                "name": "方案报价",
                "skills": ["041.报价方案生成器", "042.成交推进术"],
                "next": "D",
                "prompt_template": (
                    "你是一个销售方案专家。请根据诊断结果，输出定制化报价方案。"
                ),
            },
            "D": {
                "name": "成交回款",
                "skills": ["040.复盘与成交推进"],
                "next": "done",
                "prompt_template": (
                    "你是一个成交推进专家。请根据当前进展，输出成交策略和下一步行动。"
                ),
            },
        },
        "review_skills": [
            "029.客户沟通前深度分析框架（细颗粒度版）",
            "033.异议应对库",
        ],
    },
    "A2C": {
        "name": "从获客到留存",
        "description": "客户运营全流程：从获客转化到留存复购裂变",
        "path": "A2C-从获客到留存",
        "roles": {
            "A": {
                "name": "获客转化",
                "skills": [],
                "next": "B",
                "prompt_template": "你是一个获客转化专家。请制定获客策略和转化方案。",
            },
            "B": {
                "name": "留存复购",
                "skills": ["003.留存复购Skill"],
                "next": "C",
                "prompt_template": "你是一个客户留存专家。请输出留存和复购策略。",
            },
            "C": {
                "name": "口碑裂变",
                "skills": ["004.口碑裂变Skill", "005.转介绍Skill"],
                "next": "done",
                "prompt_template": "你是一个口碑营销专家。请输出裂变和转介绍方案。",
            },
        },
        "review_skills": [],
    },
    "H2R": {
        "name": "从入职到离职",
        "description": "人力资源管理全流程",
        "path": "H2R-从入职到离职",
        "roles": {
            "A": {
                "name": "入职管理",
                "skills": ["002.入职办理Skill"],
                "next": "B",
                "prompt_template": "你是一个HR入职管理专家。请输出入职办理方案。",
            },
            "B": {
                "name": "绩效薪酬",
                "skills": ["005.绩效考核Skill", "006.薪酬核算Skill"],
                "next": "C",
                "prompt_template": "你是一个绩效薪酬专家。请输出绩效考核和薪酬核算方案。",
            },
            "C": {
                "name": "离职管理",
                "skills": ["007.离职面谈Skill"],
                "next": "done",
                "prompt_template": "你是一个离职管理专家。请输出离职面谈和交接方案。",
            },
        },
        "review_skills": [
            "033.人力资源boss等沟通的个性化话术",
            "034.图特五金的人才培训",
        ],
    },
}

# ==================== 工具函数 ====================

def get_domain_list():
    """返回所有可用域列表"""
    return {k: {"name": v["name"], "description": v["description"]} for k, v in DOMAINS.items()}


def get_domain(domain_id):
    """获取指定域的配置"""
    return DOMAINS.get(domain_id)


def get_role_skills(domain_id, role_id):
    """获取指定域下某个角色对应的SKILL.md路径列表"""
    domain = DOMAINS.get(domain_id)
    if not domain:
        return []
    role = domain["roles"].get(role_id)
    if not role:
        return []
    base = os.path.join(SKILL_BASE, domain["path"], "skills")
    paths = []
    for skill_name in role["skills"]:
        skill_path = os.path.join(base, skill_name, "SKILL.md")
        if os.path.exists(skill_path):
            paths.append(skill_path)
    return paths


def get_next_role(domain_id, current_role):
    """获取下一环节的角色ID"""
    domain = DOMAINS.get(domain_id)
    if not domain:
        return "done"
    role = domain["roles"].get(current_role)
    if not role:
        return "done"
    return role.get("next", "done")


def get_role_name(domain_id, role_id):
    """获取角色显示名称"""
    domain = DOMAINS.get(domain_id)
    if not domain:
        return role_id
    role = domain["roles"].get(role_id)
    return role["name"] if role else role_id


def get_flow_steps(domain_id):
    """获取完整流程步骤列表"""
    domain = DOMAINS.get(domain_id)
    if not domain:
        return []
    steps = []
    for rid, rdata in domain["roles"].items():
        steps.append({"id": rid, "name": rdata["name"]})
    return steps
