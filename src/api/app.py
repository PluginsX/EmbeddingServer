from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import time
import traceback
from src.utils.config import Config, EnvironmentConfig
from src.models.model_manager import model_manager
from src.auth.sqlite_api_key_manager import SQLiteAPIKeyManager
from src.models.simple_model_router import SimpleModelRouter

# 初始化Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 初始化SQLite API密钥管理器
api_key_manager = SQLiteAPIKeyManager()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOGS_DIR / "app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@app.route('/', methods=['GET'])
def index():
    """主页 - 显示API信息"""
    return jsonify({
        "service": "Qwen3-Embedding-4B Server",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "此信息页面",
            "GET /health": "健康检查",
            "GET /models": "列出可用模型",
            "GET /stats": "获取服务统计信息",
            "POST /embed": "生成文本嵌入"
        },
        "usage_example": {
            "embed": {
                "method": "POST",
                "url": "/embed",
                "body": {
                    "texts": ["Hello world", "你好世界"],
                    "dimension": 1536
                }
            }
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    try:
        model_info = model_manager.get_model_info()
        return jsonify({
            "status": "healthy",
            "service": "Qwen3-Embedding-4B",
            "model": model_info,
            "timestamp": time.time()
        })
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

@app.route('/embed', methods=['POST'])
def generate_embeddings():
    """生成文本嵌入"""
    try:
        # 解析请求数据
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        texts = data.get('texts', [])
        dimension = data.get('dimension', Config.DEFAULT_DIMENSION)
        batch_size = data.get('batch_size', Config.BATCH_SIZE)
        
        # 验证输入
        if not texts:
            return jsonify({"error": "No texts provided"}), 400
        
        if not isinstance(texts, list):
            return jsonify({"error": "Texts must be a list"}), 400
        
        if dimension not in Config.SUPPORTED_DIMENSIONS:
            return jsonify({
                "error": f"Unsupported dimension. Supported: {Config.SUPPORTED_DIMENSIONS}"
            }), 400
        
        if len(texts) > Config.MAX_BATCH_SIZE:
            return jsonify({
                "error": f"Batch size too large. Max: {Config.MAX_BATCH_SIZE}"
            }), 400
        
        # 记录请求详细参数
        logger.info(f"收到嵌入请求: 文本数量={len(texts)}, 维度={dimension}, 批量大小={batch_size}")
        
        # 生成嵌入
        start_time = time.time()
        embeddings = model_manager.encode(texts, dimension, batch_size)
        inference_time = time.time() - start_time
        
        # 转换为列表格式
        embeddings_list = embeddings.tolist() if hasattr(embeddings, 'tolist') else embeddings
        actual_dimension = embeddings.shape[1] if hasattr(embeddings, 'shape') else len(embeddings_list[0])
        
        response = {
            "embeddings": embeddings_list,
            "dimension": actual_dimension,
            "count": len(texts),
            "inference_time": round(inference_time, 3),
            "model_info": model_manager.get_model_info()
        }
        
        # 记录响应详细参数
        logger.info(f"返回嵌入响应: 文本数量={len(texts)}, 实际维度={actual_dimension}, 耗时={inference_time:.3f}秒")
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"嵌入生成失败: {e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

@app.route('/models', methods=['GET'])
def list_models():
    """列出可用模型"""
    return jsonify({
        "current_model": Config.MODEL_NAME,
        "supported_dimensions": Config.SUPPORTED_DIMENSIONS,
        "default_dimension": Config.DEFAULT_DIMENSION,
        "model_info": model_manager.get_model_info()
    })

@app.route('/stats', methods=['GET'])
def get_stats():
    """获取服务统计信息"""
    try:
        import psutil
        import torch
        
        stats = {
            "service": {
                "uptime": time.time(),
                "version": "1.0.0"
            },
            "system": {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "memory_available": f"{psutil.virtual_memory().available / 1e9:.1f}GB"
            },
            "model": model_manager.get_model_info()
        }
        
        if torch.cuda.is_available():
            stats["gpu"] = {
                "memory_allocated": f"{torch.cuda.memory_allocated() / 1e9:.1f}GB",
                "memory_reserved": f"{torch.cuda.memory_reserved() / 1e9:.1f}GB",
                "utilization": "0%"  # 需要nvidia-ml-py获取实时利用率
            }
        
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        return jsonify({"error": str(e)}), 500

# 统一的API密钥验证装饰器
def require_api_key(f, service_type="general"):
    """统一的API密钥验证装饰器"""
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Missing Authorization header"}), 401
        
        if not auth_header.startswith('Bearer '):
            return jsonify({"error": "Invalid Authorization header format"}), 401
        
        api_key = auth_header[7:]  # 移除 'Bearer ' 前缀
        
        # 特殊处理：允许内部Web UI使用固定密钥
        if api_key == "sk-internal-web-ui-key":
            # 设置内部用户信息
            request.user_id = "web_ui_internal"
            request.key_id = "internal_key_001"
            return f(*args, **kwargs)
        
        key_info = api_key_manager.validate_api_key(api_key)
        
        if not key_info:
            return jsonify({"error": "Invalid or expired API key"}), 401
        
        # 将用户信息添加到请求上下文
        request.user_id = key_info['user_id']
        request.key_id = key_info['key_id']
        
        return f(*args, **kwargs)
    return wrapper

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

# OpenAI兼容的API端点
@app.route('/v1/embeddings', methods=['POST'])
def openai_embeddings():
    """OpenAI兼容的嵌入API"""
    # 手动验证API密钥
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401
    
    api_key = auth_header[7:]
    
    # 特殊处理：允许内部Web UI使用固定密钥
    if api_key != "sk-internal-web-ui-key":
        key_info = api_key_manager.validate_api_key(api_key)
        if not key_info:
            return jsonify({"error": "Invalid or expired API key"}), 401
        request.user_id = key_info['user_id']
        request.key_id = key_info['key_id']
    else:
        request.user_id = "web_ui_internal"
        request.key_id = "internal_key_001"
    
    # 原有API逻辑
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "error": {
                    "message": "No JSON data provided",
                    "type": "invalid_request_error",
                    "param": None,
                    "code": "invalid_request"
                }
            }), 400
        
        # 解析输入参数
        input_data = data.get('input')
        requested_model = data.get('model', Config.OPENAI_MODEL_ID)
        encoding_format = data.get('encoding_format', 'float')
        dimensions = data.get('dimensions', Config.DEFAULT_DIMENSION)
        user = data.get('user', None)
        
        # 验证必需参数
        if not input_data:
            return jsonify({
                "error": {
                    "message": "Missing required 'input' field",
                    "type": "invalid_request_error",
                    "param": "input",
                    "code": "missing_required_field"
                }
            }), 400
        
        # 处理单个字符串或字符串列表
        if isinstance(input_data, str):
            texts = [input_data]
        elif isinstance(input_data, list):
            texts = input_data
        else:
            return jsonify({
                "error": {
                    "message": "Input must be string or list of strings",
                    "type": "invalid_request_error",
                    "param": "input",
                    "code": "invalid_type"
                }
            }), 400
        
        # 验证文本数量限制
        if len(texts) > Config.MAX_BATCH_SIZE:
            return jsonify({
                "error": {
                    "message": f"Too many inputs. Maximum allowed is {Config.MAX_BATCH_SIZE}",
                    "type": "invalid_request_error",
                    "param": "input",
                    "code": "batch_size_limit_exceeded"
                }
            }), 400
        
        # 记录请求详细参数
        logger.info(f"收到OpenAI兼容嵌入请求: 文本数量={len(texts)}, 请求维度={dimensions}, 模型={requested_model}, 编码格式={encoding_format}, 用户={user}")
        
        # 使用模型路由器解析实际模型ID
        actual_model_id = SimpleModelRouter.resolve_model_id(requested_model)
        logger.info(f"模型路由: {requested_model} -> {actual_model_id}")
        
        # 生成嵌入
        embeddings = model_manager.encode(texts, dimensions, Config.BATCH_SIZE)
        embeddings_list = embeddings.tolist() if hasattr(embeddings, 'tolist') else embeddings
        actual_dimension = embeddings.shape[1] if hasattr(embeddings, 'shape') else len(embeddings_list[0])
        
        # 构造OpenAI格式响应
        response_data = []
        for i, embedding in enumerate(embeddings_list):
            response_data.append({
                "object": "embedding",
                "index": i,
                "embedding": embedding
            })
        
        # 计算token使用量（简化估算）
        total_characters = sum(len(text) for text in texts)
        prompt_tokens = total_characters // 4  # 粗略估算：每4个字符约等于1个token
        total_tokens = prompt_tokens
        
        response = {
            "object": "list",
            "data": response_data,
            "model": actual_model_id,
            "usage": {
                "prompt_tokens": prompt_tokens,
                "total_tokens": total_tokens
            }
        }
        
        # 记录响应详细参数
        logger.info(f"返回OpenAI兼容嵌入响应: 文本数量={len(texts)}, 实际维度={actual_dimension}, 模型={actual_model_id}, 总tokens={total_tokens}")
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"OpenAI API调用失败: {e}")
        return jsonify({
            "error": {
                "message": str(e),
                "type": "server_error",
                "param": None,
                "code": "internal_server_error"
            }
        }), 500

