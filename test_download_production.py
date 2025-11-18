#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试生产环境中的报告下载功能

此脚本用于验证在生产环境中使用python-docx作为首选方案的报告下载功能是否正常工作
"""

import os
import sys
import requests
import argparse
import time
import logging
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("download_test.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='测试生产环境中的报告下载功能')
    parser.add_argument('--host', default='http://localhost:5000', help='应用服务器地址')
    parser.add_argument('--report-id', type=int, help='要下载的报告ID')
    parser.add_argument('--list-reports', action='store_true', help='列出所有可下载的报告')
    parser.add_argument('--output-dir', default='./downloads', help='下载文件保存目录')
    parser.add_argument('--username', default='admin', help='登录用户名')
    parser.add_argument('--password', default='Admin123', help='登录密码')
    return parser.parse_args()

def ensure_output_dir(output_dir):
    """确保输出目录存在"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    logger.info(f"输出目录已准备: {output_dir}")

def login_to_app(session, host, username, password):
    """登录应用获取会话"""
    login_url = f"{host}/login"
    
    # 直接提交登录表单（开发环境使用明文密码）
    login_data = {
        'username': username,
        'password': password
    }
    
    try:
        # 直接提交登录表单，不获取CSRF token
        response = session.post(login_url, data=login_data, allow_redirects=True)
        
        # 检查是否成功登录
        if response.status_code == 200 or response.status_code == 302:
            # 检查是否重定向到主页或包含登录成功信息
            if '/index' in response.url or '/candidates' in response.url:
                logger.info(f"✅ 登录成功: {username}")
                return True
            # 检查重定向历史
            elif response.history and len(response.history) > 0:
                for resp in response.history:
                    if resp.status_code == 302:
                        logger.info(f"✅ 登录成功（重定向）: {username}")
                        return True
            # 检查响应文本
            elif '登录成功' in response.text:
                logger.info(f"✅ 登录成功: {username}")
                return True
            else:
                logger.error(f"❌ 登录失败: 用户名或密码错误")
                logger.debug(f"响应URL: {response.url}")
                logger.debug(f"响应状态: {response.status_code}")
                logger.debug(f"响应内容前100字符: {response.text[:100]}")
                return False
        else:
            logger.error(f"❌ 登录请求失败: HTTP {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ 登录过程中发生错误: {str(e)}")
        return False

def get_reports_list(session, host):
    """获取所有可下载的报告列表"""
    reports_url = f"{host}/api/candidates"
    
    try:
        response = session.get(reports_url)
        if response.status_code == 200:
            try:
                candidates = response.json()
                logger.info(f"✅ 获取到 {len(candidates)} 个候选人报告")
                return candidates
            except ValueError:
                logger.error("❌ 解析报告列表失败: 无效的JSON响应")
                return []
        else:
            logger.error(f"❌ 获取报告列表失败: HTTP {response.status_code}")
            return []
    except Exception as e:
        logger.error(f"❌ 获取报告列表过程中发生错误: {str(e)}")
        return []

def download_report(session, host, report_id, output_dir):
    """下载指定ID的报告"""
    download_url = f"{host}/api/download-report/{report_id}"
    logger.info(f"📥 开始下载报告 {report_id} 从 {download_url}")
    
    start_time = time.time()
    try:
        response = session.get(download_url, stream=True, timeout=60)
        
        if response.status_code == 200:
            # 从响应头获取文件名
            content_disposition = response.headers.get('Content-Disposition', '')
            if 'filename=' in content_disposition:
                # 提取文件名，处理可能的引号和其他参数
                try:
                    # 简单处理：查找filename=后面的内容，直到遇到分号或结束
                    parts = content_disposition.split('filename=')
                    if len(parts) > 1:
                        # 提取第一个filename=后面的内容，直到遇到分号或结束
                        filename_part = parts[1].split(';')[0].strip()
                        # 移除引号
                        if filename_part.startswith('"') and filename_part.endswith('"'):
                            filename = filename_part[1:-1]
                        else:
                            filename = filename_part
                except Exception as e:
                    logger.warning(f"⚠️  解析文件名时出错: {e}，使用默认命名")
                    filename = f"report_{report_id}.docx"
            else:
                # 如果没有找到文件名，使用默认命名
                filename = f"report_{report_id}.docx"
            
            # 构建完整的文件保存路径
            save_path = os.path.join(output_dir, filename)
            
            # 保存文件
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            # 检查文件大小
            file_size = os.path.getsize(save_path)
            elapsed_time = time.time() - start_time
            
            logger.info(f"✅ 报告下载成功: {filename}")
            logger.info(f"📊 文件大小: {file_size} 字节, 下载耗时: {elapsed_time:.2f} 秒")
            
            # 检查文件格式（通过扩展名判断）
            file_ext = os.path.splitext(filename)[1].lower()
            logger.info(f"📄 文件格式: {file_ext}")
            
            return True, save_path, file_ext
        else:
            logger.error(f"❌ 报告下载失败: HTTP {response.status_code}")
            try:
                error_info = response.json()
                logger.error(f"错误信息: {error_info}")
            except:
                logger.error(f"响应内容: {response.text[:500]}...")
            return False, None, None
    except requests.exceptions.Timeout:
        logger.error("❌ 下载超时，请检查网络连接")
        return False, None, None
    except Exception as e:
        logger.error(f"❌ 下载过程中发生错误: {str(e)}")
        return False, None, None

def main():
    """主函数"""
    args = parse_arguments()
    ensure_output_dir(args.output_dir)
    
    # 创建会话对象
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    # 登录应用
    if not login_to_app(session, args.host, args.username, args.password):
        logger.error("❌ 登录失败，程序退出")
        return 1
    
    # 如果指定了列出报告
    if args.list_reports:
        reports = get_reports_list(session, args.host)
        if reports:
            print("\n📋 可用的候选人报告:")
            print("-" * 80)
            print(f"{'ID':<6} {'姓名':<15} {'岗位':<20} {'得分':<8} {'筛选结果':<10} {'创建时间':<20}")
            print("-" * 80)
            for report in reports:
                print(f"{report.get('id', 'N/A'):<6} {report.get('candidate_name', '未知'):<15} "
                      f"{report.get('target_position', '未知'):<20} {report.get('score', 'N/A'):<8} "
                      f"{report.get('screening_result', '未知'):<10} {str(report.get('created_at', '未知'))[:19]:<20}")
            print("-" * 80)
            print(f"总共: {len(reports)} 个报告")
        return 0
    
    # 如果指定了报告ID，下载报告
    if args.report_id:
        success, save_path, file_ext = download_report(session, args.host, args.report_id, args.output_dir)
        
        if success:
            logger.info(f"🎉 测试成功完成！")
            logger.info(f"📝 关键发现:")
            logger.info(f"   - 报告ID: {args.report_id}")
            logger.info(f"   - 保存路径: {save_path}")
            logger.info(f"   - 文件格式: {file_ext}")
            
            # 分析使用的是哪种转换方式（通过文件格式判断）
            if file_ext == '.docx':
                logger.info(f"✅ 成功使用python-docx或pandoc生成了DOCX格式报告")
            elif file_ext == '.md':
                logger.warning(f"⚠️  所有DOCX转换方式失败，返回了Markdown格式")
            
            return 0
        else:
            logger.error("❌ 测试失败")
            return 1
    else:
        logger.error("❌ 请指定要下载的报告ID或使用 --list-reports 查看所有报告")
        return 1

if __name__ == "__main__":
    sys.exit(main())