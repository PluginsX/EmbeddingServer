#!/usr/bin/env python3
# 模型文件下载脚本
# 使用aria2c批量下载Qwen3-Embedding-4B模型文件

import os
import sys
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).absolute().parent
# 模型缓存目录
MODEL_CACHE_DIR = PROJECT_ROOT / "models" / "Qwen" / "Qwen3-Embedding-4B"
# 确保目录存在
MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)

# 模型文件列表（基于Hugging Face上Qwen3-Embedding-4B模型的文件结构）
MODEL_FILES = [
    "config.json",
    "model.safetensors",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "merges.txt",
    "special_tokens_map.json",
    "README.md",
    "sentencepiece.bpe.model",
    "quantization_config.json",
    "generation_config.json",
    "added_tokens.json",
    "config_sentence_transformers.json",
    "modules.json"
]

# 基础下载URL（使用Hugging Face镜像源）
BASE_URL = "https://hf-mirror.com/Qwen/Qwen3-Embedding-4B/resolve/main"

# 生成aria2c下载命令
aria2c_commands = []
for file_name in MODEL_FILES:
    url = f"{BASE_URL}/{file_name}"
    output_path = MODEL_CACHE_DIR / file_name
    aria2c_commands.append(f"{url}\n  out={file_name}")

# 写入aria2c输入文件
aria2c_input_file = PROJECT_ROOT / "model_downloads.txt"
with open(aria2c_input_file, "w", encoding="utf-8") as f:
    f.write("\n".join(aria2c_commands))

# 显示下载信息
print(f"模型缓存目录: {MODEL_CACHE_DIR}")
print(f"生成的aria2c输入文件: {aria2c_input_file}")
print(f"\n要下载的文件 ({len(MODEL_FILES)} 个):")
for file_name in MODEL_FILES:
    print(f"  - {file_name}")

print(f"\n使用以下命令开始下载:")
print(f"aria2c -i {aria2c_input_file} -d {MODEL_CACHE_DIR} --max-concurrent-downloads=5 --split=5 --max-connection-per-server=5")

# 询问是否立即开始下载
if len(sys.argv) > 1 and sys.argv[1] == "--download":
    print("\n开始下载...")
    os.system(f"aria2c -i {aria2c_input_file} -d {MODEL_CACHE_DIR} --max-concurrent-downloads=5 --split=5 --max-connection-per-server=5")
else:
    print("\n提示: 运行 'python download_model.py --download' 立即开始下载")
    print("或复制上面的命令到命令行执行")
