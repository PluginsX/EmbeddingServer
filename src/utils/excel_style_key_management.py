import gradio as gr
import pandas as pd
from datetime import datetime
from src.auth.sqlite_api_key_manager import SQLiteAPIKeyManager

class ExcelStyleKeyManagement:
    """Excel风格的密钥管理面板"""
    
    def __init__(self):
        self.key_manager = SQLiteAPIKeyManager()
    
    def get_keys_as_dataframe(self) -> pd.DataFrame:
        """获取密钥数据作为DataFrame"""
        try:
            keys = self.key_manager.get_all_keys_with_full_tokens()
            if not keys:
                return pd.DataFrame(columns=['序号', '密钥ID', '用户ID', 'API密钥', '描述', '状态', '创建时间', '过期时间', '使用次数'])
            
            df_data = []
            for i, key in enumerate(keys, 1):
                status = "✅ 活跃" if key['is_active'] else "❌ 已撤销"
                df_data.append([
                    i,
                    key['key_id'],
                    key['user_id'],
                    key['api_key'],
                    key['description'] or "-",
                    status,
                    key['created_at'][:19],
                    key['expires_at'][:19],
                    key['usage_count']
                ])
            
            return pd.DataFrame(df_data, columns=['序号', '密钥ID', '用户ID', 'API密钥', '描述', '状态', '创建时间', '过期时间', '使用次数'])
            
        except Exception as e:
            print(f"获取密钥数据失败: {e}")
            return pd.DataFrame(columns=['序号', '密钥ID', '用户ID', 'API密钥', '描述', '状态', '创建时间', '过期时间', '使用次数'])
    
    def generate_key(self, user_id: str, description: str) -> str:
        """生成新密钥"""
        if not user_id.strip():
            return "❌ 用户ID不能为空"
        
        try:
            api_key, key_id = self.key_manager.generate_api_key(
                user_id=user_id.strip(),
                description=description.strip(),
                expires_days=365
            )
            return f"✅ 成功生成密钥!\n密钥ID: {key_id}\nAPI密钥: {api_key}"
        except Exception as e:
            return f"❌ 生成失败: {str(e)}"
    
    def create_interface(self):
        """创建Excel风格界面"""
        with gr.Blocks(title="Excel风格密钥管理") as interface:
            gr.Markdown("# 📊 Excel风格API密钥管理系统")
            gr.Markdown("📋 类似Excel的表格显示，支持排序和筛选")
            
            with gr.Tab("🔑 生成密钥"):
                with gr.Row():
                    user_id_input = gr.Textbox(label="用户ID", placeholder="请输入用户ID")
                    description_input = gr.Textbox(label="密钥描述", placeholder="可选的密钥描述")
                
                generate_btn = gr.Button("生成API密钥", variant="primary")
                generate_result = gr.Textbox(label="生成结果", interactive=False, lines=3)
                
                generate_btn.click(
                    fn=self.generate_key,
                    inputs=[user_id_input, description_input],
                    outputs=generate_result
                )
            
            with gr.Tab("📋 密钥表格"):
                with gr.Row():
                    refresh_btn = gr.Button("🔄 刷新表格")
                
                # Excel风格的表格显示
                keys_table = gr.Dataframe(
                    label="API密钥列表（Excel风格表格）",
                    headers=['序号', '密钥ID', '用户ID', 'API密钥', '描述', '状态', '创建时间', '过期时间', '使用次数'],
                    datatype=["str", "str", "str", "str", "str", "str", "str", "str", "str"],
                    interactive=False,  # 只读显示
                    wrap=True
                )
                
                # 表格说明
                gr.Markdown("""
                ### 📋 表格操作说明
                - **选择行**: 点击表格中的任意单元格可以选中整行
                - **复制密钥**: 选中包含API密钥的行后，可以手动Ctrl+C复制
                - **排序**: 点击列标题可以按该列排序
                - **滚动**: 表格内容超出显示区域时可以滚动查看
                """)
                
                refresh_btn.click(
                    fn=self.get_keys_as_dataframe,
                    outputs=keys_table
                )
                
                # 初始化显示
                interface.load(fn=self.get_keys_as_dataframe, outputs=keys_table)
            
            with gr.Tab("ℹ️ 使用帮助"):
                gr.Markdown("""
                ## 📊 Excel风格密钥管理使用指南
                
                ### 🔑 密钥生成
                1. 在"生成密钥"标签页填写用户ID和描述
                2. 点击"生成API密钥"按钮
                3. 生成的密钥会显示在结果框中
                
                ### 📋 密钥查看
                1. 切换到"密钥表格"标签页
                2. 表格会自动显示所有API密钥
                3. 支持按列排序和筛选查看
                
                ### 📋 密钥复制
                1. 在表格中找到需要的API密钥行
                2. 点击选中该行
                3. 按Ctrl+C复制选中的内容
                4. 或者右键选择复制选项
                
                ### ⚠️ 注意事项
                - 这是管理员专用面板，请妥善保管访问权限
                - API密钥一旦泄露请及时撤销
                - 建议定期检查密钥使用情况
                """)
        
        return interface

# 创建并启动Excel风格管理面板
if __name__ == "__main__":
    panel = ExcelStyleKeyManagement()
    interface = panel.create_interface()
    interface.launch(
        server_name="localhost",
        server_port=7867,
        share=False
    )