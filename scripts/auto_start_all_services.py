#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动启动所有服务脚本
一键启动所有外部可访问服务，并在日志中输出完整访问连接信息
"""

import sys
import os
from pathlib import Path
import threading
import time
import requests
import socket
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent.parent  # Go up one more level to project root
sys.path.insert(0, str(project_root))

# 导入增强版日志系统
from src.utils.enhanced_logger import enhanced_logger, log_system_info
from src.utils.config import Config

def get_local_ip():
    """获取本机IP地址"""
    try:
        # 创建UDP socket连接来获取本机IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "YOUR_SERVER_IP"

def display_startup_banner():
    """显示启动横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           Qwen3-Embedding-4B 服务自动启动器                 ║
    ║                                                              ║
    ║  一站式启动所有服务，提供完整的外部访问支持                  ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)
    enhanced_logger.logger.info("🚀 启动Qwen3-Embedding-4B服务套件")
    enhanced_logger.logger.info(f"⏰ 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

class AutoServiceStarter:
    """自动服务启动器"""
    
    def __init__(self):
        self.local_ip = get_local_ip()
        self.services_status = {}
        self.startup_complete = False
        
    def log_access_urls(self):
        """记录访问URL到日志（从配置文件读取）"""
        enhanced_logger.logger.info("=" * 80)
        enhanced_logger.logger.info("[INFO] 服务访问连接信息")
        enhanced_logger.logger.info("=" * 80)
        
        enhanced_logger.logger.info("[EXTERNAL] 外部访问地址 (可从其他设备访问):")
        enhanced_logger.logger.info(f"   [API] API服务: {Config.EXTERNAL_API_URL}")
        enhanced_logger.logger.info(f"   [WEB] WEB UI界面: {Config.EXTERNAL_WEB_UI_URL}")
        enhanced_logger.logger.info("")
        enhanced_logger.logger.info("[LOCAL] 本地管理地址 (仅本机访问):")
        enhanced_logger.logger.info(f"   [KEY] 密钥管理: {Config.LOCAL_KEY_MANAGEMENT_URL}")
        enhanced_logger.logger.info("=" * 80)
        
        # 同时输出到控制台（更醒目）
        print("\n" + "=" * 80)
        print("[STARTUP] 服务已启动 - 访问连接信息:")
        print("=" * 80)
        print(f"[EXTERNAL] 外部访问:")
        print(f"   API服务: {Config.EXTERNAL_API_URL}")
        print(f"   WEB UI:  {Config.EXTERNAL_WEB_UI_URL}")
        print(f"[LOCAL] 本地管理:")
        print(f"   密钥管理: {Config.LOCAL_KEY_MANAGEMENT_URL}")
        print("=" * 80)
        print("[TIP] 提示: 按 Ctrl+C 可优雅关闭所有服务")
        print("=" * 80 + "\n")
    
    def start_key_management_service(self):
        """启动密钥管理服务（使用配置文件设置）"""
        service_name = "API密钥管理面板"
        enhanced_logger.log_startup_phase(f"启动{service_name}")
        
        def service_worker():
            try:
                from src.utils.excel_style_key_management import ExcelStyleKeyManagement
                panel = ExcelStyleKeyManagement()
                interface = panel.create_interface()
                
                enhanced_logger.log_service_start(service_name, Config.KEY_MANAGEMENT_HOST, Config.KEY_MANAGEMENT_PORT)
                self.services_status[service_name] = 'running'
                
                interface.launch(
                    server_name=Config.KEY_MANAGEMENT_HOST,
                    server_port=Config.KEY_MANAGEMENT_PORT,
                    share=Config.KEY_MANAGEMENT_SHARE,
                    quiet=True
                )
                
            except Exception as e:
                enhanced_logger.log_service_error(service_name, str(e))
                self.services_status[service_name] = 'error'
        
        thread = threading.Thread(target=service_worker, daemon=True, name=service_name)
        thread.start()
        return thread
    
    def start_embedding_api_service(self):
        """启动Embedding API服务"""
        service_name = "Embedding API服务"
        enhanced_logger.log_startup_phase(f"启动{service_name}")
        
        def service_worker():
            try:
                from src.api.app import app as flask_app
                
                enhanced_logger.log_service_start(service_name, "0.0.0.0", Config.PORT)
                self.services_status[service_name] = 'running'
                
                flask_app.run(
                    host='0.0.0.0',
                    port=Config.PORT,
                    debug=Config.DEBUG,
                    threaded=True,
                    use_reloader=False
                )
                
            except Exception as e:
                enhanced_logger.log_service_error(service_name, str(e))
                self.services_status[service_name] = 'error'
        
        thread = threading.Thread(target=service_worker, daemon=True, name=service_name)
        thread.start()
        return thread
    
    def start_gradio_web_ui(self):
        """启动Gradio WEB UI服务"""
        service_name = "Gradio WEB UI"
        enhanced_logger.log_startup_phase(f"启动{service_name}")
        
        def service_worker():
            try:
                from src.webui.gradio_app import create_gradio_interface
                app = create_gradio_interface()
                css = app.css if hasattr(app, 'css') else ""
                
                enhanced_logger.log_service_start(service_name, "0.0.0.0", 7860)
                self.services_status[service_name] = 'running'
                
                app.launch(
                    server_name="0.0.0.0",
                    server_port=7860,
                    share=False,
                    show_error=True,
                    debug=False,
                    css=css,
                    quiet=True
                )
                
            except Exception as e:
                enhanced_logger.log_service_error(service_name, str(e))
                self.services_status[service_name] = 'error'
        
        thread = threading.Thread(target=service_worker, daemon=True, name=service_name)
        thread.start()
        return thread
    
    def health_check_services(self, max_wait: int = 60):
        """健康检查所有服务"""
        enhanced_logger.log_startup_phase("服务健康检查", "验证各服务运行状态")
        
        services_to_check = [
            ("Embedding API", f"http://127.0.0.1:{Config.PORT}/health"),
            ("Gradio WEB UI", f"http://127.0.0.1:7860")
        ]
        
        start_time = time.time()
        healthy_count = 0
        
        while time.time() - start_time < max_wait and healthy_count < len(services_to_check):
            if healthy_count >= len(services_to_check):
                break
                
            for service_name, url in services_to_check:
                if self.services_status.get(service_name) == 'checked':
                    continue
                    
                try:
                    response = requests.get(url, timeout=2)
                    if response.status_code == 200:
                        enhanced_logger.log_health_check(service_name, "正常")
                        self.services_status[service_name] = 'checked'
                        healthy_count += 1
                    else:
                        enhanced_logger.log_health_check(service_name, f"异常({response.status_code})")
                        
                except Exception as e:
                    enhanced_logger.logger.debug(f"服务 {service_name} 暂未就绪: {str(e)[:30]}")
            
            if healthy_count < len(services_to_check):
                time.sleep(2)
        
        enhanced_logger.log_startup_phase("健康检查", f"完成 - {healthy_count}/{len(services_to_check)} 服务正常")
        return healthy_count == len(services_to_check)
    
    def monitor_and_restart(self):
        """监控服务状态并在必要时重启"""
        enhanced_logger.logger.info("[MONITOR] 启动服务监控守护进程")
        
        while True:
            try:
                time.sleep(30)  # 每30秒检查一次
                
                # 检查服务状态
                for service_name, status in self.services_status.items():
                    if status in ['error', 'stopped']:
                        enhanced_logger.logger.warning(f"[WARNING] 检测到服务异常: {service_name}")
                        # 这里可以添加自动重启逻辑
                        
            except Exception as e:
                enhanced_logger.logger.error(f"[ERROR] 监控进程出错: {e}")
    
    def run(self):
        """运行自动启动流程"""
        try:
            # 1. 显示启动横幅
            display_startup_banner()
            
            # 2. 初始化环境
            log_system_info()
            Config.ensure_directories()
            
            # 3. 启动所有服务
            enhanced_logger.log_startup_phase("服务启动序列", "开始启动所有服务")
            
            # 启动密钥管理服务
            key_thread = self.start_key_management_service()
            time.sleep(2)  # 等待管理服务启动
            
            # 启动API服务
            api_thread = self.start_embedding_api_service()
            time.sleep(3)  # 等待API服务启动
            
            # 启动Web UI服务（主线程）
            web_thread = self.start_gradio_web_ui()
            
            # 4. 执行健康检查
            if self.health_check_services():
                # 5. 输出访问连接信息
                self.log_access_urls()
                self.startup_complete = True
                
                # 6. 启动监控线程
                monitor_thread = threading.Thread(target=self.monitor_and_restart, daemon=True)
                monitor_thread.start()
                
                # 7. 等待Web UI服务（阻塞主线程）
                web_thread.join()
            else:
                enhanced_logger.logger.error("[ERROR] 服务启动失败，部分服务未能正常运行")
                sys.exit(1)
                
        except KeyboardInterrupt:
            enhanced_logger.logger.info("[STOP] 收到停止信号，正在关闭服务...")
        except Exception as e:
            enhanced_logger.log_service_error("自动启动器", str(e))
            raise
        finally:
            enhanced_logger.log_shutdown_event("自动服务启动器")

def main():
    """主函数"""
    starter = AutoServiceStarter()
    starter.run()

if __name__ == "__main__":
    main()