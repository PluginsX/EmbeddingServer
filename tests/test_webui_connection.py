#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Web UI与API服务的连接
"""

import requests
import json

def test_api_connection():
    """测试API连接"""
    print("🔍 测试API服务连接...")
    
    url = "http://localhost:5000/v1/embeddings"
    headers = {
        "Authorization": "Bearer sk-internal-web-ui-key",
        "Content-Type": "application/json"
    }
    data = {
        "input": "Hello world test",
        "model": "text-embedding-ada-002"
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API连接成功!")
            print(f"模型: {result.get('model')}")
            print(f"维度: {len(result.get('data', [{}])[0].get('embedding', []))}")
            print(f"Token使用: {result.get('usage', {}).get('total_tokens')}")
            print("✅ Web UI应该可以正常使用了!")
            return True
        else:
            print(f"❌ API返回错误: {response.status_code}")
            print(f"错误内容: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

def test_health_check():
    """测试健康检查"""
    print("\n🏥 测试健康检查...")
    try:
        response = requests.get("http://localhost:5000/health", timeout=5)
        if response.status_code == 200:
            print("✅ API服务健康检查通过")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")

if __name__ == "__main__":
    print("🚀 Web UI服务连接测试")
    print("=" * 40)
    
    test_health_check()
    success = test_api_connection()
    
    if success:
        print("\n🎉 所有测试通过！")
        print("🌐 请访问 http://localhost:7860 使用Web UI")
    else:
        print("\n❌ 测试失败，请检查服务状态")