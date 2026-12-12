# 面试练习智能体

输入一道面试题，应用会调用 DeepSeek，把回答拆成四部分，帮助你理解面试官的意图、组织回答并复盘知识点。

例如，输入「如何排查一条执行缓慢的 SQL？」后，可以先看「HR 想知道什么」，尝试自己作答，再对照「面试回答」「涉及知识」和「技巧思路」查漏补缺。

## 本地运行

使用 Python 3.10+ 和 MySQL。在项目目录打开 PowerShell，创建虚拟环境并安装依赖。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
~~~

用 MySQL 客户端执行 [schema.sql](schema.sql)，创建 interview_coach 数据库和 HR 问答表。应用使用的数据库账号需要在该库中建表、查询和插入数据的权限。

在同一 PowerShell 窗口设置环境变量并创建第一个登录账号。请将尖括号内的内容连同括号一起替换为实际值。

~~~powershell
$env:DB_USER = '<MySQL 用户名>'
$env:DB_PASSWORD = '<MySQL 密码>'
$env:DEEPSEEK_API_KEY = '<DeepSeek API Key>'
$env:FLASK_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
.\.venv\Scripts\python add_user.py
.\.venv\Scripts\python app.py
~~~

打开 http://127.0.0.1:5000 ，使用刚创建的账号登录。默认连接 localhost 的 3306 端口，可用 DB_HOST、DB_PORT 和 DB_NAME 覆盖。更换数据库名时，请同步修改建表脚本。

## 数据与隐私

- Flask 管理登录会话，用户密码以哈希形式保存。add_user.py 会自动创建 users 表。
- 问题会发送给 DeepSeek，可能产生 API 费用。请勿输入真实个人资料或公司机密。
- 问题与解析结果保存在同一张 HR 表中，当前没有按用户隔离记录。建议仅在本地练习使用。
