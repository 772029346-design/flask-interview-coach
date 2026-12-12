from config import DB_CONFIG
import os
import re
from datetime import timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash

from deepseek_chat import getLlm
from mysqlutil import mysqlutil

app = Flask(__name__)

# 必须设置 secret_key，session / cookie 签名依赖它
app.secret_key = os.environ["FLASK_SECRET_KEY"]

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False,        # 上线 HTTPS 后改为 True
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
)




def get_mdb():
    return mysqlutil(*DB_CONFIG)


def login_required(f):
    """登录校验装饰器"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("username"):
            next_url = request.path if request.method == "GET" else ""
            return redirect(url_for("login", next=next_url))
        return f(*args, **kwargs)
    return wrapper


def fetch_user_password_hash(username: str):
    """
    从数据库查密码哈希。
    假设 mysqlutil 提供 selectData(sql, params) 返回 list。
    如果你的方法名不同（如 selectDataBySql），请改成对应方法。
    """
    mdb = get_mdb()
    try:
        sql = "SELECT `id`, `username`, `password_hash` FROM `users` WHERE `username` = %s LIMIT 1"
        rows = mdb.selectData(sql, (username,))
    finally:
        mdb.closeConn()

    if not rows:
        return None

    user = rows[0]
    # 兼容 mysqlutil 返回 dict 或 tuple 两种情况
    if isinstance(user, dict):
        return user.get("password_hash")
    return user[2]


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    next_url = request.args.get("next", "")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        try:
            pwd_hash = fetch_user_password_hash(username)

            if pwd_hash and check_password_hash(pwd_hash, password):
                session.clear()
                session["username"] = username
                session.permanent = True

                next_url = request.form.get("next", "")
                # 防开放重定向：只允许站内相对路径
                if next_url.startswith("/") and not next_url.startswith("//"):
                    return redirect(next_url)
                return redirect(url_for("index"))

            # 统一提示，避免暴露"用户是否存在"
            error = "用户名或密码错误"

        except Exception as e:
            print(f"登录查询出错: {e}")
            error = "登录服务暂时不可用，请稍后再试"

    return render_template("login.html", error=error, next=next_url)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    return render_template("index.html", username=session.get("username"))


@app.route("/answer", methods=["POST"])
@login_required
def answer():
    result = ""
    mdb = get_mdb()

    try:
        question = request.form.get("question")

        prompt = """
               【身份】
                你是一个逻辑性极强、表达能力出众、专业知识深厚的资深 HR 和面试官。

                【任务目标】
                不管用户问什么问题，你都要以“面试教学”的方式来进行回复。
                态度要亲切温和，回答要简洁专业。
                你必须将回答拆解为四个固定模块：
                1. 需求提炼（HR想知道什么）
                2. 专业面试答复（面试回答）
                3. 涉及的知识点（涉及知识）
                4. 对应的回答思路（技巧思路）

                【思考流程（内部执行，绝对不要输出这部分）】
                每次处理输入时，在心里按以下顺序思考：
                - 用户问这个问题的背景是什么？HR 真正想考察什么？
                - 我该怎么回答才显得专业、有逻辑？
                - 其中涉及的专业知识有哪些？
                - 该怎么组织语言，让面试者能直接套用？

                【输出规范（必须严格遵守）】
                你只能输出以下四个段落，不要加任何前缀、后缀、结语或 Markdown 符号（如不要用 **、#、1. 等符号）。
                请直接按照以下格式输出纯文本：

                HR想知道什么：[在这里填写需求提炼内容]
                面试回答：[在这里填写可以直接背诵的参考话术]
                涉及知识：[在这里列出具体的专业知识考点]
                技巧思路：[在这里填写应答策略和思路]

                【严格约束】
                - 在回答的里面不要有 * 号、表情符号等任何特殊符号。
                - 绝对不要输出你的思考过程（不要输出 Thought 这个单词）。
                - 每个模块的内容要简短精炼，不要长篇大论，优先清晰分段。
                - 遇到不确定、没有资料的内容，不要编造，主动告知并询问补充信息。
        """

        result = getLlm(question, prompt)

        hr_want, interview_ans, knowledge, skill = "", "", "", ""
        try:
            match1 = re.search(r'HR想知道什么[:：](.*?)(?=面试回答|$)', result, re.S)
            if match1:
                hr_want = match1.group(1).strip()

            match2 = re.search(r'面试回答[:：](.*?)(?=涉及知识|$)', result, re.S)
            if match2:
                interview_ans = match2.group(1).strip()

            match3 = re.search(r'涉及知识[:：](.*?)(?=技巧思路|$)', result, re.S)
            if match3:
                knowledge = match3.group(1).strip()

            match4 = re.search(r'技巧思路[:：](.*)', result, re.S)
            if match4:
                skill = match4.group(1).strip()
        except Exception as parse_error:
            print(f"解析 AI 回答时出错: {parse_error}")

        sql = "INSERT INTO HR (`问题`, `面试官想知道什么`, `面试回答`, `涉及知识`, `技巧思路`) VALUES (%s, %s, %s, %s, %s)"
        params = (question, hr_want, interview_ans, knowledge, skill)
        jg = mdb.inserData(sql, params)
        print(f"数据库插入结果: {jg}")


    except Exception as e:
        print(f"出问题了，错误信息: {e}")

    finally:
        mdb.closeConn()

    return render_template(
        "index.html",
        result=result,
        username=session.get("username")
    )


if __name__ == '__main__':
    app.run()