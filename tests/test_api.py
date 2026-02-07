import requests
import json

# 测试API密钥
API_KEY = "sk-jyCD0IlQLj6kvXTEJMqi9loQlc1oRuxFhgm0un82TCTxFyg2"
BASE_URL = "http://127.0.0.1:5000"

def test_embeddings_api():
    """测试嵌入API"""
    url = f"{BASE_URL}/v1/embeddings"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    data = {
        "input": "Hello world",
        "model": "text-embedding-ada-002"
    }
    
    print("=== 测试嵌入API ===")
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"请求失败: {e}")

def test_models_api():
    """测试模型API"""
    url = f"{BASE_URL}/v1/models"
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }
    
    print("\n=== 测试模型API ===")
    try:
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"请求失败: {e}")

def test_without_auth():
    """测试无认证的请求"""
    url = f"{BASE_URL}/v1/embeddings"
    headers = {
        "Content-Type": "application/json"
    }
    data = {
        "input": "Hello world",
        "model": "text-embedding-ada-002"
    }
    
    print("\n=== 测试无认证请求 ===")
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_embeddings_api()
    test_models_api()
    test_without_auth()