@app.route('/v1/models', methods=['GET'])
def openai_models():
    """OpenAI兼容的模型列表API"""
    # 手动验证API密钥
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401
    
    api_key = auth_header[7:]
    
    # 特殊处理：允许内部Web UI使用固定密钥
    if api_key != "sk-internal-web-ui-key":
        key_info = api_key_manager.validate_api_key(api_key)
        if not key_info:
            return jsonify({"error": "Invalid or expired API key"}), 401
        request.user_id = key_info['user_id']
        request.key_id = key_info['key_id']
    else:
        request.user_id = "web_ui_internal"
        request.key_id = "internal_key_001"
    
    # 原有API逻辑
    try:
        # 使用简化的模型路由器
        model_info = SimpleModelRouter.get_model_info()
        
        # 构造OpenAI兼容的模型列表响应
        models = []
        for model_id in model_info["supported_models"]:
            models.append({
                "id": model_id,
                "object": "model",
                "created": 1677610602,  # 固定时间戳
                "owned_by": "organization-owner"
            })
        
        logger.info("返回模型列表")
        return jsonify({
            "object": "list",
            "data": models
        })
        
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        return jsonify({
            "error": {
                "message": str(e),
                "type": "server_error",
                "param": None,
                "code": "internal_server_error"
            }
        }), 500

