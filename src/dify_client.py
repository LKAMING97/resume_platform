import requests
import json
import os
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 获取当前文件所在目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# 获取项目根目录
PROJECT_ROOT = os.path.dirname(BASE_DIR)

class DifyClient:
    def __init__(self):
        self.base_url = os.getenv('DIFY_BASE_URL', 'http://192.168.177.44:4900')
        self.api_key_scoring = os.getenv('DIFY_API_KEY_SCORING', 'app-KmtRmWSefSi9Oo8RORaQooH7')
        self.api_key_analysis = os.getenv('DIFY_API_KEY_ANALYSIS', 'app-1vs3lSDsGmont0Mu6KBn5MWn')
        # 创建带有重试机制的session
        self.session = self._create_session()
    
    def _create_session(self):
        """创建带有重试机制的requests会话"""
        session = requests.Session()
        retry = Retry(
            total=3,  # 总共重试3次
            backoff_factor=1,  # 重试间隔时间因子
            status_forcelist=[429, 500, 502, 503, 504],  # 这些状态码会触发重试
            allowed_methods=["POST", "GET"]  # 对这些HTTP方法进行重试
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session
    
    def generate_scoring_rules(self, job_description, special_requirements=None):
        """调用智能体A生成评分标准"""
        url = f"{self.base_url}/v1/workflows/run"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key_scoring}"
        }
        data = {
            "inputs": {
                "job_description": job_description,
                "special_requirements": special_requirements or ""
            },
            "response_mode": "blocking",
            "user": "hr_system"
        }
        
        max_retries = 3
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                response = self.session.post(url, headers=headers, json=data, timeout=120)
                response.raise_for_status()
                result = response.json()
                
                if result.get("data", {}).get("status") == "succeeded":
                    scoring_rules = result["data"]["outputs"]["output"]
                    return scoring_rules
                else:
                    error_msg = result.get("message") or result.get("data", {}).get("error") or "未知错误"
                    print(f"生成评分标准失败: {error_msg}")
                    # 特定错误类型不重试
                    if "参数错误" in error_msg or "格式错误" in error_msg:
                        return None
                    retry_count += 1
                    if retry_count <= max_retries:
                        wait_time = 2 ** retry_count  # 指数退避策略
                        print(f"重试生成评分标准，第 {retry_count}/{max_retries} 次，等待 {wait_time} 秒...")
                        time.sleep(wait_time)
                    else:
                        return None
            except requests.exceptions.RequestException as e:
                error_msg = f"请求异常: {str(e)}"
                print(f"生成评分标准异常: {error_msg}")
                retry_count += 1
                if retry_count <= max_retries:
                    wait_time = 2 ** retry_count
                    print(f"重试生成评分标准，第 {retry_count}/{max_retries} 次，等待 {wait_time} 秒...")
                    time.sleep(wait_time)
                else:
                    return None
            except json.JSONDecodeError:
                print(f"生成评分标准异常: 响应解析失败")
                return None
            except Exception as e:
                print(f"生成评分标准未知异常: {e}")
                import traceback
                traceback.print_exc()
                return None
        
        return None
    
    def analyze_resume(self, scoring_rules, file_path, supplementary_info=None):
        """调用智能体B分析简历"""
        headers = {
            "Authorization": f"Bearer {self.api_key_analysis}"
        }
        
        max_retries = 3
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                # 第一步：上传文件获取文件ID
                upload_url = f"{self.base_url}/v1/files/upload"
                
                # 根据文件扩展名确定MIME类型
                file_ext = os.path.splitext(file_path)[1].lower()
                mime_type_map = {
                    '.pdf': 'application/pdf',
                    '.doc': 'application/msword',
                    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                }
                mime_type = mime_type_map.get(file_ext, 'application/pdf')
                
                # 检查文件是否存在且可读
                if not os.path.exists(file_path):
                    print(f"文件不存在: {file_path}")
                    return None
                
                with open(file_path, 'rb') as f:
                    file = {
                        'file': (os.path.basename(file_path), f, mime_type)
                    }
                    data = {'user': 'hr_system'}
                    upload_response = self.session.post(upload_url, headers=headers, data=data, files=file, timeout=120)
                    upload_response.raise_for_status()
                    file_info = upload_response.json()
                    file_id = file_info.get('id')
                    
                    if not file_id:
                        print(f"文件上传失败: 未获取到文件ID")
                        return None
                    
                    print(f"文件上传成功，文件ID: {file_id}")
                
                # 第二步：使用文件对象格式调用workflow
                # 根据Dify API文档，文件变量需要使用InputFileObjectWorkflow格式
                workflow_url = f"{self.base_url}/v1/workflows/run"
                
                # 确定文件类型（PDF/DOC/DOCX都是document类型）
                file_type = "document"  # PDF/DOC/DOCX都是document类型
                
                # 构建文件对象（根据Dify API文档格式）
                file_object = {
                    "type": file_type,
                    "transfer_method": "local_file",
                    "upload_file_id": file_id
                }
                
                # 增强版补充信息处理与日志记录
                print(f"[Dify] 🔄 接收到的supplementary_info参数 - 类型: {type(supplementary_info).__name__}, 长度: {len(supplementary_info) if isinstance(supplementary_info, str) else 'N/A'}")
                print(f"[Dify] 🔄 接收到的supplementary_info内容: {supplementary_info[:100]}..." if isinstance(supplementary_info, str) and len(supplementary_info) > 100 else f"[Dify] 🔄 接收到的supplementary_info内容: {supplementary_info}")
                
                # 确保supplementary_info是字符串类型
                supplementary_info_str = str(supplementary_info) if supplementary_info is not None else ""
                print(f"[Dify] ✅ 处理后的supplementary_info - 类型: {type(supplementary_info_str).__name__}, 长度: {len(supplementary_info_str)}")
                
                # 构建请求数据，包含简历评分所需的字段
                inputs_data = {
                    "standard": scoring_rules,
                    "resume": file_object,
                    "supplementary_info": supplementary_info_str
                }
                
                # 构建完整的workflow_data，将user和response_mode放在顶层
                workflow_data = {
                    "inputs": inputs_data,
                    "user": "hr_system",
                    "response_mode": "blocking"
                }
                print(f"[Dify] 🔴 🔴 🔴 请求验证结束 🔴 🔴 🔴")
                
                # 将请求数据保存到本地文件，用于调试
                try:
                    # 确保项目根目录下的logs目录存在
                    logs_dir = os.path.join(PROJECT_ROOT, 'logs')
                    os.makedirs(logs_dir, exist_ok=True)
                    # 生成时间戳文件名
                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    log_file = os.path.join(logs_dir, f"api_request_debug_{timestamp}.json")
                    
                    # 创建调试数据结构
                    debug_data = {
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "request_url": workflow_url,
                        "headers": {k: v for k, v in headers.items() if k != 'Authorization'},  # 不保存敏感信息
                        "workflow_data": {
                            "inputs_keys": list(workflow_data['inputs'].keys()),
                            "has_supplementary_info": "supplementary_info" in workflow_data['inputs'],
                            "supplementary_info_content": workflow_data['inputs'].get('supplementary_info', '')[:200] + "..." if len(workflow_data['inputs'].get('supplementary_info', '')) > 200 else workflow_data['inputs'].get('supplementary_info', ''),
                            "supplementary_info_length": len(workflow_data['inputs'].get('supplementary_info', '')),
                            "standard_key_present": "standard" in workflow_data['inputs'],
                            "resume_key_present": "resume" in workflow_data['inputs']
                        }
                    }
                    
                    # 写入文件
                    with open(log_file, 'w', encoding='utf-8') as f:
                        json.dump(debug_data, f, ensure_ascii=False, indent=2)
                    print(f"[Dify] 📁 请求数据已保存到调试文件: {log_file}")
                except Exception as e:
                    print(f"[Dify] ❌ 保存调试文件失败: {str(e)}")
                
                # 序列化请求数据进行调试
                try:
                    serialized_data = json.dumps(workflow_data, ensure_ascii=False)
                    print(f"[Dify] 📋 Dify API请求数据完整序列化结果 (前200字符): {serialized_data[:200]}...")
                except Exception as e:
                    print(f"[Dify] ❌ 序列化请求数据时出错: {str(e)}")
                
                # 详细日志记录 - 增强版
                print(f"[Dify] 🔍 准备发送API请求到: {workflow_url}")
                print(f"[Dify] 📋 请求头: {headers}")
                print(f"[Dify] 📝 补充信息状态: {'有内容' if supplementary_info_str else '空'}")
                print(f"[Dify] 📝 补充信息内容: {supplementary_info_str[:100]}..." if len(supplementary_info_str) > 100 else f"[Dify] 📝 补充信息内容: {supplementary_info_str}")
                print(f"[Dify] 🔧 请求数据结构: inputs包含字段: {list(workflow_data['inputs'].keys())}")
                # 打印inputs中每个字段的详细信息
                for key, value in workflow_data['inputs'].items():
                    value_type = type(value).__name__
                    is_empty = "空" if not value else "非空"
                    value_str = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                    print(f"[Dify] 🔍 字段 '{key}': 类型={value_type}, 状态={is_empty}, 内容预览={value_str}")
                
                # 序列化请求数据以进行调试 - 增强版
                try:
                    debug_data = json.dumps({
                        "inputs_keys": list(workflow_data['inputs'].keys()),
                        "supplementary_info_present": "supplementary_info" in workflow_data['inputs'],
                        "supplementary_info_value": supplementary_info_str[:50] + "..." if len(supplementary_info_str) > 50 else supplementary_info_str
                    }, ensure_ascii=False)
                    print(f"[Dify] 📊 调试数据: {debug_data}")
                except Exception as e:
                    print(f"[Dify] ⚠️  无法序列化调试数据: {e}")
                
                response = self.session.post(
                    workflow_url, 
                    headers={**headers, "Content-Type": "application/json"},
                    json=workflow_data, 
                    timeout=180  # 增加超时时间，因为分析简历可能需要更长时间
                )
                
                # 检查响应状态
                print(f"[Dify] 📥 收到API响应，状态码: {response.status_code}")
                print(f"[Dify] 📥 响应内容预览 (前300字符): {response.text[:300]}...")
                
                # 解析JSON响应
                result = response.json()
                
                # 检查响应格式
                if not isinstance(result, dict):
                    print(f"[Dify] ❌ 错误：Dify返回的不是有效的JSON对象。响应: {response.text[:500]}...")
                    raise ValueError(f"Dify返回的不是有效的JSON对象。")
                
                # 详细记录响应数据结构
                print(f"[Dify] 📊 响应数据结构: {list(result.keys())}")
                if "data" in result:
                    print(f"[Dify] 📊 响应data字段结构: {list(result['data'].keys())}")
                    if "outputs" in result['data']:
                        print(f"[Dify] 📊 响应outputs字段结构: {list(result['data']['outputs'].keys())}")
                
                if result.get("data", {}).get("status") == "succeeded":
                    analysis_result = result["data"]["outputs"]["output"]
                    # 如果返回的是字符串，尝试解析为JSON
                    if isinstance(analysis_result, str):
                        try:
                            analysis_result = json.loads(analysis_result)
                            print(f"[Dify] 成功将结果解析为JSON，包含字段: {list(analysis_result.keys())}")
                        except Exception as parse_error:
                            # 解析失败，记录错误并转换为有意义的结果结构
                            print(f"[Dify] 解析结果为JSON失败: {parse_error}")
                            print(f"[Dify] 原始结果: {analysis_result[:200]}...")
                            # 创建一个默认的结果字典，包含必要字段
                            analysis_result = {
                                'candidate_name': '未提取',
                                'target_position': '未提取',
                                'comprehensive_score': 0,
                                'screening_result': '否',
                                'hard_requirements_check': '解析失败',
                                'core_advantages': '解析失败',
                                'main_risks': '解析失败',
                                'full_report': analysis_result  # 保存原始结果作为完整报告
                            }
                    
                    # 确保返回的是字典格式
                    if not isinstance(analysis_result, dict):
                        print(f"[Dify] 结果不是字典格式: {type(analysis_result)}")
                        analysis_result = {
                            'candidate_name': '未提取',
                            'target_position': '未提取',
                            'comprehensive_score': 0,
                            'screening_result': '否',
                            'hard_requirements_check': '格式异常',
                            'core_advantages': '格式异常',
                            'main_risks': '格式异常',
                            'full_report': str(analysis_result)
                        }
                    else:
                        # 检查必要字段是否存在
                        required_fields = ['candidate_name', 'target_position', 'comprehensive_score', 
                                          'screening_result', 'hard_requirements_check', 'core_advantages', 
                                          'main_risks']
                        for field in required_fields:
                            if field not in analysis_result:
                                print(f"[Dify] 结果中缺少必要字段: {field}")
                                analysis_result[field] = '未提取' if field != 'comprehensive_score' else 0
                    
                    return analysis_result
                else:
                    error_msg = result.get("message") or result.get("data", {}).get("error") or "未知错误"
                    print(f"分析简历失败: {error_msg}")
                    # 特定错误类型不重试
                    if "参数错误" in error_msg or "格式错误" in error_msg or "文件错误" in error_msg:
                        return None
                    retry_count += 1
                    if retry_count <= max_retries:
                        wait_time = 2 ** retry_count
                        print(f"重试分析简历，第 {retry_count}/{max_retries} 次，等待 {wait_time} 秒...")
                        time.sleep(wait_time)
                    else:
                        return None
            except requests.exceptions.RequestException as e:
                error_msg = f"请求异常: {str(e)}"
                print(f"分析简历异常: {error_msg}")
                if hasattr(e, 'response') and e.response is not None:
                    try:
                        error_detail = e.response.json()
                        print(f"错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")
                    except:
                        print(f"响应内容: {e.response.text[:500]}")
                
                # 网络错误可以重试，其他错误直接返回
                if isinstance(e, (requests.exceptions.Timeout, requests.exceptions.ConnectionError)):
                    retry_count += 1
                    if retry_count <= max_retries:
                        wait_time = 2 ** retry_count
                        print(f"重试分析简历，第 {retry_count}/{max_retries} 次，等待 {wait_time} 秒...")
                        time.sleep(wait_time)
                    else:
                        return None
                else:
                    return None
            except (json.JSONDecodeError, IOError) as e:
                print(f"分析简历异常: {type(e).__name__}: {str(e)}")
                return None
            except Exception as e:
                error_msg = f"未知异常: {str(e)}"
                print(f"分析简历异常: {error_msg}")
                import traceback
                traceback.print_exc()
                return None
        
        return None

