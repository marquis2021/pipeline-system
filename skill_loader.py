"""
SKILL.md 加载器 - 从任务2目录读取SKILL.md，提取提示词内容
"""

import os
import re


def parse_skill_file(filepath):
    """
    解析 SKILL.md 文件，返回结构化内容。
    支持 YAML frontmatter (--- 包裹的元数据) + Markdown 正文。
    """
    if not os.path.exists(filepath):
        return None, f"文件不存在: {filepath}"

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # 解析 YAML frontmatter
    meta = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            yaml_text = parts[1].strip()
            body = parts[2].strip()
            # 简单解析 key: value 对（不依赖 yaml 库）
            for line in yaml_text.split("\n"):
                m = re.match(r"^(\w[\w_]*)\s*:\s*(.+)$", line)
                if m:
                    meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")

    return {
        "meta": meta,
        "name": meta.get("name", os.path.basename(os.path.dirname(filepath))),
        "description": meta.get("description", ""),
        "body": body,
    }, None


def load_skill_prompt(filepath, task_context=""):
    """
    从 SKILL.md 加载提示词，组装成 (system_prompt, user_prompt) 格式。

    参数:
        filepath: SKILL.md 路径
        task_context: 当前任务的具体内容（文案/脚本等）

    返回:
        (system_prompt, user_prompt, error)
    """
    skill, err = parse_skill_file(filepath)
    if err:
        return None, None, err

    # System prompt = SKILL.md 正文
    system_prompt = skill["body"]

    # User prompt = 任务上下文
    user_prompt = task_context if task_context else "请根据上述技能定义执行任务。"

    return system_prompt, user_prompt, None


def load_combined_prompt(skill_paths, task_context="", role_prompt_template=""):
    """
    加载多个SKILL.md并合并提示词。
    用于一个角色关联多个skill的情况。
    """
    parts = []

    # 如果有角色级别的prompt_template，先放进去
    if role_prompt_template:
        parts.append(f"## 角色定位\n{role_prompt_template}\n")

    for path in skill_paths:
        skill, err = parse_skill_file(path)
        if err:
            continue
        skill_name = skill["name"]
        parts.append(f"## 技能: {skill_name}\n{skill['body']}\n")

    combined_system = "\n---\n".join(parts)

    user_prompt = task_context if task_context else "请根据上述技能定义，结合当前任务上下文执行。"

    return combined_system, user_prompt, None
