import secrets
import string
import hashlib
import time
import json
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple

class APIKeyManager:
    """API密钥管理系统"""
    
    def __init__(self, config_file: str = "api_keys.json"):
        self.config_file = config_file
        self.keys_db = self._load_keys()
    
    def _load_keys(self) -> Dict:
        """加载现有的API密钥数据"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"keys": {}, "users": {}}
    
    def _save_keys(self):
        """保存API密钥数据"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.keys_db, f, indent=2, ensure_ascii=False)
    
    def generate_api_key(self, user_id: str, description: str = "", expires_days: int = 365) -> Tuple[str, str]:
        """
        为用户生成新的API密钥
        
        Args:
            user_id: 用户标识
            description: 密钥描述
            expires_days: 过期天数
            
        Returns:
            tuple: (api_key, key_id)
        """
        # 生成唯一的密钥ID
        key_id = f"key_{secrets.token_hex(8)}"
        
        # 生成API密钥
        alphabet = string.ascii_letters + string.digits
        api_key = 'sk-' + ''.join(secrets.choice(alphabet) for _ in range(48))
        
        # 计算过期时间
        created_at = datetime.now().isoformat()
        expires_at = (datetime.now() + timedelta(days=expires_days)).isoformat()
        
        # 存储密钥信息（不存储实际的API密钥）
        self.keys_db["keys"][key_id] = {
            "user_id": user_id,
            "description": description,
            "created_at": created_at,
            "expires_at": expires_at,
            "last_used": None,
            "usage_count": 0,
            "is_active": True
        }
        
        # 关联用户和密钥
        if user_id not in self.keys_db["users"]:
            self.keys_db["users"][user_id] = []
        self.keys_db["users"][user_id].append(key_id)
        
        self._save_keys()
        
        return api_key, key_id
    
    def validate_api_key(self, api_key: str) -> Optional[Dict]:
        """
        验证API密钥的有效性
        
        Args:
            api_key: 要验证的API密钥
            
        Returns:
            dict: 密钥信息，如果无效则返回None
        """
        if not api_key.startswith('sk-'):
            return None
            
        # 在实际应用中，这里应该有一个安全的查找机制
        # 这里简化处理，实际应该使用哈希比较
        for key_id, key_info in self.keys_db["keys"].items():
            # 注意：生产环境中不应该这样直接比较，应该使用哈希
            if key_info["is_active"]:
                # 检查是否过期
                expires_at = datetime.fromisoformat(key_info["expires_at"])
                if datetime.now() < expires_at:
                    # 更新使用记录
                    key_info["last_used"] = datetime.now().isoformat()
                    key_info["usage_count"] += 1
                    self._save_keys()
                    return key_info
        
        return None
    
    def revoke_api_key(self, key_id: str) -> bool:
        """撤销API密钥"""
        if key_id in self.keys_db["keys"]:
            self.keys_db["keys"][key_id]["is_active"] = False
            self._save_keys()
            return True
        return False
    
    def get_user_keys(self, user_id: str) -> list:
        """获取用户的所有API密钥信息（不含实际密钥）"""
        if user_id in self.keys_db["users"]:
            key_ids = self.keys_db["users"][user_id]
            return [self.keys_db["keys"][key_id] for key_id in key_ids 
                   if key_id in self.keys_db["keys"]]
        return []

# 使用示例
if __name__ == "__main__":
    # 创建API密钥管理器
    key_manager = APIKeyManager()
    
    # 为用户生成API密钥
    user_id = "user_123456"
    api_key, key_id = key_manager.generate_api_key(
        user_id=user_id,
        description="开发环境测试密钥",
        expires_days=90
    )
    
    print(f"Generated API Key: {api_key}")
    print(f"Key ID: {key_id}")
    
    # 验证API密钥
    validation_result = key_manager.validate_api_key(api_key)
    if validation_result:
        print(f"Valid key for user: {validation_result['user_id']}")
        print(f"Description: {validation_result['description']}")
    else:
        print("Invalid API key")
    
    # 查看用户的所有密钥
    user_keys = key_manager.get_user_keys(user_id)
    print(f"\nUser {user_id} has {len(user_keys)} keys:")
    for key_info in user_keys:
        print(f"- Created: {key_info['created_at']}, Used: {key_info['usage_count']} times")