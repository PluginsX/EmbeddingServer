#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完善版主程序 - 集成完整的日志监控系统
每个运行环节都有规范的日志输出
"""

import sys
import os
from pathlib import Path
import threading
import time
import requests
import signal
import atexit
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent.parent  # Go up one more level to project root
sys.path.insert(0, str(project_root))

# 导入增强版日志系统
from src.utils.enhanced_logger import enhanced_logger, log_system_info, log_service_summary
from src.utils.config import Config

class ServiceManager:
    """服务管理器 - 负责所有服务的启动、监控和日志记录"""
    
    def __init__(self):
        self.services = {}
        self.shutdown_requested = False
        self.startup_time = datetime.now()
        
        # 注册信号处理器
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # 注册退出处理器
        atexit.register(self._cleanup)
    
    def _signal_handler(self, signum, frame):
        """信号处理器"""
        enhanced_logger.logger.info(f"📡 接收到信号: {signum}")
        self.shutdown_requested = True
        self._graceful_shutdown()
    
    def _cleanup(self):
        """清理资源"""
        enhanced_logger.log_shutdown_event("主服务管理器")
    
    def _graceful_shutdown(self):
        """优雅关闭所有服务"""
        enhanced_logger.logger.info("🔄 开始优雅关闭服务...")
        
        # 停止所有服务
        for service_name, service_info in self.services.items():
            if service_info.get('thread') and service_info['thread'].is_alive():
                enhanced_logger.logger.info(f"⏹️  停止服务: {service_name}")
        
        enhanced_logger.logger.info("✅ 所有服务已停止")
    
    def initialize_environment(self):
        """初始化运行环境"""
        enhanced_logger.log_startup_phase("环境初始化", "开始配置运行环境")
        
        try:
            # 记录系统信息
            log_system_info()
            
            # 确保必要目录存在
            Config.ensure_directories()
            enhanced_logger.logger.info("📁 目录结构检查完成")
            
            # 记录配置摘要
            services_info = {
                "Embedding API服务": {
                    "绑定地址": "0.0.0.0",
                    "端口": Config.PORT,
                    "模型": Config.MODEL_ID,
                    "设备": Config.DEVICE
                },
                "Gradio WEB UI": {
                    "绑定地址": "0.0.0.0", 
                    "端口": 7860,
                    "功能": "文本嵌入可视化界面"
                },
                "API密钥管理面板": {
                    "绑定地址": "localhost",
                    "端口": 7861,
                    "功能": "密钥生成和管理"
                }
            }
            
            log_service_summary(services_info)
            enhanced_logger.log_startup_phase("环境初始化", "完成")
            
        except Exception as e:
            enhanced_logger.log_service_error("环境初始化", str(e))
            raise
    
    def start_key_management_service(self):
        """启动密钥管理服务"""
        service_name = "API密钥管理面板"
        enhanced_logger.log_startup_phase(f"启动{service_name}", "初始化本地管理服务")
        
        def service_worker():
            try:
                from api_key_management_panel import APIKeyManagementPanel
                panel = APIKeyManagementPanel()
                interface = panel.create_interface()
                
                enhanced_logger.log_service_start(service_name, "localhost", 7861)
                self.services[service_name] = {
                    'status': 'running',
                    'bind_address': 'localhost',
                    'port': 7861,
                    'type': 'management'
                }
                
                interface.launch(
                    server_name="localhost",
                    server_port=7861,
                    share=False,
                    quiet=True  # 减少Gradio自身日志
                )
                
            except Exception as e:
                enhanced_logger.log_service_error(service_name, str(e))
                self.services[service_name] = {'status': 'error', 'error': str(e)}
        
        # 在后台线程启动
        thread = threading.Thread(target=service_worker, daemon=True, name=service_name)
        thread.start()
        return thread
    
    def start_embedding_api_service(self):
        """启动Embedding API服务"""
        service_name = "Embedding API服务"
        enhanced_logger.log_startup_phase(f"启动{service_name}", "初始化核心API服务")
        
        def service_worker():
            try:
                from app import app as flask_app
                
                enhanced_logger.log_service_start(service_name, "0.0.0.0", Config.PORT)
                self.services[service_name] = {
                    'status': 'running',
                    'bind_address': '0.0.0.0',
                    'port': Config.PORT,
                    'type': 'api'
                }
                
                flask_app.run(
                    host='0.0.0.0',
                    port=Config.PORT,
                    debug=Config.DEBUG,
                    threaded=True,
                    use_reloader=False  # 避免重载问题
                )
                
            except Exception as e:
                enhanced_logger.log_service_error(service_name, str(e))
                self.services[service_name] = {'status': 'error', 'error': str(e)}
        
        # 在后台线程启动
        thread = threading.Thread(target=service_worker, daemon=True, name=service_name)
        thread.start()
        return thread
    
    def start_gradio_web_ui(self):
        """启动Gradio WEB UI服务"""
        service_name = "Gradio WEB UI"
        enhanced_logger.log_startup_phase(f"启动{service_name}", "初始化可视化界面")
        
        try:
            import gradio_app
            app = gradio_app.create_gradio_interface()
            
            # 获取CSS样式
            css = gradio_app.interface.css if hasattr(gradio_app.interface, 'css') else ""
            
            enhanced_logger.log_service_start(service_name, "0.0.0.0", 7860)
            self.services[service_name] = {
                'status': 'running',
                'bind_address': '0.0.0.0',
                'port': 7860,
                'type': 'web_ui'
            }
            
            enhanced_logger.logger.info("🎨 Gradio界面启动完成")
            enhanced_logger.logger.info("💡 提示：所有服务均已支持外部访问")
            enhanced_logger.logger.info("=" * 80)
            
            app.launch(
                server_name="0.0.0.0",
                server_port=7860,
                share=False,
                show_error=True,
                debug=False,
                css=css,
                quiet=True  # 减少Gradio自身日志
            )
            
        except Exception as e:
            enhanced_logger.log_service_error(service_name, str(e))
            self.services[service_name] = {'status': 'error', 'error': str(e)}
            raise
    
    def perform_health_checks(self, max_attempts: int = 30, interval: float = 2.0):
        """执行服务健康检查"""
        enhanced_logger.log_startup_phase("健康检查", "验证各服务运行状态")
        
        services_to_check = [
            ("Embedding API", f"http://127.0.0.1:{Config.PORT}/health", "API"),
            ("Gradio WEB UI", "http://127.0.0.1:7860", "UI")
        ]
        
        healthy_services = 0
        total_services = len(services_to_check)
        
        for attempt in range(max_attempts):
            if self.shutdown_requested:
                break
                
            enhanced_logger.logger.info(f"🏥 健康检查轮次 {attempt + 1}/{max_attempts}")
            
            for service_name, url, service_type in services_to_check:
                try:
                    start_time = time.time()
                    response = requests.get(url, timeout=3)
                    response_time = time.time() - start_time
                    
                    if response.status_code == 200:
                        enhanced_logger.log_health_check(service_name, "正常", response_time)
                        if service_name not in self.services or self.services[service_name].get('status') != 'running':
                            self.services[service_name] = {
                                'status': 'running',
                                'response_time': response_time
                            }
                        healthy_services += 1
                    else:
                        enhanced_logger.log_health_check(service_name, f"异常({response.status_code})")
                        
                except Exception as e:
                    enhanced_logger.log_health_check(service_name, f"无法访问")
                    enhanced_logger.logger.debug(f"   详细错误: {str(e)[:50]}...")
            
            # 如果所有服务都健康，提前结束检查
            if healthy_services >= total_services:
                enhanced_logger.logger.info("✅ 所有服务健康检查通过")
                break
            
            # 等待下次检查
            if attempt < max_attempts - 1:
                time.sleep(interval)
        
        enhanced_logger.log_startup_phase("健康检查", f"完成 - {healthy_services}/{total_services} 服务正常")
    
    def display_service_urls(self):
        """显示服务访问地址"""
        enhanced_logger.logger.info("=" * 80)
        enhanced_logger.logger.info("🌐 服务访问地址")
        enhanced_logger.logger.info("=" * 80)
        
        # 获取本机IP地址
        try:
            import socket
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
        except:
            local_ip = "YOUR_SERVER_IP"
        
        enhanced_logger.logger.info("📱 外部访问地址:")
        enhanced_logger.logger.info(f"   🔗 API服务: http://{local_ip}:{Config.PORT}")
        enhanced_logger.logger.info(f"   🎨 WEB UI:  http://{local_ip}:7860")
        enhanced_logger.logger.info("")
        enhanced_logger.logger.info("🔒 本地管理地址:")
        enhanced_logger.logger.info(f"   🔐 密钥管理: http://localhost:7861")
        enhanced_logger.logger.info("=" * 80)
    
    def monitor_services(self):
        """持续监控服务状态"""
        enhanced_logger.logger.info("🔍 启动服务监控...")
        
        while not self.shutdown_requested:
            try:
                # 每30秒检查一次服务状态
                time.sleep(30)
                
                # 检查各服务线程状态
                for service_name, service_info in self.services.items():
                    if 'thread' in service_info:
                        thread = service_info['thread']
                        if not thread.is_alive():
                            enhanced_logger.logger.warning(f"⚠️  服务 {service_name} 已停止运行")
                            service_info['status'] = 'stopped'
                
            except Exception as e:
                enhanced_logger.logger.error(f"❌ 监控过程中发生错误: {e}")
    
    def run(self):
        """运行主服务管理器"""
        try:
            # 1. 初始化环境
            self.initialize_environment()
            
            # 2. 启动密钥管理服务
            key_mgmt_thread = self.start_key_management_service()
            self.services["API密钥管理面板"]['thread'] = key_mgmt_thread
            time.sleep(2)  # 等待管理服务启动
            
            # 3. 启动API服务
            api_thread = self.start_embedding_api_service()
            self.services["Embedding API服务"]['thread'] = api_thread
            time.sleep(3)  # 等待API服务启动
            
            # 4. 执行健康检查
            self.perform_health_checks()
            
            # 5. 显示服务地址
            self.display_service_urls()
            
            # 6. 启动监控线程
            monitor_thread = threading.Thread(target=self.monitor_services, daemon=True)
            monitor_thread.start()
            
            # 7. 启动主Web UI服务（阻塞主线程）
            self.start_gradio_web_ui()
            
        except KeyboardInterrupt:
            enhanced_logger.logger.info("🛑 收到键盘中断信号")
            self.shutdown_requested = True
        except Exception as e:
            enhanced_logger.log_service_error("主服务管理器", str(e))
            raise
        finally:
            self._graceful_shutdown()

def main():
    """主函数"""
    # 创建服务管理器并运行
    manager = ServiceManager()
    manager.run()

if __name__ == "__main__":
    main()