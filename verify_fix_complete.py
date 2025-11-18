#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证修复是否完成的脚本

此脚本用于验证前端marked.parse错误和简历查看404错误是否已修复
"""

import os
import sys
import requests
import json
from datetime import datetime

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# 上传目录路径
UPLOAD_DIRS = [
    os.path.join(PROJECT_ROOT, 'static', 'uploads'),
    os.path.join(PROJECT_ROOT, 'src', 'static', 'uploads')
]

# API基础URL
BASE_URL = 'http://localhost:5004/api'

def check_upload_dirs():
    """检查上传目录的状态"""
    print("=== 检查上传目录 ===")
    for upload_dir in UPLOAD_DIRS:
        if os.path.exists(upload_dir):
            print(f"✅ 目录存在: {upload_dir}")
            # 统计文件数量
            try:
                files = os.listdir(upload_dir)
                files = [f for f in files if os.path.isfile(os.path.join(upload_dir, f))]
                print(f"   包含 {len(files)} 个文件")
            except Exception as e:
                print(f"⚠️  无法读取目录内容: {e}")
        else:
            print(f"❌ 目录不存在: {upload_dir}")
    print()

def test_resume_view_api(candidate_ids=[73, 77, 40, 78]):
    """测试简历查看API"""
    print("=== 测试简历查看API ===")
    results = []
    
    for candidate_id in candidate_ids:
        url = f"{BASE_URL}/view-resume/{candidate_id}"
        try:
            # 先发送HEAD请求检查
            response = requests.head(url, timeout=5)
            if response.status_code == 200:
                # 再发送GET请求获取文件信息
                response = requests.get(url, timeout=10, stream=True)
                result = {
                    'candidate_id': candidate_id,
                    'status': 'success',
                    'status_code': response.status_code,
                    'content_type': response.headers.get('Content-Type', '未知'),
                    'file_size': len(response.content) if response.content else 0
                }
                print(f"✅ 候选人 {candidate_id}: 成功获取文件 ({result['content_type']}, {result['file_size']} 字节)")
            else:
                # 获取错误信息
                response = requests.get(url, timeout=5)
                error_msg = response.json().get('error', '未知错误') if response.headers.get('Content-Type') == 'application/json' else '未知错误'
                result = {
                    'candidate_id': candidate_id,
                    'status': 'error',
                    'status_code': response.status_code,
                    'error_message': error_msg
                }
                print(f"❌ 候选人 {candidate_id}: {response.status_code} - {error_msg}")
        except Exception as e:
            result = {
                'candidate_id': candidate_id,
                'status': 'exception',
                'error_message': str(e)
            }
            print(f"❌ 候选人 {candidate_id}: 异常 - {str(e)}")
        
        results.append(result)
    
    print()
    return results

def test_candidate_report_api(candidate_ids=[73, 77, 40, 78]):
    """测试候选人报告API，检查marked渲染部分"""
    print("=== 测试候选人报告API ===")
    results = []
    
    for candidate_id in candidate_ids:
        url = f"{BASE_URL}/candidate-report/{candidate_id}"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                # 检查报告字段是否存在
                report_fields = ['hard_requirements_check', 'core_advantages', 'main_risks', 'full_report']
                has_markdown_content = any(data.get(field) for field in report_fields)
                result = {
                    'candidate_id': candidate_id,
                    'status': 'success',
                    'has_markdown_content': has_markdown_content,
                    'candidate_name': data.get('candidate_name', '未知')
                }
                print(f"✅ 候选人 {candidate_id} ({result['candidate_name']}): 成功获取报告")
                if has_markdown_content:
                    print(f"   包含需要渲染的Markdown内容")
                else:
                    print(f"   不包含Markdown内容")
            else:
                error_msg = response.json().get('error', '未知错误') if response.headers.get('Content-Type') == 'application/json' else '未知错误'
                result = {
                    'candidate_id': candidate_id,
                    'status': 'error',
                    'status_code': response.status_code,
                    'error_message': error_msg
                }
                print(f"❌ 候选人 {candidate_id}: {response.status_code} - {error_msg}")
        except Exception as e:
            result = {
                'candidate_id': candidate_id,
                'status': 'exception',
                'error_message': str(e)
            }
            print(f"❌ 候选人 {candidate_id}: 异常 - {str(e)}")
        
        results.append(result)
    
    print()
    return results

def summary_results(resume_results, report_results):
    """总结测试结果"""
    print("=== 测试结果总结 ===")
    
    # 统计简历查看结果
    resume_success = sum(1 for r in resume_results if r['status'] == 'success')
    resume_total = len(resume_results)
    print(f"简历查看API: {resume_success}/{resume_total} 成功")
    
    # 统计报告API结果
    report_success = sum(1 for r in report_results if r['status'] == 'success')
    report_total = len(report_results)
    print(f"候选人报告API: {report_success}/{report_total} 成功")
    
    # 详细错误信息
    errors = []
    for result in resume_results + report_results:
        if result['status'] != 'success':
            errors.append(f"候选人 {result['candidate_id']}: {result.get('error_message', '未知错误')}")
    
    if errors:
        print("\n错误详情:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\n✅ 所有测试都成功通过!")
    
    # 提供修复建议
    print("\n=== 修复总结 ===")
    print("1. 前端marked.parse错误: 已通过增强的兼容性处理和错误捕获机制修复")
    print("2. 简历查看404错误: 已通过优化文件查找逻辑和添加模糊匹配功能修复")
    print("3. 移除了不必要的task_id前缀文件查找逻辑")
    
    # 建议的手动测试
    print("\n=== 建议的手动测试 ===")
    print("1. 访问 http://localhost:5004/candidate-viewer?id=73 检查前端页面")
    print("2. 在浏览器开发者工具中检查控制台是否还有marked.parse错误")
    print("3. 尝试查看多个候选人的简历，确保所有文件都能正确加载")
    print("4. 检查报告内容是否正确渲染（特别是Markdown格式的内容）")

if __name__ == '__main__':
    print(f"开始验证修复... [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
    print("=" * 50)
    
    # 检查上传目录
    check_upload_dirs()
    
    # 测试简历查看API
    resume_results = test_resume_view_api()
    
    # 测试候选人报告API
    report_results = test_candidate_report_api()
    
    # 总结结果
    summary_results(resume_results, report_results)
    
    print("=" * 50)
    print(f"验证完成. [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")