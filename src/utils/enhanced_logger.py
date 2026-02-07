#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
增强版日志系统
提供完整的运行环节监控和规范的日志输出
"""

import logging
import sys
import os
from datetime import datetime
from pathlib import Path
import json

class EnhancedLogger:
    """增强版日志管理器"""
    
    def __init__(self, log_file: str = "logs/service_runtime.log"):
        # 确保logs目录存在
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_file = log_path
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """设置日志配置"""
        # 创建logger
        logger = logging.getLogger('EnhancedServiceLogger')
        logger.setLevel(logging.INFO)
        
        # 清除现有处理器
        logger.handlers.clear()
        
        # 创建格式化器（避免emoji字符）
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)-15s | %(funcName)-20s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台处理器（处理Windows编码问题）
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # 强制设置UTF-8编码
        try:
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8')
            if hasattr(console_handler.stream, 'reconfigure'):
                console_handler.stream.reconfigure(encoding='utf-8')
        except Exception:
            # 如果UTF-8设置失败，使用错误处理模式
            import io
            if hasattr(sys.stdout, 'buffer'):
                sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        
        logger.addHandler(console_handler)
        
        # 文件处理器
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        return logger
    
    def log_startup_phase(self, phase_name: str, details: str = ""):
        """记录启动阶段"""
        self.logger.info(f"[START] 启动阶段: {phase_name}")
        if details:
            self.logger.info(f"   详情: {details}")
    
    def log_service_start(self, service_name: str, bind_address: str, port: int):
        """记录服务启动"""
        self.logger.info(f"[RUNNING] 服务启动: {service_name}")
        self.logger.info(f"   绑定地址: {bind_address}:{port}")
        self.logger.info(f"   状态: 运行中")
    
    def log_service_error(self, service_name: str, error_message: str):
        """记录服务错误"""
        self.logger.error(f"[ERROR] 服务错误: {service_name}")
        self.logger.error(f"   错误信息: {error_message}")
    
    def log_health_check(self, service_name: str, status: str, response_time: float = None):
        """记录健康检查"""
        status_indicator = "[HEALTHY]" if status == "正常" else "[UNHEALTHY]"
        self.logger.info(f"{status_indicator} 健康检查: {service_name} - 状态: {status}")
        if response_time:
            self.logger.info(f"   响应时间: {response_time:.3f}秒")
    
    def log_api_call(self, endpoint: str, method: str, status_code: int, response_time: float):
        """记录API调用"""
        status_indicator = "[SUCCESS]" if 200 <= status_code < 300 else "[FAILED]"
        self.logger.info(f"{status_indicator} API调用: {method} {endpoint}")
        self.logger.info(f"   状态码: {status_code}")
        self.logger.info(f"   响应时间: {response_time:.3f}秒")
    
    def log_model_operation(self, operation: str, model_id: str, batch_size: int = None):
        """记录模型操作"""
        self.logger.info(f"[MODEL] 模型操作: {operation}")
        self.logger.info(f"   模型ID: {model_id}")
        if batch_size:
            self.logger.info(f"   批处理大小: {batch_size}")
    
    def log_security_event(self, event_type: str, user_id: str = None, ip_address: str = None):
        """记录安全事件"""
        self.logger.info(f"[SECURITY] 安全事件: {event_type}")
        if user_id:
            self.logger.info(f"   用户ID: {user_id}")
        if ip_address:
            self.logger.info(f"   IP地址: {ip_address}")
    
    def log_performance_metric(self, metric_name: str, value: float, unit: str = ""):
        """记录性能指标"""
        self.logger.info(f"[PERFORMANCE] 性能指标: {metric_name}")
        self.logger.info(f"   数值: {value}{unit}")
    
    def log_shutdown_event(self, service_name: str = "主服务"):
        """记录关闭事件"""
        self.logger.info(f"[SHUTDOWN] 服务关闭: {service_name}")
        self.logger.info(f"   时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 全局日志实例
enhanced_logger = EnhancedLogger()

def log_system_info():
    """记录系统信息"""
    import platform
    import psutil
    
    enhanced_logger.logger.info("=" * 80)
    enhanced_logger.logger.info("[SYSTEM] 系统环境信息")
    enhanced_logger.logger.info("=" * 80)
    enhanced_logger.logger.info(f"操作系统: {platform.system()} {platform.release()}")
    enhanced_logger.logger.info(f"Python版本: {platform.python_version()}")
    enhanced_logger.logger.info(f"CPU核心数: {psutil.cpu_count()}")
    enhanced_logger.logger.info(f"内存总量: {psutil.virtual_memory().total / (1024**3):.1f} GB")
    enhanced_logger.logger.info(f"工作目录: {os.getcwd()}")
    enhanced_logger.logger.info("=" * 80)

def log_service_summary(services_info: dict):
    """记录服务摘要信息"""
    enhanced_logger.logger.info("=" * 80)
    enhanced_logger.logger.info("[CONFIG] 服务配置摘要")
    enhanced_logger.logger.info("=" * 80)
    
    for service_name, info in services_info.items():
        enhanced_logger.logger.info(f"服务名称: {service_name}")
        for key, value in info.items():
            enhanced_logger.logger.info(f"   {key}: {value}")
        enhanced_logger.logger.info("-" * 40)
    
    enhanced_logger.logger.info("=" * 80)

# 使用示例和测试
if __name__ == "__main__":
    # 测试日志功能
    print("🧪 测试增强版日志系统...")
    
    # 创建带logs目录的日志实例
    test_logger = EnhancedLogger("logs/test_runtime.log")
    
    # 记录系统信息
    import platform
    import psutil
    test_logger.logger.info("=" * 80)
    test_logger.logger.info("[SYSTEM] 系统环境信息")
    test_logger.logger.info("=" * 80)
    test_logger.logger.info(f"操作系统: {platform.system()} {platform.release()}")
    test_logger.logger.info(f"Python版本: {platform.python_version()}")
    test_logger.logger.info(f"CPU核心数: {psutil.cpu_count()}")
    test_logger.logger.info(f"内存总量: {psutil.virtual_memory().total / (1024**3):.1f} GB")
    test_logger.logger.info(f"工作目录: {os.getcwd()}")
    test_logger.logger.info("=" * 80)
    
    # 模拟各种日志场景
    test_logger.log_startup_phase("初始化配置", "加载配置文件和服务设置")
    test_logger.log_service_start("Embedding API", "0.0.0.0", 5000)
    test_logger.log_service_start("Gradio WEB UI", "0.0.0.0", 7860)
    test_logger.log_health_check("API服务", "正常", 0.123)
    test_logger.log_model_operation("文本嵌入生成", "Qwen3-Embedding-4B", 32)
    test_logger.log_api_call("/v1/embeddings", "POST", 200, 0.456)
    test_logger.log_security_event("API密钥验证", "user_123", "192.168.1.100")
    test_logger.log_performance_metric("平均响应时间", 0.234, "秒")
    test_logger.log_shutdown_event()
    
    print(f"✅ 日志测试完成，详情请查看: {test_logger.log_file}")