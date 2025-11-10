#!/bin/bash
# 非交互式执行数据库更新脚本

# 设置数据库连接信息
db_user="root"
db_name="resume_db"

# 使用app.py中定义的实际数据库密码
db_password="Caciel0825"

echo "开始执行数据库更新..."

# 使用环境变量传递密码执行SQL脚本
export MYSQL_PWD="$db_password"
mysql -u "$db_user" "$db_name" < update_db.sql

# 检查执行结果
if [ $? -eq 0 ]; then
    echo "✅ 数据库更新成功完成！"
else
    echo "❌ 数据库更新失败，请检查错误信息。"
fi

# 清除环境变量中的密码
unset MYSQL_PWD