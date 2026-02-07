import threading
import time
import subprocess
import sys
import os
from pathlib import Path

def start_flask_server():
    """启动Flask API服务器"""
    try:
        print("🚀 启动Flask API服务器...")
        from src.api import app
        app.main()
    except Exception as e:
        print(f"❌ Flask服务器启动失败: {e}")

def start_gradio_interface():
    """启动Gradio界面"""
    try:
        print("🎨 启动Gradio界面...")
        from src.webui import gradio_app
        app = gradio_app.create_gradio_interface()
        
        # 获取CSS样式
        css = gradio_app.interface.css if hasattr(gradio_app.interface, 'css') else ""
        
        app.launch(
            server_name="127.0.0.1",
            server_port=7861,  # 更改端口避免冲突
            share=True,
            show_error=True,
            debug=False,  # 避免与Flask冲突
            quiet=False,
            css=css
        )
    except Exception as e:
        print(f"❌ Gradio界面启动失败: {e}")

def main():
    """主函数"""
    print("=" * 60)
    print("🤖 Qwen3-Embedding-4B 服务启动器")
    print("=" * 60)
    
    # 确保目录存在
    from config import Config
    Config.ensure_directories()
    
    # 启动Flask服务器（在后台线程中）
    flask_thread = threading.Thread(target=start_flask_server, daemon=True)
    flask_thread.start()
    
    # 等待Flask服务器启动
    print("⏳ 等待Flask服务器启动...")
    time.sleep(8)  # 增加等待时间到8秒
    
    # 检查Flask服务器是否正常运行
    try:
        import requests
        response = requests.get(f"http://{Config.HOST}:{Config.PORT}/health", timeout=5)
        if response.status_code == 200:
            print(f"✅ Flask API服务器运行正常: http://{Config.HOST}:{Config.PORT}")
        else:
            print(f"⚠️ Flask API服务器状态异常: {response.status_code}")
    except Exception as e:
        print(f"❌ 无法连接到Flask API服务器: {e}")
        print("请检查Flask服务器是否正常启动")
    
    print("\n" + "=" * 60)
    print("🎨 启动Gradio Web界面...")
    print(f"📱 Gradio界面地址: http://127.0.0.1:7860")
    print(f"🔗 Flask API地址: http://{Config.HOST}:{Config.PORT}")
    print("=" * 60)
    
    # 启动Gradio界面（主线程）
    try:
        start_gradio_interface()
    except KeyboardInterrupt:
        print("\n👋 用户中断，正在关闭服务...")
    except Exception as e:
        print(f"❌ 服务运行出错: {e}")
    
    print("🔚 服务已关闭")

if __name__ == "__main__":
    main()
