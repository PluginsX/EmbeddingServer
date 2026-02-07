#!/usr/bin/env python
"""
环境验证脚本
检查conda环境、依赖包和基本功能
"""

import sys
import os

def check_python_version():
    """检查Python版本"""
    print(f"Python版本: {sys.version}")
    return True

def check_conda_environment():
    """检查是否在正确的conda环境中"""
    env_name = os.environ.get('CONDA_DEFAULT_ENV', 'unknown')
    print(f"当前conda环境: {env_name}")
    return env_name == 'qwen3-embedding'

def check_dependencies():
    """检查关键依赖包"""
    dependencies = [
        'torch', 'sentence_transformers', 'flask', 
        'numpy', 'pandas', 'requests'
    ]
    
    missing = []
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"✅ {dep} - 已安装")
        except ImportError:
            print(f"❌ {dep} - 未安装")
            missing.append(dep)
    
    return len(missing) == 0

def check_cuda():
    """检查CUDA可用性"""
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        print(f"CUDA可用: {cuda_available}")
        if cuda_available:
            print(f"CUDA版本: {torch.version.cuda}")
            print(f"GPU数量: {torch.cuda.device_count()}")
            if torch.cuda.device_count() > 0:
                print(f"当前GPU: {torch.cuda.get_device_name(0)}")
        return cuda_available
    except ImportError:
        print("❌ PyTorch未安装")
        return False

def check_directories():
    """检查必要目录"""
    dirs = ['logs', 'models']
    all_exist = True
    
    for dir_path in dirs:
        if os.path.exists(dir_path):
            print(f"✅ {dir_path} - 目录存在")
        else:
            print(f"❌ {dir_path} - 目录不存在")
            all_exist = False
    
    return all_exist

def main():
    """主函数"""
    print("=== Qwen3-Embedding环境验证 ===\n")
    
    # 检查Python版本
    print("1. Python版本检查:")
    check_python_version()
    print()
    
    # 检查conda环境
    print("2. Conda环境检查:")
    in_correct_env = check_conda_environment()
    print()
    
    # 检查依赖
    print("3. 依赖包检查:")
    deps_ok = check_dependencies()
    print()
    
    # 检查CUDA
    print("4. CUDA检查:")
    cuda_ok = check_cuda()
    print()
    
    # 检查目录
    print("5. 目录检查:")
    dirs_ok = check_directories()
    print()
    
    # 总结
    print("=== 验证结果 ===")
    if in_correct_env and deps_ok and dirs_ok:
        print("✅ 环境配置基本正常")
        if cuda_ok:
            print("✅ CUDA可用，可以使用GPU加速")
        else:
            print("⚠️  CUDA不可用，将使用CPU运行")
        print("\n可以启动服务: python src/api/app.py")
    else:
        print("❌ 环境配置有问题，请检查上述错误")
    
    return in_correct_env and deps_ok and dirs_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)