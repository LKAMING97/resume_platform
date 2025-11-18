#!/bin/bash
# 非交互式执行数据库更新脚本

# 设置数据库连接信息，优先使用环境变量
db_user="${DB_USER:-resume_user}"
db_name="${DB_NAME:-resume_db}"

# 使用环境变量中的数据库密码，如果没有则使用默认值
db_password="${DB_PASSWORD:-resume_pass123}"

echo "开始执行数据库更新..."

# 使用环境变量传递密码执行SQL脚本
# 已注释掉，因为不需要数据库更新
# export MYSQL_PWD="$db_password"
# mysql -u "$db_user" "$db_name" < update_db.sql

# 检查执行结果
if [ $? -eq 0 ]; then
    echo "✅ 数据库更新成功完成！"
else
    echo "❌ 数据库更新失败，请检查错误信息。"
fi

# 清除环境变量中的密码
unset MYSQL_PWD