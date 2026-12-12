from config import DB_CONFIG
from werkzeug.security import generate_password_hash
from mysqlutil import mysqlutil



CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS `users` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""


def init_table():
    mdb = mysqlutil(*DB_CONFIG)
    try:
        mdb.inserData(CREATE_TABLE_SQL, ())
        print("users 表已就绪")
    except Exception as e:
        print(f"建表失败（可手动执行建表 SQL）: {e}")
    finally:
        mdb.closeConn()


def add_user(username: str, password: str):
    mdb = mysqlutil(*DB_CONFIG)
    try:
        pwd_hash = generate_password_hash(password)
        sql = "INSERT INTO `users` (`username`, `password_hash`) VALUES (%s, %s)"
        return mdb.inserData(sql, (username, pwd_hash))
    finally:
        mdb.closeConn()


if __name__ == "__main__":
    import getpass

    init_table()

    username = input("用户名: ").strip()
    password = getpass.getpass("密码: ")
    if not username or not password:
        print("用户名和密码不能为空")
    else:
        print(add_user(username, password))