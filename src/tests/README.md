# 自动化测试指南

## 测试框架

本项目使用以下测试框架和工具：
- [pytest](https://docs.pytest.org/) - 主要测试框架
- [pytest-flask](https://pytest-flask.readthedocs.io/) - Flask应用测试扩展
- [pytest-cov](https://pytest-cov.readthedocs.io/) - 测试覆盖率分析工具
- [requests-mock](https://requests-mock.readthedocs.io/) - HTTP请求模拟工具

## 安装测试依赖

```bash
pip install -r requirements.txt
```

## 运行测试

### 运行所有测试

```bash
pytest
```

### 运行特定测试文件

```bash
pytest tests/test_app.py
pytest tests/test_dify_client.py
pytest tests/test_database.py
```

### 运行单个测试函数

```bash
pytest tests/test_app.py::test_login_page -v
```

### 生成测试覆盖率报告

```bash
pytest --cov=.
```

生成HTML格式的覆盖率报告：

```bash
pytest --cov=. --cov-report=html
```

然后在浏览器中打开 `htmlcov/index.html` 查看详细报告。

## 测试文件说明

- **test_app.py** - 测试Flask应用的路由、视图函数和业务逻辑
- **test_dify_client.py** - 测试Dify API客户端的功能，模拟API调用
- **test_database.py** - 测试数据库操作功能，模拟数据库连接
- **conftest.py** - 测试配置文件，提供fixtures和测试环境设置

## 测试注意事项

1. 所有测试都是使用模拟对象进行的，不会实际连接到数据库或外部API
2. 测试中创建的临时文件会在测试结束后自动清理
3. 使用`@pytest.mark.slow`标记的测试可以使用`-k "not slow"`参数跳过
4. 使用`@pytest.mark.integration`标记的集成测试可能需要特殊设置