@app.route('/v1/models/<model_id>', methods=['GET'])
def openai_model_detail(model_id):
    """OpenAI兼容的单个模型详情API"""
    # 手动验证API密钥
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401
    
    api_key = auth_header[7:]
    
    # 特殊处理：允许内部Web UI使用固定密钥
    if api_key != "sk-internal-web-ui-key":
        key_info = api_key_manager.validate_api_key(api_key)
        if not key_info:
            return jsonify({"error": "Invalid or expired API key"}), 401
        request.user_id = key_info['user_id']
        request.key_id = key_info['key_id']
    else:
        request.user_id = "web_ui_internal"
        request.key_id = "internal_key_001"
    
    # 原有API逻辑
    try:
        # 检查模型是否支持
        if not SimpleModelRouter.is_supported_model(model_id):
            return jsonify({
                "error": {
                    "message": f"Model '{model_id}' not found",
                    "type": "invalid_request_error",
                    "param": "model",
                    "code": "model_not_found"
                }
            }), 404
        
        # 构造模型详情响应
        response = {
            "id": model_id,
            "object": "model",
            "created": 1677610602,
            "owned_by": "organization-owner"
        }
        
        logger.info(f"返回模型详情: {model_id}")
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"获取模型详情失败: {e}")
        return jsonify({
            "error": {
                "message": str(e),
                "type": "server_error",
                "param": None,
                "code": "internal_server_error"
            }
        }), 500

@app.route('/v1/completions', methods=['POST'])
def openai_completions_unsupported():
    """OpenAI兼容的补全API（模拟）"""
    # 手动验证API密钥
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401
    
    api_key = auth_header[7:]
    
    # 特殊处理：允许内部Web UI使用固定密钥
    if api_key != "sk-internal-web-ui-key":
        key_info = api_key_manager.validate_api_key(api_key)
        if not key_info:
            return jsonify({"error": "Invalid or expired API key"}), 401
        request.user_id = key_info['user_id']
        request.key_id = key_info['key_id']
    else:
        request.user_id = "web_ui_internal"
        request.key_id = "internal_key_001"
    
    # 返回不支持的错误
    return jsonify({
        "error": {
            "message": "Embedding service does not support completions endpoint",
            "type": "invalid_request_error",
            "param": None,
            "code": "unsupported_endpoint"
        }
    }), 400

@app.route('/v1/chat/completions', methods=['POST'])
def openai_chat_completions_unsupported():
    """OpenAI兼容的聊天补全API（模拟）"""
    # 手动验证API密钥
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401
    
    api_key = auth_header[7:]
    
    # 特殊处理：允许内部Web UI使用固定密钥
    if api_key != "sk-internal-web-ui-key":
        key_info = api_key_manager.validate_api_key(api_key)
        if not key_info:
            return jsonify({"error": "Invalid or expired API key"}), 401
        request.user_id = key_info['user_id']
        request.key_id = key_info['key_id']
    else:
        request.user_id = "web_ui_internal"
        request.key_id = "internal_key_001"
    
    # 返回不支持的错误
    return jsonify({
        "error": {
            "message": "Embedding service does not support chat completions endpoint",
            "type": "invalid_request_error",
            "param": None,
            "code": "unsupported_endpoint"
        }
    }), 400

def main():
    """主函数"""
    # 确保目录存在
    Config.ensure_directories()
    
    # 应用环境变量配置
    EnvironmentConfig.update_config()
    
    # 确认模型已加载（如果尚未加载的话）
    logger.info("检查并加载模型...")
    if model_manager.model is None:
        logger.info("模型尚未加载，正在进行加载...")
        if not model_manager.load_model():
            logger.error("模型加载失败，但服务将继续运行")
    else:
        logger.info(f"模型已预先加载，设备: {model_manager.device}, 模型: {model_manager.model_name}")
    
    # 启动服务
    logger.info(f"启动Embedding服务: http://{Config.HOST}:{Config.PORT}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG,
        threaded=True
    )

if __name__ == '__main__':
    main()