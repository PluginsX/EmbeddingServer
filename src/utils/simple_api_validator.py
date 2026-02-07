import configparser
from pathlib import Path
from typing import Optional, Dict

class SimpleAPIValidator:
    """简化的API密钥验证器 - 适用于内部使用"""
    
    def __init__(self, config_file: str = "simple_config.ini"):
        self.config_file = Path(config_file)
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        if self.config_file.exists():
            self.config.read(self.config_file, encoding='utf-8')
        else:
            raise FileNotFoundError(f"配置文件不存在: {self.config_file}")
    
    def validate_api_key(self, api_key: str) -> bool:
        """
        验证API密钥是否有效
        
        Args:
            api_key: 要验证的API密钥
            
        Returns:
            bool: 密钥是否有效
        """
        if not api_key.startswith('sk-'):
            return False
        
        # 检查是否在预生成的密钥列表中
        if 'api_keys' in self.config:
            for key_name, valid_key in self.config['api_keys'].items():
                if api_key == valid_key:
                    return True
        
        return False
    
    def get_base_url(self) -> str:
        """获取API基础URL"""
        return self.config.get('api_settings', 'base_url', fallback='http://localhost:5000/v1')
    
    def get_timeout(self) -> int:
        """获取超时设置"""
        return self.config.getint('api_settings', 'timeout', fallback=30)
    
    def resolve_model(self, model_id: str) -> str:
        """
        解析模型ID到实际模型名称
        
        Args:
            model_id: 请求的模型ID
            
        Returns:
            str: 实际的模型名称
        """
        if 'model_mapping' in self.config:
            # 精确匹配
            if model_id in self.config['model_mapping']:
                return self.config['model_mapping'][model_id]
            
            # 通配符匹配
            if '*' in self.config['model_mapping']:
                return self.config['model_mapping']['*']
        
        # 默认返回
        return "Qwen/Qwen3-Embedding-4B"
    
    def get_service_config(self) -> Dict[str, str]:
        """获取服务配置"""
        config_dict = {}
        if 'service_config' in self.config:
            for key, value in self.config['service_config'].items():
                config_dict[key] = value
        return config_dict
    
    def get_embedding_settings(self) -> Dict[str, str]:
        """获取嵌入设置"""
        settings_dict = {}
        if 'embedding_settings' in self.config:
            for key, value in self.config['embedding_settings'].items():
                # 处理数字类型转换
                if key in ['dimensions', 'batch_size', 'max_length']:
                    settings_dict[key] = int(value)
                elif key in ['normalize_embeddings']:
                    settings_dict[key] = value.lower() == 'true'
                else:
                    settings_dict[key] = value
        return settings_dict

# 使用示例和测试
if __name__ == "__main__":
    validator = SimpleAPIValidator()
    
    # 测试API密钥验证
    test_keys = [
        "sk-internal-aB3dE5fG7hJ9kL2mN4pQ6rS8tU0vW1xY3zA4bC6dE8fG0hI2jK4lM6nO8pQ",
        "invalid-key",
        "sk-wrong-format"
    ]
    
    print("=== API密钥验证测试 ===")
    for key in test_keys:
        is_valid = validator.validate_api_key(key)
        print(f"密钥: {key[:20]}... -> {'有效' if is_valid else '无效'}")
    
    # 测试模型解析
    test_models = [
        "text-embedding-ada-002",
        "text-embedding-3-small", 
        "unknown-model",
        "my-custom-model"
    ]
    
    print("\n=== 模型ID解析测试 ===")
    for model in test_models:
        resolved_model = validator.resolve_model(model)
        print(f"模型ID: {model} -> 实际模型: {resolved_model}")
    
    # 显示配置信息
    print("\n=== 服务配置 ===")
    service_config = validator.get_service_config()
    for key, value in service_config.items():
        print(f"{key}: {value}")
    
    print("\n=== 嵌入设置 ===")
    embedding_settings = validator.get_embedding_settings()
    for key, value in embedding_settings.items():
        print(f"{key}: {value}")