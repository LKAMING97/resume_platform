import sys
sys.path.append('/Users/dishinizaitaonvwu/Documents/GitHub/resume_analyse/src')

from database import Database

def query_candidate_filename(candidate_id):
    """查询指定候选人的文件名"""
    db = Database()
    try:
        with db.get_conn() as conn:
            with conn.cursor() as cursor:
                # 查询reports表
                cursor.execute('SELECT filename FROM reports WHERE id = %s', (candidate_id,))
                result = cursor.fetchone()
                if result:
                    print(f"Reports表中的文件名: {result['filename']}")
                else:
                    print("在reports表中未找到该候选人")
                    
                # 也查询resume_path或resume_file字段
                cursor.execute('SELECT resume_path, resume_file, filename FROM reports WHERE id = %s', (candidate_id,))
                result = cursor.fetchone()
                if result:
                    print(f"完整信息: {result}")
    except Exception as e:
        print(f"查询出错: {str(e)}")

if __name__ == '__main__':
    candidate_id = 72
    print(f"查询候选人ID: {candidate_id}")
    query_candidate_filename(candidate_id)