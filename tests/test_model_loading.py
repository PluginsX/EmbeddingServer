import sys
sys.path.append('.')
from model_manager import model_manager
import time

print('Testing model loading with timeout...')
start_time = time.time()

try:
    result = model_manager.load_model()
    elapsed = time.time() - start_time
    print(f'Model load result: {result}')
    print(f'Time elapsed: {elapsed:.2f} seconds')
    if result:
        print('✅ Model loaded successfully')
        info = model_manager.get_model_info()
        print(f'Model info: {info}')
    else:
        print('❌ Model failed to load')
except Exception as e:
    elapsed = time.time() - start_time
    print(f'❌ Error occurred after {elapsed:.2f} seconds: {e}')