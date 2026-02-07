# Qwen3-Embedding-4B 服务 API 文档

## 服务概览

Qwen3-Embedding-4B 服务提供高性能的文本嵌入功能，支持 OpenAI 兼容的 API 接口，可以轻松集成到现有系统中。

### 基础信息
- **服务端口**: 5000
- **基础URL**: `http://localhost:5000`
- **API基础路径**: `/v1` (OpenAI兼容) 和 `/` (原生API)
- **认证方式**: Bearer Token (API密钥)

## API规范

### 认证机制

所有API调用都需要在请求头中包含有效的API密钥：

```
Authorization: Bearer sk-xxxxxxxxxx
```

### API密钥管理

API密钥采用SQLite数据库存储，具有以下特性：
- 密钥格式: `sk-[字母数字组合48位]`
- 自动过期管理
- 使用统计追踪
- 支持按用户分组管理

## API端点

### 1. OpenAI兼容接口

#### POST /v1/embeddings - 文本嵌入生成

**描述**: 生成文本的向量嵌入表示

**请求头**:
```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**请求体**:
```json
{
  "input": "Hello world" // 或 ["text1", "text2", ...]
  "model": "text-embedding-ada-002", // 可选，默认值
  "encoding_format": "float", // 可选，支持 "float" 或 "base64"
  "dimensions": 1536, // 可选，期望输出维度
  "user": "user-123" // 可选，用户标识
}
```

**参数说明**:
- `input`: 要嵌入的文本，可以是字符串或字符串数组
- `model`: 模型ID，支持多种别名（见模型路由部分）
- `encoding_format`: 输出格式，当前仅支持 "float"
- `dimensions`: 期望的嵌入向量维度（512, 1024, 1536, 2048）
- `user`: 可选的用户标识符

**成功响应**:
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "index": 0,
      "embedding": [0.01, 0.02, 0.03, ...] // 嵌入向量
    }
  ],
  "model": "Qwen3-Embedding-4B",
  "usage": {
    "prompt_tokens": 5,
    "total_tokens": 5
  }
}
```

**错误响应**:
```json
{
  "error": {
    "message": "Error description",
    "type": "error_type",
    "param": null,
    "code": "error_code"
  }
}
```

#### GET /v1/models - 获取模型列表

**描述**: 获取可用的模型列表

**请求头**:
```
Authorization: Bearer YOUR_API_KEY
```

**成功响应**:
```json
{
  "object": "list",
  "data": [
    {
      "id": "text-embedding-ada-002",
      "object": "model",
      "created": 1677610602,
      "owned_by": "organization-owner"
    },
    {
      "id": "text-embedding-3-small",
      "object": "model",
      "created": 1677610602,
      "owned_by": "organization-owner"
    }
  ]
}
```

#### GET /v1/models/{model_id} - 获取模型详情

**描述**: 获取特定模型的详细信息

**请求头**:
```
Authorization: Bearer YOUR_API_KEY
```

**路径参数**:
- `model_id`: 模型ID

**成功响应**:
```json
{
  "id": "text-embedding-ada-002",
  "object": "model",
  "created": 1677610602,
  "owned_by": "organization-owner"
}
```

### 2. 原生API接口

#### GET / - 服务信息

**描述**: 获取服务基本信息和可用端点

**成功响应**:
```json
{
  "service": "Qwen3-Embedding-4B Server",
  "version": "1.0.0",
  "endpoints": {
    "GET /": "此信息页面",
    "GET /health": "健康检查",
    "GET /models": "列出可用模型",
    "GET /stats": "获取服务统计信息",
    "POST /embed": "生成文本嵌入"
  },
  "usage_example": {
    "embed": {
      "method": "POST",
      "url": "/embed",
      "body": {
        "texts": ["Hello world", "你好世界"],
        "dimension": 1536
      }
    }
  }
}
```

#### GET /health - 健康检查

**描述**: 检查服务健康状态

**成功响应**:
```json
{
  "status": "healthy",
  "service": "Qwen3-Embedding-4B",
  "model": {
    "model_name": "Qwen/Qwen3-Embedding-4B",
    "device": "cuda", // 或 "cpu"
    "max_seq_length": 512,
    "dimension": 1024,
    "status": "loaded"
  },
  "timestamp": 1703123456.789
}
```

#### POST /embed - 原生嵌入接口

**描述**: 生成文本嵌入（原生API）

**请求头**:
```
Content-Type: application/json
```

**请求体**:
```json
{
  "texts": ["Hello world", "你好世界"],
  "dimension": 1536,
  "batch_size": 32
}
```

**参数说明**:
- `texts`: 文本数组，最多支持64个文本
- `dimension`: 输出嵌入维度（512, 1024, 1536, 2048）
- `batch_size`: 批处理大小

