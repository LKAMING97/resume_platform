import pymysql
import json
import os
import logging
from pymysql.cursors import DictCursor
from contextlib import contextmanager

# 配置logger
logger = logging.getLogger(__name__)

class Database:
    def __init__(self, host=None, user=None, password=None, database=None):
        """初始化MySQL连接配置，从环境变量读取配置，如果没有则使用默认值"""
        self.config = {
            'host': host or os.getenv('DB_HOST', 'localhost'),
            'user': user or os.getenv('DB_USER', 'root'),
            'password': password or os.getenv('DB_PASSWORD', 'Admin123'),
            'database': database or os.getenv('DB_NAME', 'resume_db'),
            'charset': 'utf8mb4',
            'cursorclass': DictCursor  # 返回字典格式
        }
        # 创建一个连接池（这里使用简单实现，实际项目可考虑使用更完善的连接池库）
        self.init_db()
    
    @contextmanager
    def get_conn(self):
        """使用上下文管理器管理数据库连接
        
        这样可以自动处理连接的创建和关闭，即使发生异常也能正确关闭连接
        """
        conn = pymysql.connect(**self.config)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def init_db(self):
        """初始化数据库表结构"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                # 任务表
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS tasks (
                        id BIGINT PRIMARY KEY AUTO_INCREMENT,
                        standard_jd TEXT NOT NULL,
                        special_requirements TEXT,
                        scoring_rules TEXT,
                        status VARCHAR(20) DEFAULT 'pending',
                        progress VARCHAR(50),
                        total_files INT DEFAULT 0,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                ''')
                
                # 报告表
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS reports (
                        id BIGINT PRIMARY KEY AUTO_INCREMENT,
                        task_id BIGINT NOT NULL,
                        filename VARCHAR(255),
                        candidate_name VARCHAR(100),
                        target_position VARCHAR(100),
                        score DECIMAL(5,2),
                        screening_result VARCHAR(10),
                        hard_requirements_check TEXT,
                        core_advantages TEXT,
                        main_risks TEXT,
                        full_report TEXT,
                        result_json TEXT,  -- 使用TEXT类型替代JSON以支持MariaDB 10.1
                        supplementary_info TEXT,
                        hr_review VARCHAR(20) DEFAULT '待定',
                        hr_comment TEXT,
                        manager_review VARCHAR(20) DEFAULT '待定',
                        manager_comment TEXT,
                        process_status VARCHAR(20) DEFAULT 'HR筛选',
                        status VARCHAR(20) DEFAULT 'pending',
                        error_message TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
                        INDEX idx_task_id (task_id),
                        INDEX idx_status (status),
                        INDEX idx_reports_hr_review (hr_review),
                        INDEX idx_reports_manager_review (manager_review)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                ''')
                
                # 注意：评分规则不再单独存储在rules和rule_details表中，而是保存在tasks表的scoring_rules字段中
                
                # 如果表已存在，添加缺失的字段
                # 添加supplementary_info字段（如果不存在）
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN supplementary_info TEXT
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e):
                        pass
                    else:
                        raise
                
                # 添加评审相关字段（如果不存在）
                # 添加hr_review字段
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN hr_review VARCHAR(20) DEFAULT '待定'
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e):
                        pass
                    else:
                        raise
                
                # 添加hr_comment字段
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN hr_comment TEXT
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e):
                        pass
                    else:
                        raise
                
                # 添加manager_review字段
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN manager_review VARCHAR(20) DEFAULT '待定'
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e):
                        pass
                    else:
                        raise
                
                # 添加manager_comment字段
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN manager_comment TEXT
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e):
                        pass
                    else:
                        raise
                
                # 添加process_status字段
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN process_status VARCHAR(20) DEFAULT 'HR筛选'
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e):
                        pass
                    else:
                        raise
                
                # 添加reviewer_id字段（用于关联业务主管）
                try:
                    cursor.execute("""
                        ALTER TABLE reports
                        ADD COLUMN reviewer_id INT NULL,
                        ADD FOREIGN KEY (reviewer_id) REFERENCES users(id) ON DELETE SET NULL
                    """)
                except Exception as e:
                    # 如果字段已存在，忽略错误
                    if 'Duplicate column name' in str(e) or 'Duplicate key name' in str(e):
                        pass
                    else:
                        # 如果外键已存在，尝试只添加字段
                        try:
                            cursor.execute("""
                                ALTER TABLE reports
                                ADD COLUMN reviewer_id INT NULL
                            """)
                        except Exception as e2:
                            if 'Duplicate column name' in str(e2):
                                pass
                            else:
                                logger.warning(f"添加reviewer_id字段时发生错误: {e2}")
                        logger.warning(f"添加reviewer_id字段时发生错误（可能已存在）: {e}")
                
                # 如果表已存在且是JSON类型，修改为TEXT类型以支持MariaDB 10.1
                try:
                    # 检查result_json列的类型
                    cursor.execute("""
                        SELECT DATA_TYPE 
                        FROM information_schema.columns 
                        WHERE table_schema = DATABASE() 
                        AND table_name = 'reports' 
                        AND column_name = 'result_json'
                    """)
                    result = cursor.fetchone()
                    # 如果是JSON类型，修改为TEXT类型
                    if result and result['DATA_TYPE'] == 'json':
                        cursor.execute("""
                            ALTER TABLE reports
                            MODIFY COLUMN result_json TEXT
                        """)
                except Exception as e:
                    # 忽略错误
                    logger.warning(f"修改result_json字段类型时发生错误（可能已为TEXT类型）: {e}")
                
                # 为评审字段创建索引以提高查询效率
                try:
                    # 为hr_review创建索引 - 使用兼容语法
                    cursor.execute("""
                        SELECT COUNT(*) as index_exists 
                        FROM information_schema.statistics 
                        WHERE table_schema = DATABASE() 
                        AND table_name = 'reports' 
                        AND index_name = 'idx_reports_hr_review'
                    """)
                    result = cursor.fetchone()
                    if not result or result['index_exists'] == 0:
                        cursor.execute("""
                            CREATE INDEX idx_reports_hr_review 
                            ON reports(hr_review)
                        """)
                except Exception as e:
                    logger.warning(f"创建hr_review索引时发生错误: {e}")
                
                try:
                    # 为manager_review创建索引 - 使用兼容语法
                    cursor.execute("""
                        SELECT COUNT(*) as index_exists 
                        FROM information_schema.statistics 
                        WHERE table_schema = DATABASE() 
                        AND table_name = 'reports' 
                        AND index_name = 'idx_reports_manager_review'
                    """)
                    result = cursor.fetchone()
                    if not result or result['index_exists'] == 0:
                        cursor.execute("""
                            CREATE INDEX idx_reports_manager_review 
                            ON reports(manager_review)
                        """)
                except Exception as e:
                    logger.warning(f"创建manager_review索引时发生错误: {e}")
    
    def create_task(self, standard_jd, special_requirements, total_files):
        """创建任务"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO tasks (standard_jd, special_requirements, total_files)
                    VALUES (%s, %s, %s)
                ''', (standard_jd, special_requirements, total_files))
                return cursor.lastrowid
    
    def get_task(self, task_id):
        """获取任务"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM tasks WHERE id = %s', (task_id,))
                return cursor.fetchone()
    
    def update_task_status(self, task_id, status, progress):
        """更新任务状态"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    UPDATE tasks SET status = %s, progress = %s WHERE id = %s
                ''', (status, progress, task_id))
    
    def save_scoring_rules(self, task_id, scoring_rules):
        """保存评分标准（向后兼容）"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    UPDATE tasks SET scoring_rules = %s WHERE id = %s
                ''', (scoring_rules, task_id))
    
    # 注意：以下与rules和rule_details相关的方法已被移除，评分规则现在仅保存在tasks表的scoring_rules字段中
    
    def create_report(self, task_id, filename):
        """创建报告记录"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO reports (task_id, filename) VALUES (%s, %s)
                ''', (task_id, filename))
    
    def save_report_result(self, task_id, file_path, result):
        """保存分析结果"""
        # 现在直接使用原始文件名，不再添加task_id前缀
        # 所以直接获取文件名的basename即可
        full_filename = os.path.basename(file_path)
        original_filename = full_filename
        
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    UPDATE reports SET
                        candidate_name = %s,
                        target_position = %s,
                        score = %s,
                        screening_result = %s,
                        hard_requirements_check = %s,
                        core_advantages = %s,
                        main_risks = %s,
                        full_report = %s,
                        result_json = %s,
                        supplementary_info = %s,
                        status = 'completed'
                    WHERE task_id = %s AND filename = %s
                ''', (
                    result.get('candidate_name', ''),
                    result.get('target_position', ''),
                    result.get('comprehensive_score', 0),
                    result.get('screening_result', '否'),
                    result.get('hard_requirements_check', ''),
                    result.get('core_advantages', ''),
                    result.get('main_risks', ''),
                    result.get('full_report', ''),
                    json.dumps(result, ensure_ascii=False),
                    result.get('supplementary_info', ''),
                    task_id,
                    original_filename
                ))
    
    def mark_report_failed(self, task_id, file_path, error_msg):
        """标记报告失败"""
        # 现在直接使用原始文件名，不再添加task_id前缀
        # 所以直接获取文件名的basename即可
        full_filename = os.path.basename(file_path)
        original_filename = full_filename
        
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    UPDATE reports SET status = 'failed', error_message = %s
                    WHERE task_id = %s AND filename = %s
                ''', (error_msg, task_id, original_filename))
    
    def get_reports(self, task_id):
        """获取任务的所有报告"""
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM reports WHERE task_id = %s ORDER BY id', (task_id,))
                rows = cursor.fetchall()
        
        # 处理空值
        for row in rows:
            row['candidate_name'] = row.get('candidate_name') or '未提取'
            row['target_position'] = row.get('target_position') or '未提取'
            row['score'] = float(row.get('score', 0)) if row.get('score') else 0
            row['screening_result'] = row.get('screening_result') or '否'
            row['hard_requirements_check'] = row.get('hard_requirements_check', '')
            row['reviewer_name'] = row.get('reviewer_name') or None  # 业务主管名称
            # 处理新增的评审字段
            row['hr_review'] = row.get('hr_review') or '待定'
            row['hr_comment'] = row.get('hr_comment') or ''
            row['manager_review'] = row.get('manager_review') or '待定'
            row['manager_comment'] = row.get('manager_comment') or ''
            row['process_status'] = row.get('process_status') or 'HR筛选'
        return rows
    
    def get_all_candidates(self, position=None, screening_result=None, user=None):
        """获取所有候选人报告，支持按目标岗位和初筛结果筛选
        
        Args:
            position: 目标岗位筛选关键词
            screening_result: 初筛结果筛选（'是'或'否'）
            user: 当前登录用户对象，用于权限控制
            
        Returns:
            按分析时间倒序排序的候选人报告列表
        """
        # 构建查询SQL，连接users表获取业务主管名称
        query = '''
        SELECT r.*, t.standard_jd, u.username as reviewer_name 
        FROM reports r 
        LEFT JOIN tasks t ON r.task_id = t.id 
        LEFT JOIN users u ON r.reviewer_id = u.id 
        WHERE 1=1
        '''
        params = []
        
        # 如果是业务主管，只显示分配给自己的候选人
        if user and hasattr(user, 'role') and user.role == 'manager':
            query += ' AND r.reviewer_id = %s'
            params.append(user.id)
        
        # 添加筛选条件
        if position:
            query += ' AND r.target_position LIKE %s'
            params.append(f'%{position}%')
        
        if screening_result:
            query += ' AND r.screening_result = %s'
            params.append(screening_result)
        
        # 按分析时间倒序排序
        query += ' ORDER BY r.created_at DESC'
        
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()
        
        # 处理空值
        for row in rows:
            row['candidate_name'] = row.get('candidate_name') or '未提取'
            row['target_position'] = row.get('target_position') or '未提取'
            row['score'] = float(row.get('score', 0)) if row.get('score') else 0
            row['screening_result'] = row.get('screening_result') or '否'
            row['hard_requirements_check'] = row.get('hard_requirements_check', '')
        return rows
    
    def get_candidate_report(self, report_id):
        """根据报告ID获取单个候选人报告详情"""
        try:
            # 构建SQL查询，连接reports和tasks表
            sql = """
                SELECT 
                    r.id, r.candidate_name, r.target_position, r.score, 
                    r.screening_result, r.hard_requirements_check, 
                    r.core_advantages, r.main_risks, r.full_report,
                    r.created_at, t.standard_jd as jd_content,
                    r.hr_review, r.hr_comment,
                    r.manager_review, r.manager_comment,
                    r.process_status, r.filename  -- 添加filename字段，用于简历查看功能
                FROM reports r
                LEFT JOIN tasks t ON r.task_id = t.id
                WHERE r.id = %s
            """
            
            # 执行查询
            with self.get_conn() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (report_id,))
                    row = cursor.fetchone()
            
            # 如果没有找到报告，返回None
            if not row:
                return None
            
            # 处理空值，确保返回的数据规范
            report = {
                'id': row['id'],
                'candidate_name': row['candidate_name'] or '',
                'target_position': row['target_position'] or '',
                'score': float(row['score']) if row['score'] else 0.0,
                'screening_result': row['screening_result'] or '',
                'hard_requirements_check': row['hard_requirements_check'] or '',
                'core_advantages': row['core_advantages'] or '',
                'main_risks': row['main_risks'] or '',
                'full_report': row['full_report'] or '',
                'created_at': row['created_at'],
                'jd_content': row['jd_content'] or '',
                # 添加filename字段，用于简历查看功能
                'filename': row.get('filename') or '',
                # 添加评审相关字段
                'hr_review': row['hr_review'] or '待定',
                'hr_comment': row['hr_comment'] or '',
                'manager_review': row['manager_review'] or '待定',
                'manager_comment': row['manager_comment'] or '',
                'process_status': row['process_status'] or 'HR筛选'
            }
            
            return report
        except Exception as e:
            logger.error(f"获取候选人报告失败: {e}")
            return None
    
    def delete_candidate(self, candidate_id):
        """删除候选人信息
        
        这是一个便捷方法，实际上调用的是delete_candidate_report
        
        Args:
            candidate_id: 候选人ID（即报告ID）
            
        Returns:
            bool: 是否删除成功
        """
        # 直接调用已有的delete_candidate_report方法
        return self.delete_candidate_report(candidate_id)
    
    def update_candidate_review(self, report_id, review_data):
        """更新候选人评审信息
        
        Args:
            report_id: 报告ID
            review_data: 包含评审信息的字典，格式为:
                        {
                            'hr_review': '通过/不通过/待定',
                            'hr_comment': 'HR评注',
                            'manager_review': '通过/不通过/待定',
                            'manager_comment': '上级评注',
                            'process_status': 'HR筛选/上级评审/已完成',
                            'reviewer_id': 评审人ID
                        }
        
        Returns:
            bool: 是否更新成功
        """
        try:
            # 构建更新字段和参数
            update_fields = []
            params = []
            
            # 检查并添加各字段
            if 'hr_review' in review_data:
                update_fields.append('hr_review = %s')
                params.append(review_data['hr_review'])
                # 如果HR评审为通过，则自动更新流程状态为上级评审
                if review_data['hr_review'] == '通过':
                    update_fields.append('process_status = %s')
                    params.append('上级评审')
            
            if 'hr_comment' in review_data:
                update_fields.append('hr_comment = %s')
                params.append(review_data['hr_comment'])
            
            if 'manager_review' in review_data:
                update_fields.append('manager_review = %s')
                params.append(review_data['manager_review'])
                # 如果上级评审为通过或不通过，则自动更新流程状态为已完成
                if review_data['manager_review'] in ['通过', '不通过']:
                    update_fields.append('process_status = %s')
                    params.append('已完成')
            
            if 'manager_comment' in review_data:
                update_fields.append('manager_comment = %s')
                params.append(review_data['manager_comment'])
            
            if 'process_status' in review_data:
                update_fields.append('process_status = %s')
                params.append(review_data['process_status'])
                
            if 'reviewer_id' in review_data:
                update_fields.append('reviewer_id = %s')
                params.append(review_data['reviewer_id'])
            
            # 如果没有要更新的字段，直接返回True
            if not update_fields:
                return True
            
            # 添加报告ID到参数列表末尾
            params.append(report_id)
            
            # 构建SQL语句
            sql = f"UPDATE reports SET {', '.join(update_fields)} WHERE id = %s"
            
            # 执行更新
            with self.get_conn() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, params)
                    affected_rows = cursor.rowcount
            
            # 返回是否成功更新
            return affected_rows > 0
            
        except Exception as e:
            logger.error(f"更新候选人评审信息失败: {e}")
            return False
            
    def delete_candidate_report(self, report_id):
        """删除候选人报告"""
        try:
            with self.get_conn() as conn:
                with conn.cursor() as cursor:
                    # 执行删除操作
                    cursor.execute("DELETE FROM reports WHERE id = %s", (report_id,))
                    affected_rows = cursor.rowcount
            # 返回是否成功删除
            return affected_rows > 0
        except Exception as e:
            logger.error(f"删除候选人报告失败: {e}")
            return False
            
    def get_users_by_role(self, role):
        """根据角色获取用户列表
        
        Args:
            role: 用户角色
            
        Returns:
            符合指定角色的用户列表
        """
        try:
            query = "SELECT id, username, name FROM users WHERE role = %s"
            with self.get_conn() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(query, (role,))
                    return cursor.fetchall()
        except Exception as e:
            logger.error(f"获取角色为{role}的用户失败: {e}")
            return []

