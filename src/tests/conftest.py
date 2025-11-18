#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试配置文件，提供测试环境和fixtures"""
import os
import pytest
from flask import Flask
import tempfile
import shutil
from unittest.mock import patch, MagicMock

# 导入应用模块
from app import app as flask_app
from app import db as app_db
from dify_client import DifyClient

def pytest_configure(config):
    """配置pytest，添加自定义标记"""
    config.addinivalue_line("markers", "slow: 标记慢速测试")
    config.addinivalue_line("markers", "integration: 标记集成测试")

@pytest.fixture
def app():
    """创建测试应用实例"""
    # 创建临时目录用于测试上传文件
    temp_upload_dir = tempfile.mkdtemp()
    
    # 配置测试应用
    flask_app.config.update({
        'TESTING': True,
        'SECRET_KEY': 'test_secret_key',
        'UPLOAD_FOLDER': temp_upload_dir,
        'WTF_CSRF_ENABLED': False,  # 禁用CSRF保护以方便测试
    })
    
    # 创建测试客户端
    with flask_app.app_context():
        # 初始化测试数据库
        # 这里使用内存数据库进行测试
        yield flask_app
    
    # 清理临时上传目录
    shutil.rmtree(temp_upload_dir, ignore_errors=True)

@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()

@pytest.fixture
def runner(app):
    """创建CLI runner"""
    return app.test_cli_runner()

@pytest.fixture
def mock_db():
    """模拟数据库操作"""
    with patch('app.db') as mock:
        # 模拟数据库方法
        mock.create_task.return_value = 1
        mock.update_task_status.return_value = True
        mock.save_scoring_rules.return_value = True
        mock.create_report.return_value = True
        mock.mark_report_failed.return_value = True
        mock.update_candidate_report.return_value = True
        
        # 模拟获取连接
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.__enter__.return_value = mock_conn
        mock_cursor.__enter__.return_value = mock_cursor
        mock.get_conn.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        yield mock

@pytest.fixture
def mock_dify_client():
    """模拟Dify客户端"""
    with patch('app.dify') as mock:
        # 模拟评分标准生成
        mock.generate_scoring_rules.return_value = "评分标准测试内容"
        
        # 模拟简历分析
        mock.analyze_resume.return_value = {
            'candidate_name': '测试候选人',
            'target_position': '测试岗位',
            'score': 85.5,
            'screening_result': '通过',
            'hard_requirements_check': '所有硬性要求均满足',
            'core_advantages': '优势1\n优势2',
            'main_risks': '无明显风险',
            'full_report': '完整报告内容',
            'jd_content': '测试JD内容'
        }
        
        yield mock

@pytest.fixture
def sample_jd():
    """提供样本JD内容"""
    return "测试工程师岗位，要求3年以上工作经验，精通Python开发，熟悉Flask框架"

@pytest.fixture
def mock_file():
    """创建模拟文件对象"""
    file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
    file.write(b'Test PDF Content')
    file.close()
    
    yield file.name
    
    # 清理临时文件
    os.unlink(file.name)