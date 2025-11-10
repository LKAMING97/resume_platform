-- 更新数据库表结构，添加HR评审、上级评审和流程状态相关字段

-- 添加hr_review字段
SET @column_exists := (SELECT COUNT(*) FROM information_schema.columns 
                       WHERE table_schema = 'resume_db' 
                       AND table_name = 'reports' 
                       AND column_name = 'hr_review');

SET @alter_sql := IF(@column_exists = 0, 
                     'ALTER TABLE reports ADD COLUMN hr_review VARCHAR(20) DEFAULT "待定";', 
                     'SELECT "hr_review column already exists" AS status;');

PREPARE stmt FROM @alter_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加hr_comment字段
SET @column_exists := (SELECT COUNT(*) FROM information_schema.columns 
                       WHERE table_schema = 'resume_db' 
                       AND table_name = 'reports' 
                       AND column_name = 'hr_comment');

SET @alter_sql := IF(@column_exists = 0, 
                     'ALTER TABLE reports ADD COLUMN hr_comment TEXT;', 
                     'SELECT "hr_comment column already exists" AS status;');

PREPARE stmt FROM @alter_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加manager_review字段
SET @column_exists := (SELECT COUNT(*) FROM information_schema.columns 
                       WHERE table_schema = 'resume_db' 
                       AND table_name = 'reports' 
                       AND column_name = 'manager_review');

SET @alter_sql := IF(@column_exists = 0, 
                     'ALTER TABLE reports ADD COLUMN manager_review VARCHAR(20) DEFAULT "待定";', 
                     'SELECT "manager_review column already exists" AS status;');

PREPARE stmt FROM @alter_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加manager_comment字段
SET @column_exists := (SELECT COUNT(*) FROM information_schema.columns 
                       WHERE table_schema = 'resume_db' 
                       AND table_name = 'reports' 
                       AND column_name = 'manager_comment');

SET @alter_sql := IF(@column_exists = 0, 
                     'ALTER TABLE reports ADD COLUMN manager_comment TEXT;', 
                     'SELECT "manager_comment column already exists" AS status;');

PREPARE stmt FROM @alter_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加process_status字段
SET @column_exists := (SELECT COUNT(*) FROM information_schema.columns 
                       WHERE table_schema = 'resume_db' 
                       AND table_name = 'reports' 
                       AND column_name = 'process_status');

SET @alter_sql := IF(@column_exists = 0, 
                     'ALTER TABLE reports ADD COLUMN process_status VARCHAR(20) DEFAULT "HR筛选";', 
                     'SELECT "process_status column already exists" AS status;');

PREPARE stmt FROM @alter_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 为新字段创建索引以提高查询效率
SET @index_exists := (SELECT COUNT(*) FROM information_schema.statistics 
                      WHERE table_schema = 'resume_db' 
                      AND table_name = 'reports' 
                      AND index_name = 'idx_reports_hr_review');

SET @create_index_sql := IF(@index_exists = 0, 
                           'CREATE INDEX idx_reports_hr_review ON reports(hr_review);', 
                           'SELECT "Index already exists" AS status;');

PREPARE stmt FROM @create_index_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @index_exists := (SELECT COUNT(*) FROM information_schema.statistics 
                      WHERE table_schema = 'resume_db' 
                      AND table_name = 'reports' 
                      AND index_name = 'idx_reports_manager_review');

SET @create_index_sql := IF(@index_exists = 0, 
                           'CREATE INDEX idx_reports_manager_review ON reports(manager_review);', 
                           'SELECT "Index already exists" AS status;');

PREPARE stmt FROM @create_index_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @index_exists := (SELECT COUNT(*) FROM information_schema.statistics 
                      WHERE table_schema = 'resume_db' 
                      AND table_name = 'reports' 
                      AND index_name = 'idx_reports_process_status');

SET @create_index_sql := IF(@index_exists = 0, 
                           'CREATE INDEX idx_reports_process_status ON reports(process_status);', 
                           'SELECT "Index already exists" AS status;');

PREPARE stmt FROM @create_index_sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT 'Database update completed successfully!' AS message;