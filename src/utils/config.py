import os
import json
from pathlib import Path
from typing import Dict, Any


class JsonConfig:
    """JSON配置管理器"""
    
    def __init__(self, config_file: str = "configs/config.json"):
        # 获取项目根目录（src目录的上一级）
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent
        self.config_file = project_root / config_file
        self._config = {}
        self.load_config()
    
    def load_config(self):
        """加载JSON配置文件"""
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self._config = json.load(f)
        else:
            # 如果配置文件不存在，创建默认配置
            self._config = self.get_default_config()
            self.save_config()
    
    def save_config(self):
        """保存配置到JSON文件"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)
    
    def get(self, key_path: str, default=None):
        """获取配置值，支持点号分隔的路径"""
        keys = key_path.split('.')
        value = self._config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any):
        """设置配置值，支持点号分隔的路径"""
        keys = key_path.split('.')
        config = self._config
        # 导航到父级字典
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        # 设置最终值
        config[keys[-1]] = value
    
    def get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "server": {
                "host": "0.0.0.0",
                "port": 5000,
                "debug": False,
                "threaded": True
            },
            "gradio": {
                "host": "0.0.0.0",
                "port": 7860,
                "share": False,
                "auth": None
            },
            "model": {
                "name": "Qwen/Qwen3-Embedding-4B",
                "device": "auto",
                "max_length": 512,
                "normalize_embeddings": True,
                "cache_dir": "./models"
            },
            "api": {
                "openai_compatible": {
                    "base_url": "http://localhost:5000/v1",
                    "api_key": "sk-your-api-key-here",
                    "model_id": "text-embedding-ada-002",
                    "organization": None,
                    "timeout": 30
                }
            },
            "embedding": {
                "dimensions": 1024,
                "batch_size": 32,
                "pooling_method": "mean",
                "normalize": True
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file": "embedding_server.log",
                "max_bytes": 10485760,
                "backup_count": 5
            },
            "cors": {
                "enabled": True,
                "origins": ["*"],
                "methods": ["GET", "POST", "OPTIONS"],
                "headers": ["Content-Type", "Authorization"]
            },
            "rate_limiting": {
                "enabled": False,
                "requests_per_minute": 60,
                "burst_limit": 10
            },
            "health_check": {
                "enabled": True,
                "endpoint": "/health",
                "interval": 30
            }
        }


class Config:
    """Embedding服务配置类"""
    
    # 初始化JSON配置管理器
    _json_config = JsonConfig()
    
    # 基础配置 - 获取项目根目录（src目录的上一级）
    PROJECT_ROOT = Path(__file__).parent.parent.parent.absolute()
    MODEL_CACHE_DIR = PROJECT_ROOT / (_json_config.get('model.cache_dir', 'models'))
    LOGS_DIR = PROJECT_ROOT / "logs"
    
    # 模型配置
    MODEL_ID = _json_config.get('model.name', 'Qwen3-Embedding-4B')
    MODEL_NAME = _json_config.get('model.full_name', 'Qwen/Qwen3-Embedding-4B')
    DEFAULT_DIMENSION = _json_config.get('embedding.dimensions', 1024)
    SUPPORTED_DIMENSIONS = [512, 1024, 1536, 2048]
    MAX_LENGTH = _json_config.get('model.max_length', 512)
    MAX_BATCH_SIZE = 64
    NORMALIZE_EMBEDDINGS = _json_config.get('model.normalize_embeddings', True)
    
    # 设置HuggingFace镜像源以加速下载
    import os
    os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
    
    # 设备配置
    DEVICE = _json_config.get('model.device', 'auto')
    TORCH_DTYPE = "float16"  # 半精度节省显存
    BATCH_SIZE = _json_config.get('embedding.batch_size', 32)
    
    # 服务配置
    HOST = _json_config.get('server.host', '127.0.0.1')
    PORT = _json_config.get('server.port', 5000)
    DEBUG = _json_config.get('server.debug', False)
    THREADED = _json_config.get('server.threaded', True)
    
    # Gradio配置
    GRADIO_HOST = _json_config.get('gradio.host', '127.0.0.1')
    GRADIO_PORT = _json_config.get('gradio.port', 7860)
    GRADIO_SHARE = _json_config.get('gradio.share', False)
    GRADIO_AUTH = _json_config.get('gradio.auth', None)
    
    # 密钥管理配置
    KEY_MANAGEMENT_HOST = _json_config.get('key_management.host', 'localhost')
    KEY_MANAGEMENT_PORT = _json_config.get('key_management.port', 7863)
    KEY_MANAGEMENT_SHARE = _json_config.get('key_management.share', False)
    KEY_MANAGEMENT_AUTH = _json_config.get('key_management.auth', None)
    
    # 访问URL配置
    EXTERNAL_API_URL = _json_config.get('access_urls.external.api_service', f'http://{HOST}:{PORT}')
    EXTERNAL_WEB_UI_URL = _json_config.get('access_urls.external.web_ui', f'http://{GRADIO_HOST}:{GRADIO_PORT}')
    LOCAL_KEY_MANAGEMENT_URL = _json_config.get('access_urls.local.key_management', f'http://{KEY_MANAGEMENT_HOST}:{KEY_MANAGEMENT_PORT}')
    
    # OpenAI兼容API配置
    OPENAI_BASE_URL = _json_config.get('api.openai_compatible.base_url', 'http://localhost:5000/v1')
    OPENAI_API_KEY = _json_config.get('api.openai_compatible.api_key', 'sk-your-api-key-here')
    OPENAI_MODEL_ID = _json_config.get('api.openai_compatible.model_id', 'text-embedding-ada-002')
    OPENAI_ORGANIZATION = _json_config.get('api.openai_compatible.organization', None)
    OPENAI_TIMEOUT = _json_config.get('api.openai_compatible.timeout', 30)
    
    # 日志配置
    LOG_LEVEL = _json_config.get('logging.level', 'INFO')
    LOG_FORMAT = _json_config.get('logging.format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    LOG_FILE = _json_config.get('logging.file', 'embedding_server.log')
    
    # CORS配置
    CORS_ENABLED = _json_config.get('cors.enabled', True)
    CORS_ORIGINS = _json_config.get('cors.origins', ['*'])
    CORS_METHODS = _json_config.get('cors.methods', ['GET', 'POST', 'OPTIONS'])
    CORS_HEADERS = _json_config.get('cors.headers', ['Content-Type', 'Authorization'])
    
    # 限流配置
    RATE_LIMITING_ENABLED = _json_config.get('rate_limiting.enabled', False)
    REQUESTS_PER_MINUTE = _json_config.get('rate_limiting.requests_per_minute', 60)
    BURST_LIMIT = _json_config.get('rate_limiting.burst_limit', 10)
    
    # 健康检查配置
    HEALTH_CHECK_ENABLED = _json_config.get('health_check.enabled', True)
    HEALTH_CHECK_ENDPOINT = _json_config.get('health_check.endpoint', '/health')
    HEALTH_CHECK_INTERVAL = _json_config.get('health_check.interval', 30)
    
    @classmethod
    def ensure_directories(cls):
        """确保必要的目录存在"""
        cls.MODEL_CACHE_DIR.mkdir(exist_ok=True)
        cls.LOGS_DIR.mkdir(exist_ok=True)
        return cls
    
    @classmethod
    def reload_config(cls):
        """重新加载配置"""
        cls._json_config.load_config()
        # 重新初始化类属性
        cls.__init__()
    
    @classmethod
    def update_config_value(cls, key_path: str, value: Any):
        """更新配置值"""
        cls._json_config.set(key_path, value)
        cls._json_config.save_config()
        cls.reload_config()
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """获取完整的配置字典"""
        return cls._json_config._config


# 环境变量覆盖
class EnvironmentConfig:
    @staticmethod
    def update_config():
        """从环境变量更新配置"""
        Config.HOST = os.getenv("EMBEDDING_HOST", Config.HOST)
        Config.PORT = int(os.getenv("EMBEDDING_PORT", Config.PORT))
        Config.MODEL_NAME = os.getenv("EMBEDDING_MODEL", Config.MODEL_NAME)
        Config.DEFAULT_DIMENSION = int(os.getenv("EMBEDDING_DIMENSION", Config.DEFAULT_DIMENSION))
        Config.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", Config.OPENAI_API_KEY)
        Config.OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", Config.OPENAI_BASE_URL)