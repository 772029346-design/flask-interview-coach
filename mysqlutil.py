import pymysql

class mysqlutil:
    def __init__(self, host, port, user, password, database):
        """
        初始化数据库连接
        """
        try:
            self.conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor  # 返回字典格式，方便取值
            )
            self.cursor = self.conn.cursor()
        except Exception as e:
            print(f"数据库连接失败: {e}")
            raise e

    def inserData(self, sql, params=None):
        """
        插入数据 (INSERT)
        返回受影响的行数
        """
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as e:
            self.conn.rollback()
            print(f"插入数据失败: {e}")
            return 0

    def selectData(self, sql, params=None):
        """
        查询数据 (SELECT)
        返回一个列表，列表里是字典 (因为上面设置了DictCursor)
        """
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"查询数据失败: {e}")
            return []

    def closeConn(self):
        """
        关闭游标和连接
        """
        try:
            if hasattr(self, 'cursor') and self.cursor:
                self.cursor.close()
            if hasattr(self, 'conn') and self.conn:
                self.conn.close()
        except Exception as e:
            print(f"关闭数据库连接出错: {e}")