# 简历智能分析平台

一个基于Flask和Dify智能体的简历批量分析系统，帮助企业HR快速筛选和评估候选人，提高招聘效率。

## 功能特点

- 📝 **JD输入与简历上传**：支持标准职位描述和特殊要求输入，批量上传多份简历
- 🧠 **智能分析匹配**：调用Dify智能体对简历进行深度分析，计算匹配度得分
- ⏱️ **实时进度显示**：任务处理过程中实时显示进度，让用户了解分析状态
- 📊 **结构化结果展示**：以表格形式清晰展示候选人信息、匹配分数和详细分析
- 📑 **详细报告生成**：为每位候选人生成包含优势、劣势等维度的详细分析报告
- 👥 **候选人管理**：支持候选人信息查询、删除和报告查看等管理功能
- 📁 **多格式支持**：兼容PDF、Word(DOC/DOCX)等主流文档格式

## 技术栈

- **后端**：Flask 3.0 + MySQL + pymysql
- **前端**：HTML5 + CSS3 + JavaScript + Bootstrap 5
- **AI服务**：Dify Workflow API
- **文档处理**：python-docx, PyPDF2, pypandoc
- **环境管理**：python-dotenv

## 快速开始

### 一键启动（推荐）

我们提供了便捷的启动脚本，自动处理环境检查、依赖安装和服务启动：

```bash
chmod +x start.sh  # 添加执行权限
./start.sh         # 运行启动脚本
```

### 手动安装步骤

#### 1. 环境准备

```bash
# 安装MySQL（如果还没安装）
# macOS: brew install mysql
# Ubuntu: sudo apt-get install mysql-server
# Windows: 下载MySQL安装包

# 安装pandoc（文档转换工具）
# macOS: brew install pandoc
# Ubuntu: sudo apt-get install pandoc

# 创建数据库
mysql -u root -p
CREATE DATABASE resume_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

#### 2. 安装依赖

```bash
pip install -r requirements.txt
```

#### 3. 配置环境变量

创建 `.env` 文件（参考 `.env.example`）：

```bash
# 数据库配置
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=resume_db

# Dify API配置
DIFY_BASE_URL=http://192.168.177.44:4900
DIFY_API_KEY_SCORING=app-KmtRmWSefSi9Oo8RORaQooH7
DIFY_API_KEY_ANALYSIS=app-1vs3lSDsGmont0Mu6KBn5MWn

# Flask配置
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your_secret_key_here

# 文件上传配置
UPLOAD_FOLDER=static/uploads
MAX_CONTENT_LENGTH=16777216  # 16MB
```

#### 4. 运行应用

```bash
python app.py
```

#### 5. 访问应用

打开浏览器访问：`http://localhost:5000`

## 项目结构

```
简历智能分析平台/
├── app.py                 # Flask主程序
├── start.sh               # 启动脚本
├── requirements.txt       # Python依赖列表
├── .env.example           # 环境变量示例
├── logs/                  # 日志目录
├── templates/             # HTML模板
│   ├── index.html         # 上传页面
│   ├── result.html        # 结果页面
│   └── candidates.html    # 候选人列表页面
└── static/                # 静态文件
    ├── css/               # CSS样式
    │   └── style.css
    └── uploads/           # 上传文件存储
```

## 使用流程

1. **输入岗位要求** - 在首页填写标准职位描述(JD)和特殊要求
2. **上传简历** - 选择并上传多份简历文件（支持PDF/DOC/DOCX格式）
3. **开始分析** - 点击"分析"按钮，系统将调用Dify智能体进行分析
4. **查看进度** - 系统自动跳转到结果页面，显示实时分析进度
5. **查看结果** - 分析完成后，可在结果页面查看候选人列表和详细分析
6. **管理候选人** - 在候选人列表页面可进行搜索、删除等管理操作

## 注意事项

- 单次最多支持50份简历进行批量分析
- 单文件大小限制为16MB（可在.env中调整）
- 分析过程可能需要一定时间，请耐心等待
- 确保Dify服务正常运行且网络可达
- 分析完成后，建议下载报告以便保存和分享

## 开发说明

### 设计理念

本项目采用简化架构设计，主要考虑：

- **学习友好**：使用原生SQL操作数据库，便于理解数据库原理
- **快速开发**：Flask后台线程处理任务，无需复杂的消息队列
- **轻量级**：前端使用原生HTML/JS，无需额外的前端框架依赖
- **可扩展性**：模块化设计，便于后续功能扩展和维护

### 优化亮点

- **错误处理增强**：完善的异常捕获和用户友好的错误提示
- **日志记录**：详细的操作日志，便于问题排查和系统监控
- **文件管理**：安全的文件上传验证和临时文件清理机制
- **用户体验**：优化的界面设计和交互流程，提供更好的使用体验
- **自动化脚本**：智能化的启动脚本，简化部署和运行过程

## 常见问题

### 1. Pandoc相关错误

- **问题**：提示"pandoc command not found"
- **解决**：安装pandoc命令行工具
  ```bash
  # macOS
  brew install pandoc
  # Ubuntu
  sudo apt-get install pandoc
  ```

### 2. 数据库连接失败

- **问题**：无法连接到MySQL数据库
- **解决**：
  - 检查MySQL服务是否运行：`service mysql status`或`brew services list`
  - 确认.env文件中的数据库配置是否正确
  - 验证数据库用户权限

### 3. 文件上传限制

- **问题**：无法上传大文件
- **解决**：修改.env文件中的`MAX_CONTENT_LENGTH`参数

### 4. 分析任务失败

- **问题**：简历分析任务失败
- **解决**：
  - 检查Dify服务是否正常运行
  - 查看logs/app.log获取详细错误信息

## 后续可扩展功能

- ✅ **候选人列表管理**（已实现）
- ✅ **报告下载功能**（已实现）
- ⬜ **历史数据分析**
- ⬜ **用户认证系统**
- ⬜ **任务队列优化**
- ⬜ **多格式报告导出**
- ⬜ **数据分析看板**

## 许可证

MIT License

## 贡献指南

欢迎提交Issue和Pull Request！对于代码贡献，请确保：

1. 遵循现有代码风格
2. 添加必要的注释
3. 测试新功能的正常运行
4. 更新相关文档

## 致谢

感谢所有为项目做出贡献的开发者和用户！

