#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
配置验证和展示工具
验证config.json配置并展示当前服务访问地址
"""

import json
import os
from config import Config

def load_json_config():
    """加载JSON配置文件"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")
        return None

def display_config_summary():
    """显示配置摘要"""
    print("📋 配置文件摘要")
    print("=" * 60)
    
    json_config = load_json_config()
    if not json_config:
        return
    
    # 显示JSON配置
    print("📄 config.json 配置:")
    print(f"   服务器地址: {json_config.get('server', {}).get('host', 'N/A')}")
    print(f"   API端口: {json_config.get('server', {}).get('port', 'N/A')}")
    print(f"   Web UI地址: {json_config.get('gradio', {}).get('host', 'N/A')}")
    print(f"   Web UI端口: {json_config.get('gradio', {}).get('port', 'N/A')}")
    print(f"   密钥管理地址: {json_config.get('key_management', {}).get('host', 'N/A')}")
    print(f"   密钥管理端口: {json_config.get('key_management', {}).get('port', 'N/A')}")
    
    print("\n🌐 访问URL配置:")
    external = json_config.get('access_urls', {}).get('external', {})
    local = json_config.get('access_urls', {}).get('local', {})
    print(f"   外部API服务: {external.get('api_service', 'N/A')}")
    print(f"   外部Web UI: {external.get('web_ui', 'N/A')}")
    print(f"   本地密钥管理: {local.get('key_management', 'N/A')}")
    
    print("\n🔧 实际运行配置 (Config类):")
    print(f"   服务器地址: {Config.HOST}")
    print(f"   API端口: {Config.PORT}")
    print(f"   Web UI地址: {Config.GRADIO_HOST}")
    print(f"   Web UI端口: {Config.GRADIO_PORT}")
    print(f"   密钥管理地址: {Config.KEY_MANAGEMENT_HOST}")
    print(f"   密钥管理端口: {Config.KEY_MANAGEMENT_PORT}")
    
    print("\n🔗 最终访问地址:")
    print(f"   [EXTERNAL] API服务: {Config.EXTERNAL_API_URL}")
    print(f"   [EXTERNAL] Web UI: {Config.EXTERNAL_WEB_UI_URL}")
    print(f"   [LOCAL] 密钥管理: {Config.LOCAL_KEY_MANAGEMENT_URL}")

def validate_consistency():
    """验证配置一致性"""
    print("\n🔍 配置一致性检查")
    print("=" * 60)
    
    json_config = load_json_config()
    if not json_config:
        return
    
    issues = []
    
    # 检查端口一致性
    json_api_port = json_config.get('server', {}).get('port')
    if json_api_port and json_api_port != Config.PORT:
        issues.append(f"API端口不一致: JSON={json_api_port}, 实际={Config.PORT}")
    
    json_gradio_port = json_config.get('gradio', {}).get('port')
    if json_gradio_port and json_gradio_port != Config.GRADIO_PORT:
        issues.append(f"Web UI端口不一致: JSON={json_gradio_port}, 实际={Config.GRADIO_PORT}")
    
    json_key_port = json_config.get('key_management', {}).get('port')
    if json_key_port and json_key_port != Config.KEY_MANAGEMENT_PORT:
        issues.append(f"密钥管理端口不一致: JSON={json_key_port}, 实际={Config.KEY_MANAGEMENT_PORT}")
    
    # 检查主机地址一致性
    json_server_host = json_config.get('server', {}).get('host')
    if json_server_host and json_server_host != Config.HOST:
        issues.append(f"服务器主机不一致: JSON={json_server_host}, 实际={Config.HOST}")
    
    # 显示检查结果
    if issues:
        print("❌ 发现配置不一致:")
        for issue in issues:
            print(f"   • {issue}")
    else:
        print("✅ 所有配置项一致")

def main():
    """主函数"""
    print("🚀 Embedding Server 配置验证工具")
    print("=" * 60)
    
    display_config_summary()
    validate_consistency()
    
    print("\n💡 使用说明:")
    print("1. 所有服务地址和端口现在统一在 config.json 中配置")
    print("2. 修改配置后重启服务使更改生效")
    print("3. 访问地址会自动从配置文件中读取")
    print("4. 支持内外网不同的访问地址配置")

if __name__ == "__main__":
    main()