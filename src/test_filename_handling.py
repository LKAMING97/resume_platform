#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件名处理逻辑
用于验证带重复标记的文件名是否能正确匹配
"""

import os
import sys

# 获取项目根目录
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 模拟view_resume函数中的文件名处理逻辑
def test_filename_handling():
    # 模拟数据库中的文件名（带重复标记）
    db_filename = "【java开发实习生_广州 100-150元_天】罗嗣波 27年应届生（1）.pdf"
    # 模拟实际文件系统中的文件名（原始名称）
    actual_filename = "【java开发实习生_广州 100-150元_天】罗嗣波 27年应届生.pdf"
    
    print(f"数据库中的文件名: {db_filename}")
    print(f"假设的实际文件名: {actual_filename}")
    
    # 模拟我们修改后的逻辑
    name_without_ext, ext = os.path.splitext(db_filename)
    print(f"\n文件名处理过程:")
    print(f"1. 分离名称和扩展名: {name_without_ext} + {ext}")
    
    if "（" in name_without_ext and "）" in name_without_ext:
        print(f"2. 检测到重复标记: '（' 和 '）'")
        # 提取原始文件名（去掉重复标记）
        original_name_candidate = name_without_ext.split("（")[0] + ext
        print(f"3. 提取原始文件名: {original_name_candidate}")
        
        # 验证是否匹配实际文件
        if original_name_candidate == actual_filename:
            print("✅ 测试成功: 成功提取并匹配到原始文件名")
        else:
            print("❌ 测试失败: 提取的文件名与实际文件名不匹配")
    else:
        print("❌ 测试失败: 未检测到文件名中的重复标记")

if __name__ == "__main__":
    test_filename_handling()