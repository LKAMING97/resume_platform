# 简历智能分析平台

一个基于Flask和Dify智能体的简历批量分析系统，帮助企业HR快速筛选和评估候选人，提高招聘效率。

## 项目结构更新说明

已整合静态文件目录，统一使用根目录下的`static/`文件夹作为静态资源存储位置。

## 文件命名规则更新

✅ **已更新简历文件保存命名规则**：
- 不再使用`task_id`前缀作为文件名的一部分
- 直接使用用户上传的原始文件名保存
- 当遇到重复文件名时，自动添加中文括号序号后缀，格式为：`文件名（数字）.扩展名`
- 所有相关功能已更新，包括文件保存、结果处理和数据库记录

## 功能特点

- 📝 **JD输入与简历上传**：支持标准职位描述和特殊要求输入，批量上传多份简历（PDF、DOC、DOCX等格式）
- 🧠 **智能分析匹配**：调用Dify智能体对简历进行深度分析，基于职位要求计算匹配度得分并提供详细分析
- ⏱️ **实时进度显示**：任务处理过程中实时显示进度条和状态信息，让用户清晰了解分析进度
- 📊 **结构化结果展示**：以表格形式清晰展示候选人信息、匹配分数、关键技能和经验年限等结构化数据
- 📑 **详细报告生成**：为每位候选人生成包含优势、劣势、关键技能匹配度等维度的详细分析报告
- 👥 **候选人管理**：支持候选人信息查询、筛选、删除和报告查看等完整管理功能
- 📁 **多格式支持**：兼容PDF、Word(DOC/DOCX)等主流文档格式，自动识别并处理不同格式文件
- 🔄 **批量处理**：支持批量简历分析，可同时处理多个候选人的简历文件
- 💾 **数据持久化**：所有分析结果自动保存到MySQL数据库，支持历史数据查询和管理

## 功能边界与限制条件

### 功能边界

1. **核心功能**
   - 简历批量分析和评分
   - 候选人信息结构化提取
   - 报告生成和下载
   - 基础用户管理（管理员功能）

2. **非核心功能**
   - 用户认证系统（基础实现）
   - 历史数据分析
   - 复杂的权限管理
   - 高级报表功能

### 限制条件

1. **技术限制**
   - 单次最多支持50份简历进行批量分析
   - 单文件大小限制为16MB
   - 依赖外部Dify服务进行AI分析
   - 需要本地安装MySQL 5.7+ 或 MariaDB 10.1+ 数据库和pandoc工具

2. **性能限制**
   - 分析速度受限于Dify服务响应时间
   - 大量并发用户可能影响系统响应
   - 文件处理和转换需要一定时间

3. **环境限制**
   - 需要稳定的网络连接访问Dify服务
   - 仅支持在类Unix系统（Linux/macOS）上运行
   - 需要Python 3.7+环境
   - 数据库支持：MySQL 5.7+ 或 MariaDB 10.1+

4. **安全限制**
   - 敏感信息通过环境变量配置
   - 文件上传有类型和大小限制
   - 无复杂的身份验证和授权机制

## 技术栈

- **后端**：Flask 3.0 + MySQL/MariaDB + pymysql
- **前端**：HTML5 + CSS3 + JavaScript + Bootstrap 5
- **AI服务**：Dify Workflow API
- **文档处理**：python-docx, PyPDF2, pypandoc
- **环境管理**：python-dotenv

## 技术实现详解

### 后端架构

本系统采用Flask作为后端框架，通过模块化设计实现了清晰的架构分层：

1. **主应用模块 (app.py)**
   - Flask应用初始化和配置管理
   - 路由定义和API端点实现
   - 用户认证和会话管理
   - 异步任务处理和进度跟踪
   - 文件上传和报告生成

2.3. **数据库层 (database.py)**
   - 基于pymysql的MySQL/MariaDB连接管理
   - 双向兼容设计，支持MySQL和MariaDB 10.1+
   - 使用上下文管理器确保连接正确关闭
   - 事务处理和异常回滚机制
   - 表结构定义和数据访问接口
   - 字段自动迁移和索引优化
   - 注意：评分规则不再单独存储在rules和rule_details表中，而是保存在tasks表的scoring_rules字段中 **AI服务集成 (dify_client.py)**
   - Dify Workflow API客户端封装
   - 文件上传和分析工作流调用
   - 指数退避重试机制
   - 详细的日志记录和错误处理

