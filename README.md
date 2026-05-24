# 流水线系统 - 本地运行指南

> 多域AI工作流协作平台 | Python Flask | 读取SKILL.md做提示词

---

## 一、这是什么

一个Web工具，让任务在多个AI角色之间流转。

- **前端**：浏览器打开 http://localhost:5000
- **后端**：Python Flask服务
- **数据库**：SQLite（不用装数据库软件）
- **AI引擎**：读你桌面的SKILL.md + 调大模型API

## 二、启动步骤

### 1. 双击启动

```bash
桌面/流水线系统/start.bat     ← 双击这个
```

### 2. 在浏览器打开

```
http://localhost:5000
```

### 3. 登录

下拉选「管理员」→ 进系统

### 4. 配AI才能用（不然AI生成按钮不可用）

打开 `config.py`，填你的API Key：

```python
AI_API_KEY = "sk-你的key"       # DeepSeek / 通义千问 / 任何OpenAI兼容API
AI_API_URL = "https://api.deepseek.com/v1"
AI_MODEL = "deepseek-chat"
```

### 5. （可选）切换域

进系统后左上角下拉框切换：
- **I2P** = 内容生产（选题→脚本→剪辑→发布）
- **L2C** = 销售流程（线索→诊断→报价→成交）
- **A2C** = 客户运营（获客→留存→裂变）
- **H2R** = 人力管理（入职→绩效→离职）

## 三、所有文件在哪

```
桌面/流水线系统/
├── app.py              ← 主程序（不要动）
├── config.py           ← 你的配置（API Key填这里）
├── domain_config.py    ← 域定义和角色映射（想加新域改这里）
├── skill_loader.py     ← 读取SKILL.md的引擎
├── requirements.txt    ← 依赖列表
├── start.bat           ← 一键启动（双击这个）
├── pipeline.db         ← 数据库（自动生成）
└── templates/
    └── index.html      ← 前端页面
```

**SKILL.md 读取路径**（不要动）：

```
~/Desktop/任务2：skills的串联/I2P-从创意到发布/skills/101.热点选题分析/SKILL.md
~/Desktop/任务2：skills的串联/L2C-从线索到回款/skills/001.企业诊断与矛盾溯源/SKILL.md
...依此类推
```

## 四、必要配置

| 配置项 | 文件 | 说明 |
|--------|------|------|
| AI_API_KEY | config.py | **必须填**，不然AI不能用 |
| AI_API_URL | config.py | 默认DeepSeek，可改通义千问等 |
| RAG_ENABLED | config.py | 默认关，开了要填下面两个 |
| COZE_API_TOKEN | config.py | 扣子API Token，RAG用 |
| COZE_KB_ID | config.py | 扣子知识库ID，RAG用 |

## 五、常用操作

| 操作 | 怎么做 |
|------|--------|
| 启动 | 双击 `start.bat` 或 `python app.py` |
| 访问 | 浏览器打开 http://localhost:5000 |
| 停止 | 按 Ctrl+C |
| 重建数据库 | 删掉 pipeline.db，重启自动重建 |
| 改AI模型 | 改 config.py 里的 AI_MODEL |
| 加新域 | 改 domain_config.py，按格式加 |
| 改角色名称 | 改 domain_config.py 对应域的 roles |
| 配RAG | 填 config.py 里 COZE_* 三个配置 |

## 六、给客户展示

不改代码，只改 `domain_config.py` 里的角色名称和描述就能适配不同客户场景。

## 七、GitHub

| 项目 | 地址 |
|------|------|
| 流水线系统 | https://github.com/marquis2021/pipeline-system |
| 写作技能包 | https://github.com/marquis2021/writing-skills |

## 八、技术栈

```
后端：Python 3.8+ / Flask / SQLite / requests
前端：纯HTML + CSS + JavaScript（无框架）
AI：OpenAI兼容API（DeepSeek/通义千问/月之暗面等）
RAG：扣子Coze知识库API（可选）
通知：飞书机器人（可选）
```

---

*版本: v2.0 · 更新: 2026-05-24*