**成功响应**:
```json
{
  "embeddings": [
    [0.01, 0.02, 0.03, ...],
    [0.04, 0.05, 0.06, ...]
  ],
  "dimension": 1536,
  "count": 2,
  "inference_time": 0.123,
  "model_info": {
    "model_name": "Qwen/Qwen3-Embedding-4B",
    "device": "cuda",
    "max_seq_length": 512,
    "dimension": 1024,
    "status": "loaded"
  }
}
```

#### GET /models - 模型信息

**描述**: 获取当前模型信息

**成功响应**:
```json
{
  "current_model": "Qwen/Qwen3-Embedding-4B",
  "supported_dimensions": [512, 1024, 1536, 2048],
  "default_dimension": 1024,
  "model_info": {
    "model_name": "Qwen/Qwen3-Embedding-4B",
    "device": "cuda",
    "max_seq_length": 512,
    "dimension": 1024,
    "status": "loaded"
  }
}
```

#### GET /stats - 服务统计

**描述**: 获取服务运行统计信息

**成功响应**:
```json
{
  "service": {
    "uptime": 1703123456.789,
    "version": "1.0.0"
  },
  "system": {
    "cpu_percent": 25.5,
    "memory_percent": 45.2,
    "memory_available": "35.1GB"
  },
  "model": {
    "model_name": "Qwen/Qwen3-Embedding-4B",
    "device": "cuda",
    "max_seq_length": 512,
    "dimension": 1024,
    "status": "loaded"
  },
  "gpu": {
    "memory_allocated": "2.1GB",
    "memory_reserved": "2.5GB",
    "utilization": "0%"
  }
}
```

## 模型路由系统

### 支持的模型ID

尽管实际使用Qwen3-Embedding-4B模型，但系统支持以下模型别名：

- `text-embedding-ada-002`
- `text-embedding-3-small`
- `text-embedding-3-large`
- `Qwen3-Embedding-4B`

### 维度支持

- **512**: 降维处理（取前512维）
- **1024**: 原生维度
- **1536**: 扩展处理（零填充至1536维）
- **2048**: 扩展处理（零填充至2048维）

## 通信协议

### 请求格式
- HTTP/1.1
- Content-Type: application/json
- 字符编码: UTF-8

### 响应格式
- Content-Type: application/json
- 字符编码: UTF-8
- 响应状态码: 200（成功）、4xx（客户端错误）、5xx（服务器错误）

### 错误码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 认证失败 |
| 404 | 资源未找到 |
| 429 | 请求过于频繁（限流） |
| 500 | 服务器内部错误 |

## 限制与配额

### 请求限制
- 最大批量大小: 64个文本
- 最大文本长度: 512个token
- 最大输出维度: 2048

### 认证限制
- 所有API端点（除/v1/completions和/v1/chat/completions外）都需要认证
- 内部Web UI使用特殊密钥 `sk-internal-web-ui-key`

## 客户端使用示例

### Python OpenAI SDK
```python
import openai

client = openai.OpenAI(
    base_url="http://localhost:5000/v1",
    api_key="your-api-key"
)

response = client.embeddings.create(
    input=["Hello world", "你好世界"],
    model="text-embedding-ada-002"
)

embeddings = [item.embedding for item in response.data]
print(f"生成了 {len(embeddings)} 个嵌入向量")
```

### cURL 示例
```bash
curl -X POST http://localhost:5000/v1/embeddings \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "input": ["Hello world", "你好世界"],
    "model": "text-embedding-ada-002",
    "dimensions": 1536
  }'
```

## 不支持的端点

以下端点已实现但返回不支持错误：
- `POST /v1/completions`
- `POST /v1/chat/completions`

这些端点返回400错误，提示"Embedding service does not support [endpoint] endpoint"。

## 配置选项

通过 `config.json` 文件可配置以下参数：

```json
{
  "server": {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": false
  },
  "model": {
    "name": "Qwen/Qwen3-Embedding-4B",
    "device": "auto",
    "max_length": 512,
    "normalize_embeddings": true,
    "cache_dir": "./models"
  },
  "embedding": {
    "dimensions": 1024,
    "batch_size": 32,
    "normalize": true
  },
  "logging": {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "embedding_server.log"
  }
}
```

## 故障排除

### 常见错误

1. **401 Unauthorized**: API密钥无效或已过期
2. **400 Bad Request**: 请求参数格式错误或缺失必要参数
3. **500 Internal Error**: 模型加载失败或其他内部错误
4. **Batch size too large**: 请求文本数量超过最大限制

### 性能优化建议

1. 合理使用批处理以提高吞吐量
2. 根据需要选择合适的嵌入维度
3. 使用GPU加速以获得更好的性能
4. 监控系统资源使用情况