### 前端实现

1. **响应式设计**
   - 使用Bootstrap 5实现移动端适配
   - 自定义CSS样式优化用户体验
   - 卡片式布局和现代化界面设计

2. **交互功能**
   - AJAX异步请求实现无刷新操作
   - 实时进度显示和状态更新
   - 动态模态框和表单验证
   - 文件上传状态反馈

### 数据处理流程

1. **任务创建**
   - 用户输入JD和特殊要求
   - 系统调用Dify生成评分标准
   - 创建任务记录并初始化报告条目

2. **简历分析**
   - 批量处理上传的简历文件
   - 多线程并发调用AI分析服务
   - 实时更新任务进度和状态

3. **结果展示**
   - 结构化数据存储和查询
   - 表格形式展示候选人信息
   - 详细报告页面和评审功能

### 安全机制

### 文件安全
- 上传的简历文件存储在项目的`static/uploads/`目录下
- 系统对上传文件进行类型检查，仅允许PDF、DOC、DOCX等常见文档格式
- 文件大小限制为10MB，防止恶意文件上传攻击
- **文件命名规则**：直接使用原始文件名，仅在文件名重复时在末尾添加序号（如"文件名（1）.pdf"），不再添加task_id前缀，提高文件可读性和可识别性

### 数据安全
   - 环境变量管理敏感配置
   - 数据库连接池和事务管理
   - 用户密码加密存储

3. **API安全**
   - Dify API密钥保护
   - 请求重试和错误处理
   - 详细的日志记录用于审计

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

## 数据库迁移

系统在版本更新中引入了新的评分规则存储机制，需要进行数据库迁移以创建必要的表结构。

### 迁移步骤

1. **检查数据库结构**
   ```bash
   python src/tools/check_db_structure.py
   ```

2. **执行数据库迁移**
   ```bash
   python src/tools/db_migration.py
   ```

### 迁移工具说明

- **check_db_structure.py**: 检查当前数据库结构，确认是否需要迁移
- **db_migration.py**: 创建新的规则表结构并迁移现有数据
- **rule_migrator.py**: 用于将rules目录中的规则文件迁移到数据库

### 新表结构说明

- **rules表**: 存储评分规则基本信息
  - id: 规则ID
  - task_id: 关联的任务ID
  - total_score: 总分
  - passing_score: 合格线
  - created_at/updated_at: 时间戳

- **rule_details表**: 存储详细评分维度
  - id: 详情ID
  - rule_id: 关联的规则ID
  - dimension: 评分维度名称
  - weight: 权重分值
  - description: 维度描述
  - evaluation_criteria: 评估标准

> **注意**: 迁移过程保持向后兼容性，原有功能不受影响

## 规则文件导入功能

系统提供了专门的脚本用于将`rules`目录下的评分规则文件导入到数据库中，支持批量导入和单文件导入两种模式。导入的规则会自动关联到对应的任务记录。

### 使用方法

#### 批量导入（默认）

将`rules`目录下所有规则文件导入到数据库：

```bash
cd src/tools
python import_rules.py --user root --password Admin123 --database resume_db
```

#### 单文件导入

指定单个规则文件进行导入：

```bash
cd src/tools
python import_rules.py --file /path/to/rule_file.txt --user root --password Admin123 --database resume_db
```

#### 覆盖模式

使用`--overwrite`参数可以覆盖已存在的规则：

```bash
cd src/tools
python import_rules.py --overwrite --user root --password Admin123 --database resume_db
```

### 参数说明

- `--host`: 数据库主机地址（默认：localhost）
- `--user`: 数据库用户名（默认：root）
- `--password`: 数据库密码（默认：Admin123）
- `--database`: 数据库名称（默认：resume_db）
- `--file`: 单个规则文件路径（可选，不指定则批量导入）
- `--overwrite`: 是否覆盖已存在的规则（可选）

### 规则文件格式

规则文件为TXT格式，包含以下结构：

