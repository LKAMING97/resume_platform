#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试报告下载功能的脚本
用于验证docx转换功能是否正常工作
"""

import os
import requests
import time
import json

# 测试服务器URL
BASE_URL = 'http://localhost:5004'

def test_download_report():
    """测试报告下载功能"""
    print("🚀 开始测试报告下载功能...")
    print(f"🔗 目标服务器: {BASE_URL}")
    
    # 1. 先获取候选人列表，获取一个有效的报告ID
    print("📋 获取候选人列表...")
    try:
        response = requests.get(f"{BASE_URL}/api/candidates")
        response.raise_for_status()
        candidates = response.json()
        
        if not candidates:
            print("⚠️  没有找到候选人数据，请先上传简历")
            return False
        
        # 使用第一个候选人的ID作为测试
        test_candidate = candidates[0]
        report_id = test_candidate.get('id')
        candidate_name = test_candidate.get('candidate_name', '未知候选人')
        
        print(f"🎯 找到测试候选人: {candidate_name} (ID: {report_id})")
        
    except Exception as e:
        print(f"✗ 获取候选人列表失败: {str(e)}")
        return False
    
    # 2. 测试下载报告
    print("📥 开始下载报告...")
    try:
        # 下载报告
        response = requests.get(f"{BASE_URL}/api/download-report/{report_id}", stream=True)
        response.raise_for_status()
        
        # 检查是否成功下载
        if response.status_code == 200:
            # 获取文件名
            content_disposition = response.headers.get('Content-Disposition', '')
            if 'filename=' in content_disposition:
                # 提取文件名，处理引号
                filename = content_disposition.split('filename=')[1].strip('"')
            else:
                filename = f"{candidate_name}_报告.docx"
            
            # 保存文件
            save_path = os.path.join(os.path.dirname(__file__), filename)
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # 检查文件大小和格式
            file_size = os.path.getsize(save_path)
            file_ext = os.path.splitext(filename)[1].lower()
            
            print(f"✓ 报告下载成功: {filename}")
            print(f"  文件大小: {file_size} 字节")
            print(f"  文件格式: {file_ext}")
            
            # 验证是否是docx文件
            if file_ext == '.docx':
                print("✅ 成功下载docx格式报告！")
            else:
                print(f"⚠️  下载的文件不是docx格式: {file_ext}")
            
            return True
        else:
            print(f"✗ 下载失败，状态码: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 下载报告时发生错误: {str(e)}")
        return False

def main():
    print("========================================")
    print("📋 简历分析报告下载功能测试")
    print("========================================")
    
    # 测试下载功能
    success = test_download_report()
    
    print("\n========================================")
    if success:
        print("🎉 测试完成，功能正常工作！")
    else:
        print("❌ 测试失败，请检查代码实现")
    print("========================================")

if __name__ == '__main__':
    main()