#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
批量生成简历打分规则工具
用于为多个岗位JD生成对应的打分规则，便于专家评审智能体效果
"""

import os
import json
from datetime import datetime
from dify_client import DifyClient

def clear_screen():
    """清空屏幕"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """打印程序标题"""
    header = """
    ==================================================
                 批量生成简历打分规则工具              
    ==================================================
    此工具用于为多个岗位JD生成对应的打分规则
    生成的规则将保存到当前目录下的rules文件夹中
    """
    print(header)

def get_input_with_prompt(prompt, allow_multiline=True):
    """
    获取用户输入，支持多行输入
    :param prompt: 提示信息
    :param allow_multiline: 是否允许多行输入
    :return: 用户输入的文本
    """
    print(prompt)
    if allow_multiline:
        print("（输入完成后按Ctrl+D结束输入，Windows用户按Ctrl+Z然后回车）")
        lines = []
        while True:
            try:
                line = input()
                lines.append(line)
            except EOFError:
                break
        return '\n'.join(lines)
    else:
        return input().strip()

def save_scoring_rule(jd_text, special_requirements, rule_text, index):
    """
    保存生成的打分规则
    :param jd_text: 岗位JD文本
    :param special_requirements: 特殊要求
    :param rule_text: 生成的规则文本
    :param index: 序号
    :return: 保存的文件路径
    """
    # 创建rules文件夹
    os.makedirs('rules', exist_ok=True)
    
    # 生成文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"rules/rule_{index}_{timestamp}.txt"
    
    # 保存内容
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write(f"打分规则 #{index} - 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("【岗位JD】\n")
        f.write("-" * 60 + "\n")
        f.write(jd_text + "\n\n")
        
        if special_requirements.strip():
            f.write("【特殊要求】\n")
            f.write("-" * 60 + "\n")
            f.write(special_requirements + "\n\n")
        
        f.write("【生成的打分规则】\n")
        f.write("-" * 60 + "\n")
        f.write(rule_text + "\n")
    
    return filename

def generate_rules_batch():
    """批量生成打分规则的主函数"""
    # 初始化Dify客户端
    try:
        dify = DifyClient()
        print("✓ Dify客户端初始化成功")
    except Exception as e:
        print(f"✗ Dify客户端初始化失败: {e}")
        print("请检查dify_client.py文件是否存在且配置正确")
        return
    
    # 获取要处理的JD数量
    while True:
        try:
            count = input("请输入要处理的岗位JD数量: ")
            count = int(count)
            if count > 0:
                break
            print("请输入大于0的整数")
        except ValueError:
            print("请输入有效的数字")
    
    print(f"\n准备处理 {count} 个岗位JD...\n")
    
    # 处理每个JD
    success_count = 0
    for i in range(1, count + 1):
        print(f"\n{'=' * 60}")
        print(f"处理岗位JD #{i}/{count}")
        print(f"{'=' * 60}")
        
        # 获取JD文本
        jd_text = get_input_with_prompt("请输入岗位JD内容：")
        if not jd_text.strip():
            print("✗ JD内容不能为空，跳过此条目")
            continue
        
        # 获取特殊要求
        special_requirements = get_input_with_prompt("请输入特殊要求（可选，直接回车跳过）：", allow_multiline=False)
        
        print("\n正在生成打分规则...")
        
        # 调用Dify生成打分规则
        try:
            rule_text = dify.generate_scoring_rules(jd_text, special_requirements)
            
            if rule_text:
                # 保存规则
                filename = save_scoring_rule(jd_text, special_requirements, rule_text, i)
                print(f"✓ 打分规则生成成功！")
                print(f"  已保存到: {filename}")
                success_count += 1
                
                # 显示部分规则内容
                preview = rule_text[:200] + "..." if len(rule_text) > 200 else rule_text
                print("\n规则预览:")
                print("-" * 40)
                print(preview)
                print("-" * 40)
                
            else:
                print("✗ 生成打分规则失败，请检查Dify服务是否正常运行")
        except Exception as e:
            print(f"✗ 生成过程中出错: {e}")
        
        # 询问是否继续
        if i < count:
            choice = input("\n是否继续处理下一个JD？(Y/n): ").strip().lower()
            if choice == 'n':
                print("已取消后续处理")
                break
    
    # 输出总结
    print(f"\n{'=' * 60}")
    print(f"处理完成！")
    print(f"总JDs数: {count}")
    print(f"成功生成规则数: {success_count}")
    print(f"失败数: {count - success_count}")
    print(f"所有成功生成的规则已保存到 rules/ 文件夹中")
    print(f"{'=' * 60}")

def main():
    """主函数"""
    try:
        clear_screen()
        print_header()
        generate_rules_batch()
    except KeyboardInterrupt:
        print("\n\n程序已被用户中断")
    except Exception as e:
        print(f"\n程序运行出错: {e}")
    finally:
        input("\n按回车键退出程序...")

if __name__ == "__main__":
    main()