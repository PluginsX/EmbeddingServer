# Qwen3-Embedding-4B 服务项目

## 项目概述
这是一个基于Qwen3-Embedding-4B模型的文本嵌入服务，提供完整的API接口和管理界面。

## 目录结构
```
EmbeddingServer/
├── app.py                    # 主Flask应用
├── config.py                 # 配置管理
├── model_manager.py          # 模型管理器
├── sqlite_api_key_manager.py # SQLite密钥管理
├── excel_style_key_management.py # Excel风格密钥管理面板
├── gradio_app.py             # Gradio Web界面
├── auto_start_all_services.py # 自动启动脚本
├── requirements.txt          # 依赖包列表
├── config.json              # JSON配置文件
├── api_keys.db              # SQLite数据库文件
├── logs/                    # 日志目录
├── models/                  # 模型缓存目录
├── client_examples/         # 客户端示例
└── docs/                    # 文档目录
    ├── API_SYSTEM_README.md
    ├── DEPLOYMENT_GUIDE.md
    └── GRADIO_README.md
```

## 快速开始

### 1. 环境准备
```bash
# 激活项目虚拟环境
.\env\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动服务
```bash
# 一键启动所有服务
python EmbeddingServer/auto_start_all_services.py
```

### 3. 访问服务
- **API服务**: http://localhost:5000
- **OpenAI兼容API**: http://localhost:5000/v1
- **Web界面**: http://localhost:7860  
- **密钥管理**: http://localhost:7863

## 核心功能

### API接口
- `/health` - 健康检查
- `/embed` - 文本嵌入生成
- `/models` - 模型信息
- `/stats` - 服务统计

### OpenAI兼容接口
- `/v1/embeddings` - 嵌入生成（完全兼容OpenAI格式）
- `/v1/models` - 模型列表
- `/v1/models/{model_id}` - 单个模型详情

### 密钥管理
提供完整的API密钥生成、管理和验证功能，支持：
- 密钥生成和撤销
- 用户权限管理
- 使用统计跟踪
- Excel风格管理界面

## 配置说明
主要配置项位于 `config.json` 文件中，包括：
- 服务端口和绑定地址
- 模型参数配置
- API密钥设置
- 日志级别控制

## 技术栈
- **后端**: Python + Flask
- **AI模型**: Qwen3-Embedding-4B (Sentence Transformers)
- **前端**: Gradio
- **数据库**: SQLite
- **依赖管理**: pip + virtual environment

## OpenAI兼容性
本服务完全兼容OpenAI Embedding API标准，支持：
- 标准OpenAI Python SDK调用
- 相同的请求/响应格式
- 支持的模型ID映射
- 完整的错误处理机制

详细文档请参考 [OpenAI兼容性文档](docs/OPENAI_COMPATIBILITY.md)