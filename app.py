"""
流水线系统 - AI 工作流协作平台
A(文案) → B(脚本) → C(剪辑) → D(发布)
支持多域切换: I2P(内容) / L2C(销售) / A2C(客户) / H2R(人力)
"""
import sqlite3
import os
import json
import datetime
import threading
import traceback
import requests
from flask import Flask, render_template, request, jsonify, session

from config import (
    SECRET_KEY, PORT, AI_API_KEY, AI_API_URL, AI_MODEL,
    FEISHU_APP_ID, FEISHU_APP_SECRET,
    RAG_ENABLED, COZE_API_TOKEN, COZE_KB_ID, COZE_API_BASE,
)
from domain_config import (
    get_domain_list, get_domain, get_role_skills,
    get_next_role, get_role_name, get_flow_steps,
)
from skill_loader import load_combined_prompt

app = Flask(__name__)
app.secret_key = SECRET_KEY
DB_PATH = os.path.join(os.path.dirname(__file__), "pipeline.db")

# ==================== 数据库 ====================

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    conn = get_db()
    # 检查旧表结构，如果存在旧列则迁移
    try:
        cols = [row[1] for row in conn.execute("PRAGMA table_info(tasks)").fetchall()]
        if "copy_ai" in cols:  # 旧版表结构
            print("[迁移] 检测到旧版数据库，正在升级...")
            conn.executescript("DROP TABLE IF EXISTS tasks_old; ALTER TABLE tasks RENAME TO tasks_old;")
    except:
        pass

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            domain_id TEXT DEFAULT 'I2P',
            status TEXT DEFAULT 'pending',
            current_role TEXT DEFAULT 'A',
            ai_output TEXT DEFAULT '',
            final_output TEXT DEFAULT '',
            reviewer_note TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            updated_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS task_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER,
            role TEXT,
            action TEXT,
            detail TEXT DEFAULT '',
            skill_used TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            role TEXT,
            contact_id TEXT DEFAULT ''
        );
    """)

    # 从旧表迁移数据
    try:
        conn.execute("SELECT COUNT(*) FROM tasks_old")
        conn.executescript("""
            INSERT OR IGNORE INTO tasks (id, title, description, status, current_role, created_at, updated_at)
            SELECT id, title, description, status, current_role, created_at, updated_at FROM tasks_old;
        """)
        print(f"[迁移] 已迁移数据")
    except:
        pass

    # 默认员工
    default_staff = [("管理员", "admin", "")]
    for name, role, cid in default_staff:
        conn.execute("INSERT OR IGNORE INTO staff (name, role, contact_id) VALUES (?, ?, ?)", (name, role, cid))
    conn.commit()
    conn.close()

def log_action(task_id, role, action, detail="", skill_used=""):
    conn = get_db()
    conn.execute(
        "INSERT INTO task_logs (task_id, role, action, detail, skill_used) VALUES (?, ?, ?, ?, ?)",
        (task_id, role, action, detail, skill_used),
    )
    conn.execute("UPDATE tasks SET updated_at=datetime('now','localtime') WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

# ==================== AI 生成（集成SKILL.md） ====================

def call_llm(system_prompt, user_prompt):
    """调用 AI API"""
    if not AI_API_KEY:
        return None, "请先在 config.py 中配置 AI_API_KEY"
    try:
        resp = requests.post(
            f"{AI_API_URL.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {AI_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": AI_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.7,
                "max_tokens": 4000,
            },
            timeout=120,
        )
        if resp.status_code != 200:
            return None, f"API 错误: {resp.status_code} {resp.text[:200]}"
        result = resp.json()
        content = result["choices"][0]["message"]["content"]
        return content, None
    except Exception as e:
        return None, f"请求失败: {str(e)}"

def fetch_rag_context(query):
    """从扣子Coze知识库检索相关上下文"""
    if not RAG_ENABLED or not COZE_API_TOKEN or not COZE_KB_ID:
        return ""

    try:
        # Coze Knowledge Retrieval API
        # 文档: https://api.coze.cn/open/docs（知识库检索节点）
        resp = requests.post(
            f"{COZE_API_BASE.rstrip('/')}/v1/knowledge-bases/{COZE_KB_ID}/retrieve",
            headers={
                "Authorization": f"Bearer {COZE_API_TOKEN}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            json={
                "query": query,
                "top_k": 3,
                "type": "paragraph",  # 按段落检索
            },
            timeout=15,
        )
        if resp.status_code != 200:
            print(f"[RAG] API 返回 {resp.status_code}: {resp.text[:200]}")
            return ""

        data = resp.json()
        # 解析返回的段落内容
        chunks = []
        records = data.get("data", {}).get("records", [])
        if not records:
            # 兼容不同的响应格式
            records = data.get("records", [])
        for rec in records:
            text = rec.get("content", rec.get("text", ""))
            if text:
                chunks.append(text)

        if chunks:
            result = "\n\n".join(chunks)
            print(f"[RAG] 检索到 {len(chunks)} 段相关内容")
            return f"\n【知识库参考】\n{result}\n"
        return ""
    except Exception as e:
        print(f"[RAG] 检索失败: {e}")
        return ""

def ai_generate_for_role(task, role_id):
    """
    根据角色ID，从 SKILL.md 加载提示词，调用 AI 生成。
    如果 SKILL.md 不存在，回退到默认提示词。
    """
    domain_id = task["domain_id"]
    domain = get_domain(domain_id)
    if not domain:
        return None, f"未知域: {domain_id}", []

    role_def = domain["roles"].get(role_id)
    if not role_def:
        return None, f"未知角色: {role_id}", []

    # 1. 获取该角色关联的 SKILL.md 文件路径
    skill_paths = get_role_skills(domain_id, role_id)

    # 2. 构建任务上下文
    task_context = f"任务标题：{task['title']}\n任务描述：{task['description']}\n"
    if task.get("final_output"):
        task_context += f"上一环节交付：\n{task['final_output']}\n"

    # 3. 从RAG检索相关上下文
    rag_context = fetch_rag_context(task["title"])
    if rag_context:
        task_context += f"\n参考资料：\n{rag_context}\n"

    # 4. 加载SKILL.md提示词（合并多个skill）
    if skill_paths:
        system_prompt, user_prompt, err = load_combined_prompt(
            skill_paths, task_context, role_def.get("prompt_template", "")
        )
        if err:
            # 回退到默认prompt
            system_prompt = role_def.get("prompt_template", "你是一个专业助手。")
            user_prompt = task_context
    else:
        # 无SKILL.md，直接用角色prompt_template
        system_prompt = role_def.get("prompt_template", "你是一个专业助手。")
        user_prompt = task_context

    # 5. 调用AI
    content, error = call_llm(system_prompt, user_prompt)

    # 记录用了哪些skill
    used_skills = [os.path.basename(os.path.dirname(p)) for p in skill_paths]
    return content, error, used_skills

# ==================== 飞书通知 ====================

_feishu_token = None
_token_expires = 0

def get_feishu_token():
    global _feishu_token, _token_expires
    if not FEISHU_APP_ID or not FEISHU_APP_SECRET:
        return None
    if _feishu_token and datetime.datetime.now().timestamp() < _token_expires:
        return _feishu_token
    try:
        resp = requests.post(
            "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
            json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            _feishu_token = data.get("tenant_access_token")
            _token_expires = (
                datetime.datetime.now().timestamp() + data.get("expire", 7200) - 60
            )
            return _feishu_token
    except:
        pass
    return None

def send_feishu_msg(open_id, title, content):
    token = get_feishu_token()
    if not token:
        return False
    try:
        card = {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {"tag": "plain_text", "content": title},
                "template": "blue",
            },
            "elements": [
                {"tag": "markdown", "content": content},
                {
                    "tag": "action",
                    "actions": [
                        {
                            "tag": "button",
                            "text": {"tag": "plain_text", "content": "打开流水线"},
                            "type": "primary",
                            "multi_url": {
                                "url": f"http://localhost:{PORT}",
                            },
                        }
                    ],
                },
            ],
        }
        resp = requests.post(
            "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={
                "receive_id": open_id,
                "msg_type": "interactive",
                "content": json.dumps(card),
            },
            timeout=10,
        )
        return resp.status_code == 200
    except:
        return False

# ==================== 路由 ====================

@app.route("/")
def index():
    domains = get_domain_list()
    current_domain = request.args.get("domain", session.get("domain", "I2P"))
    session["domain"] = current_domain
    return render_template("index.html", domains=domains, current_domain=current_domain)


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.json
    name = data.get("name", "").strip()
    conn = get_db()
    staff = conn.execute("SELECT * FROM staff WHERE name=?", (name,)).fetchone()
    conn.close()
    if staff:
        session["user"] = dict(staff)
        return jsonify({"ok": True, "user": dict(staff)})
    return jsonify({"ok": False, "msg": "找不到该员工"})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/domains")
def api_domains():
    return jsonify(get_domain_list())


@app.route("/api/domains/<domain_id>/flow")
def api_domain_flow(domain_id):
    domain = get_domain(domain_id)
    if not domain:
        return jsonify({"ok": False, "msg": "未知域"})
    return jsonify({
        "ok": True,
        "name": domain["name"],
        "description": domain["description"],
        "steps": get_flow_steps(domain_id),
    })


@app.route("/api/tasks")
def api_tasks():
    role = request.args.get("role", "")
    domain_id = request.args.get("domain", session.get("domain", "I2P"))
    conn = get_db()
    if role:
        tasks = conn.execute(
            """SELECT * FROM tasks WHERE domain_id=? AND current_role=?
               ORDER BY id DESC LIMIT 50""",
            (domain_id, role),
        ).fetchall()
    else:
        tasks = conn.execute(
            "SELECT * FROM tasks WHERE domain_id=? ORDER BY id DESC LIMIT 50",
            (domain_id,),
        ).fetchall()
    conn.close()
    return jsonify([dict(t) for t in tasks])


@app.route("/api/tasks/<int:task_id>")
def api_task_detail(task_id):
    conn = get_db()
    task = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    logs = conn.execute(
        "SELECT * FROM task_logs WHERE task_id=? ORDER BY id", (task_id,)
    ).fetchall()
    conn.close()
    if not task:
        return jsonify({"ok": False, "msg": "任务不存在"})
    return jsonify({
        "ok": True,
        "task": dict(task),
        "logs": [dict(l) for l in logs],
    })


@app.route("/api/tasks/create", methods=["POST"])
def api_create_task():
    data = request.json
    title = data.get("title", "未命名任务")
    desc = data.get("description", "")
    domain_id = data.get("domain_id", session.get("domain", "I2P"))
    conn = get_db()
    conn.execute(
        "INSERT INTO tasks (title, description, domain_id, status, current_role) VALUES (?, ?, ?, 'pending', 'A')",
        (title, desc, domain_id),
    )
    conn.commit()
    task_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    log_action(task_id, "system", "created", f"创建任务: {title} [域:{domain_id}]")

    domain = get_domain(domain_id)
    role_a_name = get_role_name(domain_id, "A") if domain else "A"
    return jsonify({
        "ok": True,
        "task_id": task_id,
        "next_role_name": role_a_name,
    })


@app.route("/api/tasks/<int:task_id>/ai-generate", methods=["POST"])
def api_ai_generate(task_id):
    role_id = request.json.get("role", "A")
    conn = get_db()
    task = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    conn.close()
    if not task:
        return jsonify({"ok": False, "msg": "任务不存在"})

    # 调用AI（从SKILL.md加载提示词）
    content, error, used_skills = ai_generate_for_role(dict(task), role_id)

    if error:
        return jsonify({"ok": False, "msg": error})

    # 保存AI输出
    conn = get_db()
    conn.execute(
        "UPDATE tasks SET ai_output=?, status='ai_done', updated_at=datetime('now','localtime') WHERE id=?",
        (content, task_id),
    )
    conn.commit()
    conn.close()

    skill_names = ", ".join(used_skills) if used_skills else "默认"
    log_action(task_id, role_id, "ai_generated", f"AI生成完成", skill_names)

    return jsonify({
        "ok": True,
        "content": content,
        "skills_used": used_skills,
    })


@app.route("/api/tasks/<int:task_id>/submit", methods=["POST"])
def api_submit(task_id):
    """提交审核"""
    data = request.json
    content = data.get("content", "")
    role = data.get("role", "A")
    conn = get_db()
    conn.execute(
        "UPDATE tasks SET final_output=?, status='review' WHERE id=?", (content, task_id)
    )
    conn.commit()
    conn.close()
    log_action(task_id, role, "submitted", f"提交审核")
    return jsonify({"ok": True})


@app.route("/api/tasks/<int:task_id>/approve", methods=["POST"])
def api_approve(task_id):
    """审核通过 → 自动流转到下一角色"""
    data = request.json
    role = data.get("role", "A")
    note = data.get("note", "")

    conn = get_db()
    task = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    conn.close()
    if not task:
        return jsonify({"ok": False, "msg": "任务不存在"})

    next_role = get_next_role(task["domain_id"], role)

    conn = get_db()
    conn.execute(
        """UPDATE tasks SET status='pending', current_role=?, reviewer_note=?, final_output='',
            updated_at=datetime('now','localtime') WHERE id=?""",
        (next_role, note, task_id),
    )
    conn.commit()
    conn.close()
    log_action(task_id, role, "approved", f"审核通过，流转至{next_role}")

    if next_role != "done":
        next_name = get_role_name(task["domain_id"], next_role)
        log_action(task_id, "system", "forwarded", f"自动流转到: {next_name}")
    else:
        log_action(task_id, "system", "completed", "全流程完成！")

    return jsonify({"ok": True, "next_role": next_role})


@app.route("/api/tasks/<int:task_id>/reject", methods=["POST"])
def api_reject(task_id):
    """审核打回"""
    data = request.json
    note = data.get("note", "")
    conn = get_db()
    conn.execute(
        "UPDATE tasks SET status='rejected', reviewer_note=? WHERE id=?", (note, task_id)
    )
    conn.commit()
    conn.close()
    log_action(task_id, "review", "rejected", f"打回: {note}")
    return jsonify({"ok": True})


@app.route("/api/tasks/<int:task_id>/retry", methods=["POST"])
def api_retry(task_id):
    """打回后重做"""
    conn = get_db()
    conn.execute("UPDATE tasks SET status='pending' WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    log_action(task_id, "", "retry", "修改后重新提交")
    return jsonify({"ok": True})


@app.route("/api/tasks/<int:task_id>/publish", methods=["POST"])
def api_publish(task_id):
    """标记发布完成"""
    data = request.json
    note = data.get("note", "")
    conn = get_db()
    conn.execute(
        "UPDATE tasks SET status='done', reviewer_note=? WHERE id=?", (note, task_id)
    )
    conn.commit()
    conn.close()
    log_action(task_id, "D", "published", f"已发布: {note}")
    return jsonify({"ok": True})


@app.route("/api/tasks/<int:task_id>/direct-forward", methods=["POST"])
def api_direct_forward(task_id):
    """手动跳过当前环节"""
    data = request.json
    target_role = data.get("target_role", "B")
    conn = get_db()
    conn.execute(
        "UPDATE tasks SET status='pending', current_role=?, final_output='' WHERE id=?",
        (target_role, task_id),
    )
    conn.commit()
    conn.close()
    log_action(task_id, "system", "direct_forward", f"手动跳转到{target_role}")
    return jsonify({"ok": True})


@app.route("/api/stats")
def api_stats():
    domain_id = request.args.get("domain", session.get("domain", "I2P"))
    conn = get_db()
    total = conn.execute(
        "SELECT COUNT(*) as c FROM tasks WHERE domain_id=?", (domain_id,)
    ).fetchone()["c"]
    pending = conn.execute(
        "SELECT COUNT(*) as c FROM tasks WHERE domain_id=? AND status='pending'", (domain_id,)
    ).fetchone()["c"]
    review = conn.execute(
        "SELECT COUNT(*) as c FROM tasks WHERE domain_id=? AND status='review'", (domain_id,)
    ).fetchone()["c"]
    done = conn.execute(
        "SELECT COUNT(*) as c FROM tasks WHERE domain_id=? AND status='done'", (domain_id,)
    ).fetchone()["c"]
    conn.close()
    return jsonify({
        "total": total,
        "pending": pending,
        "review": review,
        "done": done,
    })


@app.route("/api/pipeline/flow")
def api_pipeline_flow():
    domain_id = request.args.get("domain", session.get("domain", "I2P"))
    conn = get_db()
    tasks = conn.execute(
        """SELECT id, title, current_role, status, domain_id FROM tasks
           WHERE domain_id=? AND status NOT IN ('done')
           ORDER BY id DESC LIMIT 20""",
        (domain_id,),
    ).fetchall()
    conn.close()
    result = []
    for t in tasks:
        d = dict(t)
        d["role_name"] = get_role_name(d["domain_id"], d["current_role"])
        result.append(d)
    return jsonify(result)


# ==================== 启动 ====================

if __name__ == "__main__":
    init_db()
    domain_list = ", ".join(get_domain_list().keys())
    print("=" * 50)
    print("  流水线系统 v2.0 - 多域AI工作流平台")
    print("=" * 50)
    print(f"  [访问] http://localhost:{PORT}")
    print(f"  [支持域] {domain_list}")
    print(f"  [当前域] (启动后选择)")
    print(f"  [AI] {'已配置' if AI_API_KEY else '未配置'}")
    print(f"  [RAG] {'已启用' if RAG_ENABLED else '未启用'}")
    print(f"  [飞书] {'已配置' if FEISHU_APP_ID else '未配置'}")
    print("-" * 50)
    app.run(host="0.0.0.0", port=PORT, debug=True)