1. 标题行（通常为岗位名称）
2. 生成时间信息
3. 岗位JD信息
4. 评分规则部分，包括：
   - 标准概述（总分、合格线等）
   - 评分维度与权重分配
   - 详细评分细则（硬性条件和软性评分维度）

### 导入流程

1. 脚本自动解析规则文件，提取关键信息
2. **自动处理任务关联**：
   - 从tasks表查询与规则匹配的任务
   - 如果不存在匹配任务，则创建新任务记录
   - 确保rules表的task_id正确关联tasks表的id
3. 将规则导入到数据库中
4. 记录详细日志，支持错误跟踪

### 数据库关联说明

rules表与tasks表通过外键关系进行关联：
- rules.task_id 关联到 tasks.id
- 支持级联删除，当任务被删除时，相关规则也会被自动删除
- 优化查询性能，建立了索引支持快速查找

### 注意事项

- 确保数据库连接信息正确
- 规则文件需要符合预期格式
- 导入前建议备份数据库
- 详细导入日志会保存在当前目录
- 系统会自动处理任务关联，无需手动指定task_id
MAX_CONTENT_LENGTH=16777216  # 16MB
```

#### 4. 运行应用

```bash
python app.py
```

#### 5. 访问应用

打开浏览器访问：`http://localhost:5004`

## 项目结构

```
├── README.md           # 项目说明文档
├── requirements.txt    # 依赖包列表
├── start.sh            # 启动脚本
├── build.sh            # 构建脚本
├── .env.example        # 环境变量示例
├── .gitignore          # Git忽略文件
├── config/             # 配置目录
│   └── .env.example    # 配置示例
├── rules/              # 规则文件目录
├── logs/               # 日志目录
├── static/             # 静态资源
│   ├── css/
│   │   └── style.css   # 自定义样式
│   └── uploads/        # 上传文件目录
├── templates/          # HTML模板
│   ├── candidates.html # 候选人列表模板
│   ├── index.html      # 首页模板
│   ├── login.html      # 登录页模板
│   ├── result.html     # 结果页面模板
│   └── users.html      # 用户管理模板
└── src/                # 源代码目录
    ├── app.py          # Flask主应用
    ├── database.py     # 数据库操作模块
    ├── dify_client.py  # Dify客户端
    ├── __init__.py     # 包初始化文件
    ├── models/         # 数据模型目录（未来MVC架构）
    │   └── __init__.py
    ├── routes/         # 路由目录（未来MVC架构）
    │   └── __init__.py
    ├── services/       # 业务服务目录（未来MVC架构）
    │   └── __init__.py
    └── tests/          # 测试文件
        ├── README.md   # 测试说明文档
        ├── __init__.py # 测试包初始化
        ├── conftest.py # 测试配置
        ├── test_app.py # 应用测试
        ├── test_database.py # 数据库测试
        └── test_dify_client.py # Dify客户端测试
```

### 模块详细说明

1. **src/app.py** - 主应用文件
   - Flask应用初始化和配置
   - 路由定义（首页、上传、报告等）
   - 用户认证和会话管理
   - 异步任务处理和API接口

2. **src/database.py** - 数据库模块
   - MySQL连接管理
   - 任务和报告数据操作
   - 候选人信息查询和管理
   - 数据库表结构定义

3. **src/dify_client.py** - Dify客户端
   - Dify API调用封装
   - 评分标准生成
   - 简历分析工作流调用
   - 错误处理和重试机制

