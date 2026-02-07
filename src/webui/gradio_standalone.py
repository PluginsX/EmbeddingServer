import gradio as gr
import requests
import json
import numpy as np
import time
from typing import List, Tuple, Dict, Any
import plotly.graph_objs as go
import plotly.express as px
from config import Config

class EmbeddingInterface:
    def __init__(self):
        self.api_base = f"http://{Config.HOST}:{Config.PORT}"
        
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
    
    def generate_embeddings(self, texts: List[str], dimension: int, batch_size: int, progress=gr.Progress()) -> Tuple[str, str, str]:
        """生成文本嵌入"""
        try:
            progress(0.1, desc="准备请求数据...")
            
            # 准备请求数据
            data = {
                "texts": texts,
                "dimension": dimension,
                "batch_size": batch_size
            }
            
            progress(0.3, desc="发送API请求...")
            
            # 发送请求
            response = requests.post(
                f"{self.api_base}/embed",
                json=data,
                timeout=300  # 5分钟超时
            )
            
            progress(0.7, desc="处理响应数据...")
            
            if response.status_code == 200:
                result = response.json()
                
                progress(0.9, desc="生成统计信息...")
                
                # 格式化输出
                embeddings_info = f"✅ 成功生成 {result['count']} 个文本的嵌入\n"
                embeddings_info += f"📏 维度: {result['dimension']}\n"
                embeddings_info += f"⏱️ 处理时间: {result['inference_time']} 秒\n"
                embeddings_info += f"📊 模型状态: {result['model_info'].get('status', 'unknown')}"
                
                # 生成嵌入向量的统计信息
                embeddings_array = np.array(result['embeddings'])
                stats_info = self._generate_embeddings_stats(embeddings_array)
                
                progress(1.0, desc="生成可视化...")
                
                # 生成可视化
                viz_html = self._generate_embeddings_visualization(embeddings_array, texts)
                
                return embeddings_info, stats_info, viz_html
                
            else:
                error_msg = f"❌ 请求失败 (状态码: {response.status_code})\n"
                error_msg += f"错误信息: {response.text}"
                return error_msg, "", ""
                
        except requests.exceptions.Timeout:
            error_msg = "❌ 请求超时，请检查服务状态或减少文本数量"
            return error_msg, "", ""
        except Exception as e:
            error_msg = f"❌ 发生错误: {str(e)}"
            return error_msg, "", ""
    
    def _generate_embeddings_stats(self, embeddings: np.ndarray) -> str:
        """生成嵌入向量统计信息"""
        if embeddings.size == 0:
            return "无数据"
        
        stats = []
        stats.append(f"📈 向量数量: {embeddings.shape[0]}")
        stats.append(f"📏 向量维度: {embeddings.shape[1]}")
        stats.append(f"🔢 数值范围: [{embeddings.min():.4f}, {embeddings.max():.4f}]")
        stats.append(f"📊 平均值: {embeddings.mean():.4f}")
        stats.append(f"📐 标准差: {embeddings.std():.4f}")
        
        # 计算向量间的相似度（如果有多个向量）
        if embeddings.shape[0] > 1:
            # 计算余弦相似度矩阵
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            normalized_embeddings = embeddings / norms
            similarity_matrix = np.dot(normalized_embeddings, normalized_embeddings.T)
            
            # 获取相似度统计
            similarity_scores = similarity_matrix[np.triu_indices_from(similarity_matrix, k=1)]
            if len(similarity_scores) > 0:
                stats.append(f"🔗 平均相似度: {similarity_scores.mean():.4f}")
                stats.append(f"🎯 最高相似度: {similarity_scores.max():.4f}")
                stats.append(f"📉 最低相似度: {similarity_scores.min():.4f}")
        
        return "\n".join(stats)
    
    def _generate_embeddings_visualization(self, embeddings: np.ndarray, texts: List[str]) -> str:
        """生成嵌入向量可视化"""
        try:
            if embeddings.shape[0] == 0:
                return "<p>无数据可视化</p>"
            
            # 如果向量维度大于2，使用PCA降维到2D
            if embeddings.shape[1] > 2:
                from sklearn.decomposition import PCA
                pca = PCA(n_components=2)
                embeddings_2d = pca.fit_transform(embeddings)
                explained_variance = pca.explained_variance_ratio_.sum()
            else:
                embeddings_2d = embeddings
                explained_variance = 1.0
            
            # 创建散点图
            fig = go.Figure()
            
            # 添加数据点
            fig.add_trace(go.Scatter(
                x=embeddings_2d[:, 0],
                y=embeddings_2d[:, 1],
                mode='markers+text',
                text=[f"文本{i+1}" for i in range(len(texts))],
                textposition="top center",
                marker=dict(
                    size=12,
                    color=range(len(texts)),
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="文本索引")
                ),
                name="嵌入向量"
            ))
            
            # 更新布局
            fig.update_layout(
                title=f"文本嵌入向量可视化 (解释方差: {explained_variance:.2%})",
                xaxis_title="维度 1",
                yaxis_title="维度 2",
                hovermode='closest'
            )
            
            # 如果只有两个向量，添加连线显示相似度
            if embeddings.shape[0] == 2:
                fig.add_trace(go.Scatter(
                    x=embeddings_2d[:, 0],
                    y=embeddings_2d[:, 1],
                    mode='lines',
                    line=dict(color='red', dash='dash'),
                    showlegend=False
                ))
            
            return fig.to_html(include_plotlyjs='cdn')
            
        except Exception as e:
            return f"<p>可视化生成失败: {str(e)}</p>"
    
    def calculate_similarity(self, text1: str, text2: str, dimension: int) -> str:
        """计算两个文本的相似度"""
        try:
            result = self.generate_embeddings([text1, text2], dimension, 2)
            
            if result[0].startswith("✅"):
                # 从完整结果中提取嵌入向量
                # 这里需要重新调用API获取原始数据
                data = {
                    "texts": [text1, text2],
                    "dimension": dimension,
                    "batch_size": 2
                }
                
                response = requests.post(f"{self.api_base}/embed", json=data, timeout=60)
                if response.status_code == 200:
                    embeddings = np.array(response.json()['embeddings'])
                    
                    # 计算余弦相似度
                    vec1, vec2 = embeddings[0], embeddings[1]
                    similarity = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                    
                    return f"🔗 文本相似度: {similarity:.4f}\n📈 相似度百分比: {similarity*100:.2f}%"
                else:
                    return "计算失败"
            else:
                return result[0]
                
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
            <p>强大的文本嵌入生成工具，支持多种维度输出和实时可视化</p>
        </div>
        """)
        
        # 状态监控区域
        with gr.Row():
            with gr.Column(scale=1):
                health_status = gr.JSON(label="🏥 服务状态", visible=False)
                model_info = gr.JSON(label="🤖 模型信息", visible=False)
                system_stats = gr.JSON(label="📊 系统统计", visible=False)
                
                # 刷新按钮
                refresh_btn = gr.Button("🔄 刷新状态", variant="secondary")
                
                # 自动刷新状态
                def refresh_all_status():
                    health = interface.get_health_status()
                    model = interface.get_model_info()
                    stats = interface.get_system_stats()
                    
                    return (
                        gr.JSON(value=health, visible=True),
                        gr.JSON(value=model, visible=True),
                        gr.JSON(value=stats, visible=True)
                    )
                
                refresh_btn.click(refresh_all_status, outputs=[health_status, model_info, system_stats])
                app.load(refresh_all_status, outputs=[health_status, model_info, system_stats])
        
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
                        gr.Markdown("### 📊 生成结果")
                        with gr.Tabs():
                            with gr.Tab("📋 基本信息"):
                                embeddings_info = gr.Textbox(
                                    label="嵌入信息",
                                    lines=6,
                                    interactive=False
                                )
                            
                            with gr.Tab("📈 统计数据"):
                                embeddings_stats = gr.Textbox(
                                    label="统计信息",
                                    lines=8,
                                    interactive=False
                                )
                            
                            with gr.Tab("🎨 可视化"):
                                embeddings_viz = gr.HTML(
                                    label="向量可视化",
                                    value="<p>等待生成嵌入...</p>"
                                )
                
                # 绑定生成函数
                def generate_embeddings_with_progress(texts, dim, batch):
                    if not texts.strip():
                        return "❌ 请输入文本", "", ""
                    
                    # 分割文本
                    text_list = [line.strip() for line in texts.split('\n') if line.strip()]
                    
                    if not text_list:
                        return "❌ 没有有效的文本", "", ""
                    
                    if len(text_list) > Config.MAX_BATCH_SIZE:
                        return f"❌ 文本数量超过最大限制 ({Config.MAX_BATCH_SIZE})", "", ""
                    
                    # 生成嵌入
                    return interface.generate_embeddings(text_list, dim, batch)
                
                generate_btn.click(
                    generate_embeddings_with_progress,
                    inputs=[text_input, dimension, batch_size],
                    outputs=[embeddings_info, embeddings_stats, embeddings_viz]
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
        
        # 页脚
        gr.HTML("""
        <div style="text-align: center; padding: 20px; color: #666;">
            <p>🚀 Qwen3-Embedding-4B 文本嵌入服务 | 基于 Gradio 构建</p>
            <p>💡 提示：请确保Flask API服务运行在 {}</p>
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
        debug=False,
        css="""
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
        """
    )
