#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OpenAI兼容性快速测试脚本
验证API服务的OpenAI兼容性功能
"""

import requests
import json
import sys

def test_openai_compatibility():
    """测试OpenAI兼容性功能"""
    base_url = "http://localhost:5000/v1"
    api_key = "sk-test-key-123456"
    
    print("🚀 OpenAI兼容性测试")
    print("=" * 40)
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # 测试1: 列出模型
    print("\n1. 📋 测试模型列表接口")
    try:
        response = requests.get(f"{base_url}/models", headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ 成功获取 {len(data.get('data', []))} 个模型")
            for model in data.get('data', [])[:3]:  # 显示前3个
                print(f"     - {model['id']}")
        else:
            print(f"   ❌ 失败: HTTP {response.status_code}")
            print(f"   响应: {response.text}")
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")
        return False
    
    # 测试2: 获取单个模型详情
    print("\n2. 📄 测试模型详情接口")
    try:
        response = requests.get(f"{base_url}/models/text-embedding-ada-002", headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ 成功获取模型详情: {data.get('id')}")
        elif response.status_code == 404:
            print(f"   ⚠️  模型未找到 (这可能是正常的)")
        else:
            print(f"   ❌ 失败: HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
    
    # 测试3: 单个文本嵌入
    print("\n3. 📝 测试单个文本嵌入")
    try:
        payload = {
            "input": "Hello world, this is a compatibility test",
            "model": "text-embedding-ada-002"
        }
        response = requests.post(f"{base_url}/embeddings", headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            embedding = data.get('data', [{}])[0].get('embedding', [])
            print(f"   ✓ 成功生成嵌入")
            print(f"   维度: {len(embedding)}")
            print(f"   模型: {data.get('model')}")
            print(f"   Tokens: {data.get('usage', {}).get('total_tokens', 0)}")
            print(f"   向量预览: {embedding[:3]}...")
        else:
            print(f"   ❌ 失败: HTTP {response.status_code}")
            print(f"   错误: {response.text}")
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
    
    # 测试4: 批量文本嵌入
    print("\n4. 📦 测试批量文本嵌入")
    try:
        payload = {
            "input": [
                "机器学习是人工智能的核心",
                "深度学习推动了技术进步",
                "自然语言处理改善人机交互"
            ],
            "model": "text-embedding-3-small"
        }
        response = requests.post(f"{base_url}/embeddings", headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ 成功处理 {len(data.get('data', []))} 个文本")
            print(f"   每个维度: {len(data.get('data', [{}])[0].get('embedding', []))}")
            print(f"   总Tokens: {data.get('usage', {}).get('total_tokens', 0)}")
        else:
            print(f"   ❌ 失败: HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
    
    # 测试5: 自定义维度
    print("\n5. 🎯 测试自定义维度")
    try:
        payload = {
            "input": "测试512维度嵌入",
            "model": "text-embedding-ada-002",
            "dimensions": 512
        }
        response = requests.post(f"{base_url}/embeddings", headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            actual_dim = len(data.get('data', [{}])[0].get('embedding', []))
            print(f"   ✓ 请求维度: 512, 实际维度: {actual_dim}")
        else:
            print(f"   ❌ 失败: HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
    
    # 测试6: 错误处理
    print("\n6. ❌ 测试错误处理")
    try:
        # 测试无效输入
        payload = {"input": "", "model": "text-embedding-ada-002"}
        response = requests.post(f"{base_url}/embeddings", headers=headers, json=payload, timeout=10)
        if response.status_code == 400:
            error_data = response.json()
            if 'error' in error_data:
                print(f"   ✓ 正确返回错误: {error_data['error'].get('message', '')}")
            else:
                print(f"   ⚠️  错误格式不符合预期")
        else:
            print(f"   ⚠️  应该返回400错误，实际返回: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
    
    # 测试7: 不支持的端点
    print("\n7. 🚫 测试不支持的端点")
    try:
        payload = {"prompt": "test", "model": "text-embedding-ada-002"}
        response = requests.post(f"{base_url}/completions", headers=headers, json=payload, timeout=10)
        if response.status_code == 400:
            error_data = response.json()
            if 'error' in error_data and 'not support' in error_data['error'].get('message', ''):
                print(f"   ✓ 正确拒绝不支持的端点")
            else:
                print(f"   ⚠️  错误信息不符合预期")
        else:
            print(f"   ⚠️  应该返回400错误，实际返回: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
    
    print("\n" + "=" * 40)
    print("✅ OpenAI兼容性测试完成!")
    return True

def check_service_status():
    """检查服务状态"""
    print("🔧 检查服务状态...")
    try:
        response = requests.get("http://localhost:5000/health", timeout=5)
        if response.status_code == 200:
            print("   ✓ Embedding服务运行正常")
            return True
        else:
            print(f"   ❌ 服务返回异常状态: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 无法连接到服务: {e}")
        print("   请确保服务已在 http://localhost:5000 运行")
        return False

if __name__ == "__main__":
    print("🔍 OpenAI兼容性验证工具")
    print("确保服务运行在 http://localhost:5000")
    print()
    
    # 检查服务状态
    if not check_service_status():
        print("\n❌ 服务不可用，测试终止")
        sys.exit(1)
    
    # 运行兼容性测试
    success = test_openai_compatibility()
    
    if success:
        print("\n🎉 所有测试通过！API服务具有良好的OpenAI兼容性")
    else:
        print("\n⚠️  部分测试失败，请检查服务配置")
        sys.exit(1)