4. **templates/** - 前端模板
   - candidates.html: 候选人列表页面
   - index.html: 任务创建和文件上传页面
   - login.html: 用户登录页面
   - result.html: 分析结果展示页面
   - users.html: 用户管理页面

5. **static/** - 静态资源
   - css/: 自定义样式文件
   - uploads/: 上传文件存储目录

6. **rules/** - 规则文件目录
   - 存储系统使用的评分和分析规则

7. **logs/** - 日志目录
   - 应用运行时产生的日志文件

8. **config/** - 配置目录
   - 环境变量和系统配置文件

9. **src/tests/** - 测试文件
   - README.md: 测试框架说明文档
   - __init__.py: 测试包初始化文件
   - conftest.py: pytest配置和fixtures
   - test_app.py: Flask应用功能测试
   - test_database.py: 数据库操作测试
   - test_dify_client.py: Dify客户端测试

## 使用流程

### 基本使用流程

1. **环境准备**
   - 确保已安装Python 3.7+、MySQL和pandoc
   - 配置环境变量文件(.env)
   - 安装项目依赖(pip install -r requirements.txt)

2. **启动系统**
   - 运行启动脚本: `./start.sh`
   - 或手动启动: `python app.py`
   - 访问系统地址: http://localhost:5004

3. **创建分析任务**
   - 在首页输入职位描述(JD)
   - 添加特殊要求(可选)
   - 点击"生成评分标准"按钮

4. **上传简历文件**
   - 点击"选择文件"按钮选择简历
   - 支持多选，可同时选择多个文件
   - 支持PDF、DOC、DOCX格式
   - 点击"上传并分析"开始处理

5. **监控分析进度**
   - 查看进度条了解整体处理进度
   - 查看具体文件的处理状态
   - 等待所有文件分析完成

6. **查看分析结果**
   - 点击"查看报告"进入结果页面
   - 按匹配度排序查看候选人
   - 点击候选人查看详细报告
   - 可进行通过/不通过评审操作

7. **管理候选人**
   - 使用筛选功能查找特定候选人
   - 删除不需要的候选人记录
   - 导出报告或下载原始文件

### 高级功能使用

1. **批量操作**
   - 可一次上传最多50份简历
   - 系统自动并发处理提高效率
   - 实时显示每份简历的处理状态

2. **报告评审**
   - 在报告详情页可进行评审操作
   - 标记候选人通过/不通过初筛
   - 添加评审备注和建议
   - 评审状态会自动同步到候选人列表

3. **数据导出**
   - 支持导出候选人列表为CSV格式
   - 可单独下载每位候选人的详细报告（DOCX格式）
   - 报告包含完整的分析结果和建议
   - **双重转换机制**：系统采用pandoc作为主要转换工具，同时内置python-docx作为备选方案，确保在pandoc不可用时仍能正常生成DOCX报告
   - **智能降级**：当pandoc转换失败时，系统会自动切换到python-docx进行备选转换，提高功能可用性

## 注意事项

### 项目目录说明

### 核心目录结构
- **src/**: 主源代码目录
- **static/**: 静态资源文件（CSS、JavaScript等）
- **templates/**: HTML模板文件
- **logs/**: 系统日志目录，包含：
  - `app.log`: 应用主日志文件，记录系统运行状态、错误和警告
  - `api_request_debug_*.json`: Dify API请求调试日志文件
- **uploads/**: 临时上传文件目录

## 环境配置注意事项

1. **依赖安装**
   - 确保系统已安装MySQL数据库服务
   - 需要安装pandoc工具以支持文档格式转换
   - 建议使用虚拟环境隔离项目依赖

2. **环境变量配置**
   - 复制`.env.example`为`.env`并按实际配置修改
   - 确保MySQL连接信息正确
   - 设置正确的Dify API密钥

### 使用过程注意事项

1. **文件上传限制**
   - 单个文件大小不能超过16MB
   - 支持PDF、DOC、DOCX格式文件
   - 不支持加密或受保护的文件

2. **网络和性能**
   - 确保网络连接稳定以访问Dify服务
   - 分析速度取决于网络状况和文件大小
   - 大量文件处理时请耐心等待

3. **错误处理**
   - 如遇分析失败，可在报告页面查看错误信息
   - 检查项目根目录下的日志文件(`logs/app.log`)定位问题
   - 部分错误支持重新分析功能

4. **数据安全**
   - 上传的简历文件仅用于分析，不会存储在服务器
   - 敏感信息通过环境变量配置，避免硬编码
   - 建议定期备份数据库重要数据

### 常见问题处理

1. **启动失败**
   - 检查MySQL服务是否正常运行
   - 确认环境变量配置是否正确
   - 查看启动日志定位具体错误

2. **分析失败**
   - 检查Dify服务是否可访问
   - 确认API密钥是否正确配置
   - 查看详细错误信息进行针对性处理

3. **性能问题**
   - 大量文件处理时建议分批进行
   - 确保系统有足够的内存和磁盘空间
   - 避免在网络不稳定的环境下使用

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

