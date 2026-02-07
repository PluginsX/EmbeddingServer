#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
临时公网分享版本的Gradio Web UI
用于测试外部网络访问
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

from gradio_app import create_gradio_interface
from config import Config

if __name__ == "__main__":
    print("🚀 启动公网分享版本的Web UI")
    print("⚠️  注意：这将创建临时的公网链接")
    
    # 创建界面
    app = create_gradio_interface()
    
    # 启动带分享功能的版本
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,  # 启用公网分享
        show_error=True,
        debug=False
    )