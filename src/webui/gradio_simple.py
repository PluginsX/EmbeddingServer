import gradio as gr
import requests
import json
import time
from config import Config

class SimpleEmbeddingInterface:
    def __init__(self):
        self.api_base = f"http://{Config.HOST}:{Config.PORT}"
        
    def get_health_status(self):
        """获取服务健康状态"""
        try:
            response = requests.get(f"{self.api_base}/health", timeout=5)
            return response.json()
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def generate_embeddings(self, texts, dimension, batch_size):
        """生成文本嵌入"""
        try:
            if not texts.strip():
                return "❌ 请输入文本", ""
            
            # 分割文本
            text_list = [line.strip() for line in texts.split('\n') if line.strip()]
            
            if not text_list:
                return "❌ 没有有效的文本", ""
            
            # 准备请求数据
            data = {
                "texts": text_list,
                "dimension": dimension,
                "batch_size": batch_size
            }
            
            # 发送请求
            response = requests.post(
                f"{self.api_base}/embed",
                json=data,
                timeout=300
            )
            
            if response.status_code == 200:
                result = response.json()
                info = f"✅ 成功生成 {result['count']} 个文本的嵌入\n"
                info += f"📏 维度: {result['dimension']}\n"
                info += f"⏱️ 处理时间: {result['inference_time']} 秒"
                return info, json.dumps(result['embeddings'], indent=2)
            else:
                return f"❌ 请求失败: {response.status_code}", ""
                
        except Exception as e:
            return f"❌ 发生错误: {str(e)}", ""

# 创建界面实例
interface = SimpleEmbeddingInterface()

def create_simple_interface():
    """创建简化版Gradio界面"""
    
    with gr.Blocks(title="Qwen3-Embedding 简化版") as app:
        
        gr.Markdown("# 🤖 Qwen3-Embedding-4B 服务")
        gr.Markdown("简化版文本嵌入生成工具")
        
        with gr.Row():
            with gr.Column(scale=1):
                # 状态检查
                status_output = gr.JSON(label="服务状态")
                check_btn = gr.Button("检查服务状态")
                
                def check_status():
                    return interface.get_health_status()
                
                check_btn.click(check_status, outputs=status_output)
            
            with gr.Column(scale=2):
                # 文本输入
                text_input = gr.Textbox(
                    label="输入文本",
                    placeholder="每行输入一个文本...",
                    lines=6,
                    value="Hello world\n你好世界\n机器学习"
                )
                
                with gr.Row():
                    dimension = gr.Dropdown(
                        choices=Config.SUPPORTED_DIMENSIONS,
                        value=Config.DEFAULT_DIMENSION,
                        label="嵌入维度"
                    )
                    batch_size = gr.Slider(
                        minimum=1,
                        maximum=Config.MAX_BATCH_SIZE,
                        value=Config.BATCH_SIZE,
                        step=1,
                        label="批处理大小"
                    )
                
                generate_btn = gr.Button("生成嵌入", variant="primary")
                
                # 结果输出
                info_output = gr.Textbox(label="处理信息", lines=4)
                embeddings_output = gr.Textbox(label="嵌入向量", lines=10)
                
                generate_btn.click(
                    interface.generate_embeddings,
                    inputs=[text_input, dimension, batch_size],
                    outputs=[info_output, embeddings_output]
                )
        
        gr.Markdown("---")
        gr.Markdown("💡 提示：请确保后端Flask服务已在运行")
    
    return app

if __name__ == "__main__":
    app = create_simple_interface()
    app.launch(
        server_name="127.0.0.1",
        server_port=7861,  # 使用不同端口避免冲突
        share=False,
        show_error=True,
        debug=False
    )