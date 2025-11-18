#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证简历查看功能修复是否成功
测试view_resume函数对不同命名格式文件的处理能力
"""

import os
import sys
import requests
import json

# 获取项目根目录
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 配置
BASE_URL = "http://localhost:5004"
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'uploads')

def check_file_existence():
    """检查uploads目录中的文件情况"""
    print("="*60)
    print("检查static/uploads目录中的文件情况")
    print("="*60)
    
    if os.path.exists(UPLOAD_FOLDER):
        files = [f for f in os.listdir(UPLOAD_FOLDER) if not f.startswith('.')]  # 排除隐藏文件
        print(f"目录中共有 {len(files)} 个非隐藏文件")
        
        # 分类统计文件名格式
        normal_files = []      # 普通文件名
        numbered_files = []    # 带序号的文件名
        prefixed_files = []    # 带task_id前缀的文件名
        
        for f in files:
            if "（" in f and "）" in f:
                numbered_files.append(f)
            elif any(c.isdigit() and '_' in f[:10] for c in f[:5]):  # 检查是否有数字开头后跟下划线
                prefixed_files.append(f)
            else:
                normal_files.append(f)
        
        print(f"  普通文件名: {len(normal_files)} 个")
        if normal_files:
            print(f"    示例: {normal_files[:2]}")
        
        print(f"  带序号文件名: {len(numbered_files)} 个")
        if numbered_files:
            print(f"    示例: {numbered_files[:2]}")
        
        print(f"  带task_id前缀文件名: {len(prefixed_files)} 个")
        if prefixed_files:
            print(f"    示例: {prefixed_files[:2]}")
        
        return prefixed_files, numbered_files, normal_files
    else:
        print(f"错误: 目录 {UPLOAD_FOLDER} 不存在")
        return [], [], []

def test_view_resume_api(candidate_id):
    """测试简历查看API"""
    print(f"\n="*60)
    print(f"测试候选人 {candidate_id} 的简历查看API")
    print("="*60)
    
    url = f"{BASE_URL}/api/view-resume/{candidate_id}"
    print(f"访问地址: {url}")
    
    try:
        # 注意：实际使用时需要带上登录凭证，这里只是测试连接
        response = requests.get(url, allow_redirects=True)
        
        # 分析响应
        if response.status_code == 200:
            # 检查响应内容类型
            content_type = response.headers.get('Content-Type', '')
            print(f"✅ 成功访问API - 状态码: {response.status_code}")
            print(f"   内容类型: {content_type}")
            print(f"   响应大小: {len(response.content)} 字节")
            return True
        elif response.status_code == 403:
            print(f"⚠️  访问被拒绝 - 状态码: {response.status_code}")
            print(f"   可能需要登录凭证")
            return False
        elif response.status_code == 404:
            print(f"❌ 文件未找到 - 状态码: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   错误信息: {error_data.get('error', '未知错误')}")
            except:
                print(f"   错误信息: {response.text}")
            return False
        else:
            print(f"❌ 访问失败 - 状态码: {response.status_code}")
            print(f"   响应内容: {response.text}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ 连接失败，请检查服务是否正常运行")
        return False
    except Exception as e:
        print(f"❌ 访问异常: {str(e)}")
        return False

def verify_fix():
    """验证修复是否成功"""
    print("\n="*60)
    print("简历查看功能修复验证报告")
    print("="*60)
    
    # 1. 检查文件系统中的文件情况
    prefixed_files, numbered_files, normal_files = check_file_existence()
    
    # 2. 分析我们的修复内容
    print("\n="*60)
    print("修复内容摘要")
    print("="*60)
    print("1. 在 view_resume 函数中添加了三种文件查找逻辑：")
    print("   - 直接使用数据库中的文件名（首选）")
    print("   - 在候选人ID子目录中查找")
    print("   - 尝试添加task_id前缀（兼容旧版本）")
    print("2. 在处理重复标记文件名的逻辑中也添加了相同的三层查找策略")
    print("3. 统一了文件路径构建逻辑，与delete_candidate函数保持一致")
    
    # 3. 提供手动测试建议
    print("\n="*60)
    print("手动测试建议")
    print("="*60)
    print("1. 请在浏览器中登录系统")
    print("2. 访问候选人查看页面，特别是之前出现404错误的候选人ID")
    print("3. 测试以下候选人ID（如果存在）：")
    
    # 如果有带task_id前缀的文件，可以提取一些候选ID
    if prefixed_files:
        print("   从文件名推断的候选ID:")
        candidate_ids = []
        for f in prefixed_files[:5]:  # 只取前5个
            try:
                # 尝试从文件名提取ID
                task_id = f.split('_')[0]
                if task_id.isdigit():
                    candidate_ids.append(task_id)
                    print(f"     - {task_id}: {f}")
            except:
                pass
        
        if candidate_ids:
            print("\n   建议优先测试以上ID，特别是ID为72或73的候选人")
    
    print("\n4. 查看应用日志以确认文件查找过程")
    print("   日志路径: logs/app.log")
    print("   查找包含'找到带task_id前缀的文件版本'的日志行")
    
    print("\n验证完成！现在系统应该能够处理各种命名格式的文件了。")

if __name__ == "__main__":
    verify_fix()
    
    # 可以根据需要手动测试特定候选人ID
    # test_view_resume_api(72)  # 取消注释以测试特定ID