#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试简历上传功能的脚本
用于验证新的文件命名规则是否正常工作
"""

import os
import requests
import time

# 测试服务器URL
BASE_URL = 'http://localhost:5004'

# 确保测试目录存在
test_dir = os.path.join(os.path.dirname(__file__), 'test_files')
os.makedirs(test_dir, exist_ok=True)

# 创建测试文件
def create_test_file(filename):
    """创建一个简单的文本文件用于测试"""
    filepath = os.path.join(test_dir, filename)
    with open(filepath, 'w') as f:
        f.write(f"This is a test file for {filename}")
    print(f"✓ 创建测试文件: {filepath}")
    return filepath

def upload_resume(filepath):
    """上传简历文件到服务器"""
    url = f"{BASE_URL}/api/create_task"
    files = {'files': (os.path.basename(filepath), open(filepath, 'rb'), 'application/pdf')}
    data = {'standard_jd': '测试岗位描述'}
    
    try:
        response = requests.post(url, files=files, data=data)
        response.raise_for_status()
        print(f"✓ 上传成功: {os.path.basename(filepath)}")
        print(f"  响应状态: {response.status_code}")
        print(f"  响应内容: {response.json()}")
        return response.json()
    except Exception as e:
        print(f"✗ 上传失败: {str(e)}")
        return None

def check_uploaded_files():
    """检查上传目录中的文件，验证命名规则"""
    upload_dir = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    if os.path.exists(upload_dir):
        files = os.listdir(upload_dir)
        print(f"\n📁 上传目录中的文件 ({len(files)} 个):")
        for file in files:
            print(f"  - {file}")
        return files
    else:
        print("✗ 上传目录不存在")
        return []

def main():
    print("🚀 开始测试简历上传功能...")
    print(f"🔗 目标服务器: {BASE_URL}")
    
    # 创建几个测试文件
    test_files = [
        'resume_1.pdf',
        'resume_2.pdf',
        # 测试重复文件名
        'resume_1.pdf'
    ]
    
    for filename in test_files:
        filepath = create_test_file(filename)
        result = upload_resume(filepath)
        if result:
            # 暂停一下，确保文件有时间被处理
            time.sleep(2)
    
    # 检查上传的文件命名
    uploaded_files = check_uploaded_files()
    
    # 分析结果
    print("\n📊 测试结果分析:")
    
    # 检查是否有文件被上传
    if not uploaded_files:
        print("✗ 没有文件被上传到服务器")
        return
    
    # 检查文件命名规则
    has_task_id_prefix = any(file.startswith('task_') for file in uploaded_files)
    if has_task_id_prefix:
        print("✗ 发现有文件使用了task_id前缀，命名规则修改失败")
    else:
        print("✓ 所有文件都没有使用task_id前缀，命名规则修改成功")
    
    # 检查重复文件处理
    resume_1_count = sum(1 for file in uploaded_files if file.startswith('resume_1'))
    if resume_1_count >= 2:
        print("✓ 重复文件已正确处理")
    else:
        print("? 没有发现重复文件的处理记录")
    
    print("\n✅ 测试完成!")

if __name__ == '__main__':
    main()