#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
统一外部访问服务启动器
- Embedding API服务: 0.0.0.0:5000 (外部访问)
- Gradio WEB UI: 0.0.0.0:7860 (外部访问) 
- API密钥管理面板: localhost:7861 (本地访问)
"""

import sys
import os
from pathlib import Path
import threading
import time
import requests

# 添加项目路径
project_root = Path(__file__).parent.parent  # Go up one more level to project root
sys.path.insert(0, str(project_root))

from src.utils.config import Config

def start_embedding_api_service():
    """启动Embedding API服务"""
    print("🚀 启动Embedding API服务...")
    try:
        from src.api.app import app as flask_app
        print(f"🌐 API服务绑定: 0.0.0.0:{Config.PORT}")
        print(f"📝 API端点: http://0.0.0.0:{Config.PORT}/v1/embeddings")
        print(f"📋 模型端点: http://0.0.0.0:{Config.PORT}/v1/models")
        print(f"🏥 健康检查: http://0.0.0.0:{Config.PORT}/health")
        print("-" * 50)
        
        flask_app.run(
            host='0.0.0.0',  # 外部可访问
            port=Config.PORT,
            debug=Config.DEBUG,
            threaded=True
        )
    except Exception as e:
        print(f"❌ Embedding API服务启动失败: {e}")

def start_gradio_web_ui():
    """启动Gradio WEB UI"""
    print("🎨 启动Gradio WEB UI...")
    try:
        import gradio_app
        app = gradio_app.create_gradio_interface()
        
        # 获取CSS样式
        css = gradio_app.interface.css if hasattr(gradio_app.interface, 'css') else ""
        
        print(f"🌐 Gradio UI绑定: 0.0.0.0:7860")
        print(f"📱 访问地址: http://0.0.0.0:7860")
        print("-" * 50)
        
        app.launch(
            server_name="0.0.0.0",  # 外部可访问
            server_port=7860,
            share=False,
            show_error=True,
            debug=False,
            css=css
        )
    except Exception as e:
        print(f"❌ Gradio WEB UI启动失败: {e}")

def start_key_management_panel():
    """启动API密钥管理面板（本地访问）"""
    print("🔐 启动API密钥管理面板...")
    try:
        from api_key_management_panel import APIKeyManagementPanel
        panel = APIKeyManagementPanel()
        interface = panel.create_interface()
        
        print("🖥️  管理面板绑定: localhost:7861")
        print("🔗 访问地址: http://localhost:7861")
        print("-" * 50)
        
        interface.launch(
            server_name="localhost",  # 仅本地访问
            server_port=7861,
            share=False
        )
    except Exception as e:
        print(f"❌ API密钥管理面板启动失败: {e}")

def health_check_services():
    """健康检查所有服务"""
    services = [
        ("Embedding API", f"http://127.0.0.1:{Config.PORT}/health"),
        ("Gradio WEB UI", "http://127.0.0.1:7860"),
    ]
    
    print("\n🏥 服务健康检查:")
    print("-" * 30)
    
    for service_name, url in services:
        try:
            if "health" in url:
                response = requests.get(url, timeout=3)
                status = "✅ 正常" if response.status_code == 200 else f"⚠️ 异常({response.status_code})"
            else:
                response = requests.get(url, timeout=3)
                status = "✅ 正常" if response.status_code == 200 else f"⚠️ 异常({response.status_code})"
            print(f"{service_name:15}: {status}")
        except Exception as e:
            print(f"{service_name:15}: ❌ 无法访问 ({str(e)[:30]}...)")

def main():
    """主函数 - 启动所有外部可访问服务"""
    print("=" * 70)
    print("🤖 Qwen3-Embedding-4B 统一外部访问服务启动器")
    print("=" * 70)
    
    try:
        # 确保必要目录存在
        Config.ensure_directories()
        
        # 启动API密钥管理面板（后台线程）
        print("🔧 初始化本地管理服务...")
        panel_thread = threading.Thread(target=start_key_management_panel, daemon=True)
        panel_thread.start()
        
        # 等待管理面板启动
        time.sleep(2)
        
        # 启动Embedding API服务（后台线程）
        api_thread = threading.Thread(target=start_embedding_api_service, daemon=True)
        api_thread.start()
        
        # 等待API服务启动
        print("⏳ 等待核心服务启动...")
        time.sleep(5)
        
        # 执行健康检查
        health_check_services()
        
        # 启动Gradio WEB UI（主线程）
        print(f"\n{'='*70}")
        print("🎨 启动Gradio WEB UI界面...")
        print("💡 提示：所有服务都将支持外部访问")
        print(f"🌐 外部访问地址:")
        print(f"   API服务: http://YOUR_SERVER_IP:{Config.PORT}")
        print(f"   WEB UI:  http://YOUR_SERVER_IP:7860")
        print(f"   管理面板: http://localhost:7861 (仅本地)")
        print("=" * 70)
        
        start_gradio_web_ui()
        
    except KeyboardInterrupt:
        print("\n🛑 收到停止信号，正在关闭服务...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 服务启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()