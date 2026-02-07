import sqlite3
import secrets
import string
import hashlib
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pathlib import Path

class SQLiteAPIKeyManager:
    """基于SQLite的API密钥管理系统"""
    
    def __init__(self, db_path: str = "data/api_keys.db"):
        # 获取项目根目录（src目录的上一级）
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent
        self.db_path = project_root / db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 创建API密钥表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS api_keys (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key_id TEXT UNIQUE NOT NULL,
                    api_key TEXT UNIQUE NOT NULL,
                    user_id TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    last_used TIMESTAMP,
                    usage_count INTEGER DEFAULT 0,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')
            
            # 创建用户表（简化版）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT UNIQUE NOT NULL,
                    username TEXT,
                    email TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
    
    def generate_api_key(self, user_id: str, description: str = "", expires_days: int = 365) -> Tuple[str, str]:
        """
        为用户生成新的API密钥
        
        Returns:
            tuple: (api_key, key_id)
        """
        # 生成唯一的密钥ID和API密钥
        key_id = f"key_{secrets.token_hex(8)}"
        alphabet = string.ascii_letters + string.digits
        api_key = 'sk-' + ''.join(secrets.choice(alphabet) for _ in range(48))
        
        # 计算过期时间
        expires_at = datetime.now() + timedelta(days=expires_days)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 插入API密钥
            cursor.execute('''
                INSERT INTO api_keys (key_id, api_key, user_id, description, expires_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (key_id, api_key, user_id, description, expires_at))
            
            # 如果用户不存在，创建用户记录
            cursor.execute('SELECT id FROM users WHERE user_id = ?', (user_id,))
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO users (user_id, username) VALUES (?, ?)
                ''', (user_id, f"user_{user_id}"))
            
            conn.commit()
        
        return api_key, key_id
    
    def validate_api_key(self, api_key: str) -> Optional[Dict]:
        """
        验证API密钥的有效性
        
        Returns:
            dict: 密钥信息，如果无效则返回None
        """
        if not api_key.startswith('sk-'):
            return None
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 查询密钥信息
            cursor.execute('''
                SELECT id, key_id, user_id, description, created_at, 
                       expires_at, last_used, usage_count, is_active
                FROM api_keys 
                WHERE api_key = ? AND is_active = 1
            ''', (api_key,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            # 检查是否过期
            expires_at = datetime.fromisoformat(row[5])
            if datetime.now() > expires_at:
                return None
            
            # 更新使用记录
            cursor.execute('''
                UPDATE api_keys 
                SET last_used = CURRENT_TIMESTAMP, usage_count = usage_count + 1
                WHERE api_key = ?
            ''', (api_key,))
            
            conn.commit()
            
            return {
                'id': row[0],
                'key_id': row[1],
                'user_id': row[2],
                'description': row[3],
                'created_at': row[4],
                'expires_at': row[5],
                'last_used': row[6],
                'usage_count': row[7],
                'is_active': bool(row[8])
            }
    
    def get_all_keys(self) -> List[Dict]:
        """获取所有API密钥（不包含实际密钥值）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, key_id, user_id, description, created_at, 
                       expires_at, last_used, usage_count, is_active
                FROM api_keys
                ORDER BY created_at DESC
            ''')
            
            rows = cursor.fetchall()
            return [{
                'id': row[0],
                'key_id': row[1],
                'user_id': row[2],
                'description': row[3],
                'created_at': row[4],
                'expires_at': row[5],
                'last_used': row[6],
                'usage_count': row[7],
                'is_active': bool(row[8])
            } for row in rows]
    
    def get_user_keys(self, user_id: str) -> List[Dict]:
        """获取特定用户的所有API密钥"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, key_id, user_id, description, created_at, 
                       expires_at, last_used, usage_count, is_active
                FROM api_keys
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user_id,))
            
            rows = cursor.fetchall()
            return [{
                'id': row[0],
                'key_id': row[1],
                'user_id': row[2],
                'description': row[3],
                'created_at': row[4],
                'expires_at': row[5],
                'last_used': row[6],
                'usage_count': row[7],
                'is_active': bool(row[8])
            } for row in rows]
    
    def revoke_key(self, key_id: str) -> bool:
        """撤销API密钥"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE api_keys SET is_active = 0 WHERE key_id = ?
            ''', (key_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_key(self, key_id: str) -> bool:
        """删除API密钥（物理删除）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM api_keys WHERE key_id = ?', (key_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def update_key_description(self, key_id: str, description: str) -> bool:
        """更新密钥描述"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE api_keys SET description = ? WHERE key_id = ?
            ''', (description, key_id))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_full_api_key(self, key_id: str) -> Optional[str]:
        """获取完整API密钥（仅供管理员使用）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT api_key FROM api_keys WHERE key_id = ?
            ''', (key_id,))
            
            row = cursor.fetchone()
            return row[0] if row else None
    
    def get_all_keys_with_full_tokens(self) -> List[Dict]:
        """获取所有密钥信息（包含完整API密钥）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, key_id, api_key, user_id, description, created_at, 
                       expires_at, last_used, usage_count, is_active
                FROM api_keys
                ORDER BY created_at DESC
            ''')
            
            rows = cursor.fetchall()
            return [{
                'id': row[0],
                'key_id': row[1],
                'api_key': row[2],  # 完整API密钥
                'user_id': row[3],
                'description': row[4],
                'created_at': row[5],
                'expires_at': row[6],
                'last_used': row[7],
                'usage_count': row[8],
                'is_active': bool(row[9])
            } for row in rows]
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 总密钥数
            cursor.execute('SELECT COUNT(*) FROM api_keys')
            total_keys = cursor.fetchone()[0]
            
            # 活跃密钥数
            cursor.execute('SELECT COUNT(*) FROM api_keys WHERE is_active = 1')
            active_keys = cursor.fetchone()[0]
            
            # 用户数
            cursor.execute('SELECT COUNT(*) FROM users')
            total_users = cursor.fetchone()[0]
            
            # 总使用次数
            cursor.execute('SELECT SUM(usage_count) FROM api_keys')
            total_usage = cursor.fetchone()[0] or 0
            
            return {
                'total_keys': total_keys,
                'active_keys': active_keys,
                'total_users': total_users,
                'total_usage': total_usage
            }

# 测试代码
if __name__ == "__main__":
    manager = SQLiteAPIKeyManager()
    
    # 生成测试密钥
    print("=== 生成测试密钥 ===")
    api_key, key_id = manager.generate_api_key(
        user_id="test_user_001",
        description="测试密钥1"
    )
    print(f"生成密钥: {api_key}")
    print(f"密钥ID: {key_id}")
    
    # 验证密钥
    print("\n=== 验证密钥 ===")
    result = manager.validate_api_key(api_key)
    if result:
        print(f"验证成功: 用户={result['user_id']}, 描述={result['description']}")
    else:
        print("验证失败")
    
    # 获取所有密钥
    print("\n=== 所有密钥 ===")
    all_keys = manager.get_all_keys()
    for key in all_keys:
        print(f"用户: {key['user_id']}, 描述: {key['description']}, 使用次数: {key['usage_count']}")
    
    # 获取统计信息
    print("\n=== 统计信息 ===")
    stats = manager.get_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")