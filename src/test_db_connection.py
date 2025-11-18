#!/usr/bin/env python3
# 测试数据库连接的简单脚本
import pymysql
import sys

# 尝试多种连接参数组合
connection_params = [
    {'host': 'localhost', 'user': 'root', 'password': 'Caciel0825', 'database': 'resume_db'},
    {'host': 'localhost', 'user': 'root', 'password': '', 'database': 'resume_db'},
    {'host': '127.0.0.1', 'user': 'root', 'password': 'Caciel0825', 'database': 'resume_db'},
    {'host': '127.0.0.1', 'user': 'root', 'password': '', 'database': 'resume_db'},
    {'host': 'localhost', 'user': 'root', 'password': 'Admin123', 'database': 'resume_db'},
    {'host': '127.0.0.1', 'user': 'root', 'password': 'Admin123', 'database': 'resume_db'}
]

print("开始测试数据库连接...")
print("="*50)

for i, params in enumerate(connection_params, 1):
    print(f"测试连接 {i}: {params['host']}, 用户: {params['user']}, 密码: {'*'*len(params['password'])}, 数据库: {params['database']}")
    try:
        conn = pymysql.connect(**params)
        print(f"✅ 连接成功！")
        # 检查数据库是否存在
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            print(f"  数据库中的表数量: {len(tables)}")
        conn.close()
        print(f"  推荐的连接参数: {params}")
        print("="*50)
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")
        print("="*50)

print("测试完成。")