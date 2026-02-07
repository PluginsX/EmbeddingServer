#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分离式服务启动脚本
- Embedding API服务: 绑定0.0.0.0，支持外部访问
- API密钥管理面板: 绑定localhost，仅本机访问
"""

import sys
import os
from pathlib import Path
import threading
import time

# 添加项目路径
project_root = Path(__file__).parent.parent  # Go up one more level to project root
sys.path.insert(0, str(project_root))

from src.api.app import app as embedding_app
from src.utils.excel_style_key_management import APIKeyManagementPanel
from src.utils.config import Config

def start_embedding_service():
    """启动Embedding API服务（外部可访问）"""
    print("🚀 启动Embedding API服务...")
    print(f"🌐 绑定地址: 0.0.0.0:{Config.PORT}")
    print(f"📝 API端点: http://0.0.0.0:{Config.PORT}/v1/embeddings")
    print(f"📋 模型端点: http://0.0.0.0:{Config.PORT}/v1/models")
    print(f"🏥 健康检查: http://0.0.0.0:{Config.PORT}/health")
    print("-" * 50)
    
    embedding_app.run(
        host='0.0.0.0',  # 外部可访问
        port=Config.PORT,
        debug=Config.DEBUG,
        threaded=True
    )

def start_key_management_panel():
    """启动API密钥管理面板（仅本机访问）"""
    print("🔐 启动API密钥管理面板...")
    print("🖥️  绑定地址: localhost:7861")
    print("🔗 访问地址: http://localhost:7861")
    print("-" * 50)
    
    panel = APIKeyManagementPanel()
    interface = panel.create_interface()
    interface.launch(
        server_name="localhost",  # 仅本机访问
        server_port=7861,
        share=False,
        show_api=False,
        prevent_thread_lock=True
    )

def main():
    """主函数 - 启动所有服务"""
    print("=" * 60)
    print("🤖 Qwen3-Embedding-4B 服务启动器")
    print("=" * 60)
    
    try:
        # 启动密钥管理面板（后台线程）
        print("🔧 初始化服务...")
        panel_thread = threading.Thread(target=start_key_management_panel, daemon=True)
        panel_thread.start()
        
        # 等待面板启动
        time.sleep(2)
        
        # 启动主Embedding服务
        start_embedding_service()
        
    except KeyboardInterrupt:
        print("\n🛑 收到停止信号，正在关闭服务...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 服务启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()