import gradio as gr
import requests
import json
import time
from typing import List, Dict, Any, Tuple
from src.utils.config import Config

class EmbeddingInterface:
    def __init__(self):
        # 修复：使用实际的主机地址而不是0.0.0.0
        actual_host = "127.0.0.1" if Config.HOST == "0.0.0.0" else Config.HOST
        self.api_base = f"http://{actual_host}:{Config.PORT}"
        
    def get_health_status(self) -> Dict[str, Any]:
        """获取服务健康状态"""
        try:
            response = requests.get(f"{self.api_base}/health", timeout=5)
            return response.json()
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        try:
            response = requests.get(f"{self.api_base}/models", timeout=5)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_system_stats(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        try:
            response = requests.get(f"{self.api_base}/stats", timeout=5)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def generate_embeddings(self, text_content: str, dimension: int, batch_size: int) -> Tuple[str, str]:
        """生成文本嵌入并返回纯向量数据和状态信息（使用OpenAI兼容API）"""
        try:
            # 将整个输入作为单一文本处理
            # 注意：这里为了保持与OpenAI API兼容，我们发送单个文本
            data = {
                "input": text_content,
                "model": "text-embedding-ada-002",
                "dimensions": dimension
            }
            
            # 发送请求到OpenAI兼容API
            response = requests.post(
                f"{self.api_base}/v1/embeddings",
                json=data,
                headers={"Authorization": "Bearer sk-internal-web-ui-key"},
                timeout=300  # 5分钟超时
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # 纯向量数据（OpenAI格式）
                pure_vectors = str(result['data'][0]['embedding'])
                
                # 状态信息
                status_info = f"✅ 生成成功\n"
                status_info += f"📏 维度: {len(result['data'][0]['embedding'])}\n"
                status_info += f"🤖 模型: {result['model']}\n"
                status_info += f"📊 Token使用: {result['usage']['total_tokens']}\n"
                status_info += f"🔤 输入长度: {len(text_content)} 字符"
                
                return pure_vectors, status_info
                
            else:
                error_msg = f"❌ 请求失败 (状态码: {response.status_code})\n"
                try:
                    error_detail = response.json()
                    error_msg += f"错误信息: {error_detail.get('error', {}).get('message', 'Unknown error')}"
                except:
                    error_msg += f"错误信息: {response.text}"
                return "", error_msg
                
        except requests.exceptions.Timeout:
            error_msg = "❌ 请求超时，请检查服务状态或减少文本数量"
            return "", error_msg
        except Exception as e:
            error_msg = f"❌ 发生错误: {str(e)}"
            return "", error_msg
    
    # 删除统计信息生成函数，不再需要
    
    # 删除可视化函数，不再需要
    
    def calculate_similarity(self, text1: str, text2: str, dimension: int) -> str:
        """计算两个文本的相似度（使用OpenAI兼容API）"""
        try:
            # 为Web UI创建内部API密钥
            headers = {"Authorization": "Bearer sk-internal-web-ui-key"}
            
            # 获取第一个文本的嵌入
            data1 = {
                "input": text1,
                "model": "text-embedding-ada-002",
                "dimensions": dimension
            }
            response1 = requests.post(f"{self.api_base}/v1/embeddings", 
                                    json=data1, 
                                    headers=headers, 
                                    timeout=60)
            
            # 获取第二个文本的嵌入
            data2 = {
                "input": text2,
                "model": "text-embedding-ada-002",
                "dimensions": dimension
            }
            response2 = requests.post(f"{self.api_base}/v1/embeddings", 
                                    json=data2, 
                                    headers=headers, 
                                    timeout=60)
            
            if response1.status_code == 200 and response2.status_code == 200:
                import numpy as np  # 临时导入用于相似度计算
                embedding1 = np.array(response1.json()['data'][0]['embedding'])
                embedding2 = np.array(response2.json()['data'][0]['embedding'])
                
                # 计算余弦相似度
                similarity = np.dot(embedding1, embedding2) / (np.linalg.norm(embedding1) * np.linalg.norm(embedding2))
                
                return f"🔗 文本相似度: {similarity:.4f}\n📈 相似度百分比: {similarity*100:.2f}%\n📊 Token使用: {response1.json()['usage']['total_tokens'] + response2.json()['usage']['total_tokens']}"
            else:
                return f"❌ 获取嵌入失败: {response1.status_code}, {response2.status_code}"
                
        except Exception as e:
            return f"❌ 计算失败: {str(e)}"

# 创建界面实例
interface = EmbeddingInterface()

def create_gradio_interface():
    """创建Gradio界面"""
    
    # 自定义CSS样式
    css = """
    .container {
        max-width: 1200px;
        margin: 0 auto;
    }
    .header {
        text-align: center;
        padding: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .status-card {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    .success {
        background: #d4edda;
        border-color: #c3e6cb;
        color: #155724;
    }
    .warning {
        background: #fff3cd;
        border-color: #ffeaa7;
        color: #856404;
    }
    .error {
        background: #f8d7da;
        border-color: #f5c6cb;
        color: #721c24;
    }
    """
    
    with gr.Blocks(title="Qwen3-Embedding-4B 文本嵌入服务") as app:
        
        # 标题和介绍
        gr.HTML("""
        <div class="header">
            <h1>🤖 Qwen3-Embedding-4B 文本嵌入服务</h1>
            <p>直接显示原始向量数据的文本嵌入生成工具</p>
        </div>
        """)
        
        # 简化状态显示 - 只显示基本信息
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown(f"### 📡 服务信息\n- 地址: {Config.HOST}:{Config.PORT}\n- 模型: Qwen3-Embedding-4B\n- 支持维度: {Config.SUPPORTED_DIMENSIONS}")
        
        gr.Markdown("---")
        
        # 主要功能区域
        with gr.Tabs():
            
            # Tab 1: 文本嵌入生成
            with gr.TabItem("📝 文本嵌入生成"):
                with gr.Row():
                    with gr.Column(scale=2):
                        # 文本输入区域
                        gr.Markdown("### 📄 输入文本")
                        text_input = gr.Textbox(
                            label="文本内容",
                            placeholder="请输入要生成嵌入的文本，每行一个文本...",
                            lines=8,
                            value="Hello world\n你好世界\n机器学习很有趣"
                        )
                        
                        # 参数设置
                        gr.Markdown("### ⚙️ 参数设置")
                        with gr.Row():
                            dimension = gr.Dropdown(
                                choices=Config.SUPPORTED_DIMENSIONS,
                                value=Config.DEFAULT_DIMENSION,
                                label="📏 嵌入维度"
                            )
                            batch_size = gr.Slider(
                                minimum=1,
                                maximum=Config.MAX_BATCH_SIZE,
                                value=Config.BATCH_SIZE,
                                step=1,
                                label="📦 批处理大小"
                            )
                        
                        # 生成按钮
                        generate_btn = gr.Button("🚀 生成嵌入", variant="primary", size="lg")
                    
                    with gr.Column(scale=3):
                        # 结果展示区域
                        gr.Markdown("### 📊 向量数据结果")
                        embeddings_result = gr.Textbox(
                            label="纯向量数据",
                            lines=20,
                            interactive=False,
                            value="等待生成向量数据...\n请输入文本内容并点击生成按钮"
                        )
                        
                        # 底部状态栏
                        gr.Markdown("### 📈 生成状态")
                        status_result = gr.Textbox(
                            label="处理状态信息",
                            lines=6,
                            interactive=False,
                            value="准备就绪"
                        )
                        
                        # 进度条
                        progress = gr.Progress()
                
                # 绑定生成函数
                def generate_embeddings_simple(text_content, dim, batch):
                    if not text_content.strip():
                        return "", "❌ 请输入文本内容"
                    
                    if len(text_content) > 10000:  # 限制输入长度
                        return "", "❌ 文本内容过长，请减少输入"
                    
                    # 生成嵌入（整个文本作为单一输入）
                    vectors, status = interface.generate_embeddings(text_content, dim, batch)
                    return vectors, status
                
                generate_btn.click(
                    generate_embeddings_simple,
                    inputs=[text_input, dimension, batch_size],
                    outputs=[embeddings_result, status_result]
                )
            
            # Tab 2: 文本相似度计算
            with gr.TabItem("🔗 文本相似度"):
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### 📝 输入文本")
                        text1 = gr.Textbox(
                            label="文本 1",
                            placeholder="请输入第一个文本...",
                            lines=3,
                            value="机器学习是人工智能的一个分支"
                        )
                        text2 = gr.Textbox(
                            label="文本 2",
                            placeholder="请输入第二个文本...",
                            lines=3,
                            value="深度学习是机器学习的一个重要领域"
                        )
                        
                        similarity_dimension = gr.Dropdown(
                            choices=Config.SUPPORTED_DIMENSIONS,
                            value=Config.DEFAULT_DIMENSION,
                            label="📏 嵌入维度"
                        )
                        
                        similarity_btn = gr.Button("🔍 计算相似度", variant="primary")
                    
                    with gr.Column():
                        gr.Markdown("### 📊 相似度结果")
                        similarity_result = gr.Textbox(
                            label="相似度分析",
                            lines=6,
                            interactive=False
                        )
                
                similarity_btn.click(
                    interface.calculate_similarity,
                    inputs=[text1, text2, similarity_dimension],
                    outputs=[similarity_result]
                )
            
            # Tab 3: 批量处理
            with gr.TabItem("📦 批量处理"):
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### 📁 批量文本输入")
                        batch_file = gr.File(
                            label="上传文本文件",
                            file_types=[".txt"],
                            file_count="single"
                        )
                        
                        batch_dimension = gr.Dropdown(
                            choices=Config.SUPPORTED_DIMENSIONS,
                            value=Config.DEFAULT_DIMENSION,
                            label="📏 嵌入维度"
                        )
                        
                        batch_batch_size = gr.Slider(
                            minimum=1,
                            maximum=Config.MAX_BATCH_SIZE,
                            value=Config.BATCH_SIZE,
                            step=1,
                            label="📦 批处理大小"
                        )
                        
                        batch_btn = gr.Button("📊 批量处理", variant="primary")
                    
                    with gr.Column():
                        gr.Markdown("### 📈 批量结果")
                        batch_info = gr.Textbox(
                            label="处理信息",
                            lines=8,
                            interactive=False
                        )
                        batch_stats = gr.Textbox(
                            label="批量统计",
                            lines=6,
                            interactive=False
                        )
                
                def process_batch_file(file, dim, batch):
                    if file is None:
                        return "❌ 请上传文件", ""
                    
                    try:
                        # 读取文件内容
                        with open(file.name, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # 分割文本
                        texts = [line.strip() for line in content.split('\n') if line.strip()]
                        
                        if not texts:
                            return "❌ 文件中没有有效文本", ""
                        
                        if len(texts) > Config.MAX_BATCH_SIZE:
                            return f"❌ 文本数量超过限制 ({Config.MAX_BATCH_SIZE})", ""
                        
                        # 生成嵌入
                        result = interface.generate_embeddings(texts, dim, batch)
                        
                        if result[0].startswith("✅"):
                            batch_info = f"✅ 成功处理 {len(texts)} 个文本\n"
                            batch_info += f"📁 文件: {file.name}\n"
                            batch_info += result[0]
                            
                            return batch_info, result[1]
                        else:
                            return result[0], ""
                            
                    except Exception as e:
                        return f"❌ 文件处理失败: {str(e)}", ""
                
                batch_btn.click(
                    process_batch_file,
                    inputs=[batch_file, batch_dimension, batch_batch_size],
                    outputs=[batch_info, batch_stats]
                )
        
        # 页脚
        gr.HTML("""
        <div style="text-align: center; padding: 20px; color: #666;">
            <p>🚀 Qwen3-Embedding-4B 文本嵌入服务 | 基于 Flask + Gradio 构建</p>
            <p>💡 提示：服务运行在 {}</p>
        </div>
        """.format(f"{Config.HOST}:{Config.PORT}"))
    
    return app

if __name__ == "__main__":
    # 创建并启动Gradio界面
    app = create_gradio_interface()
    
    # 启动配置
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
        debug=False
    )
