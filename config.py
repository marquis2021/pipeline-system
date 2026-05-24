"""
流水线系统 - 配置文件
"""
import os

# ===== 飞书配置（通知用，不填也能用） =====
FEISHU_APP_ID = ""
FEISHU_APP_SECRET = ""

# ===== AI 配置（支持 OpenAI 格式的 API） =====
AI_API_KEY = os.environ.get("AI_API_KEY", "")
AI_API_URL = "https://api.deepseek.com/v1"
AI_MODEL = "deepseek-chat"

# ===== RAG 知识库配置（对接扣子Coze知识库） =====
RAG_ENABLED = False                    # 是否启用RAG检索
COZE_API_TOKEN = ""                    # 扣子 Personal Access Token
COZE_KB_ID = ""                        # 扣子知识库ID
COZE_API_BASE = "https://api.coze.cn"  # 扣子API地址（国内版）

# ===== 系统配置 =====
SECRET_KEY = "pipeline-secret-key-2026"
PORT = 5000
