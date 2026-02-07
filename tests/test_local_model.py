import os
import sys
sys.path.append('.')

# 设置HF_HOME环境变量
os.environ['HF_HOME'] = './models'

print("Environment variables:")
print(f"HF_HOME: {os.environ.get('HF_HOME')}")

from sentence_transformers import SentenceTransformer
import time

print("\nTesting model loading with cache...")
start_time = time.time()

try:
    # 直接指定本地路径
    local_model_path = './models/models--Qwen--Qwen3-Embedding-4B/snapshots/5cf2132abc99cad020ac570b19d031efec650f2b'
    
    print(f"Loading from local path: {local_model_path}")
    model = SentenceTransformer(local_model_path)
    
    elapsed = time.time() - start_time
    print(f"✅ Model loaded successfully in {elapsed:.2f} seconds")
    
    # 测试编码
    test_texts = ["Hello world", "你好世界"]
    print(f"\nTesting encoding {len(test_texts)} texts...")
    embeddings = model.encode(test_texts)
    print(f"✅ Encoding successful, shape: {embeddings.shape}")
    
except Exception as e:
    elapsed = time.time() - start_time
    print(f"❌ Error after {elapsed:.2f} seconds: {e}")
    import traceback
    traceback.print_exc()