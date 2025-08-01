from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from openai import OpenAI
import logging
import os
import json

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HfutRagAgent:
    def __init__(self):
        """初始化HFUT RAG代理"""
        logger.info("正在初始化嵌入模型...")
        self.embedding_model = HuggingFaceEmbeddings(model_name="thenlper/gte-small")
        
        # 加载HFUT文档的向量数据库
        logger.info("正在加载HFUT向量数据库...")
        self.vectordb = FAISS.load_local("hfut_vector_db", embeddings=self.embedding_model, allow_dangerous_deserialization=True)
        logger.info("HFUT向量数据库加载成功")
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )
    
    def retrieve_documents(self, query: str, k: int = 2) -> str:
        """检索相关文档"""
        logger.info(f"正在查询HFUT文档: {query}")
        results = self.vectordb.similarity_search(query, k=k)
        logger.info("查询完成")

        if not results:
            return "未找到相关文档"
        
        # 组合文档内容，限制长度
        combined_parts = []
        for i, result in enumerate(results):
            # 限制每个文档的内容长度
            content = result.page_content[:500] if len(result.page_content) > 500 else result.page_content
            source = result.metadata.get('source', '未知')
            combined_parts.append(f"文档{i+1}({source}): {content}")
        
        return "\n\n".join(combined_parts)
    
    def ask_question(self, question: str) -> str:
        """回答用户问题"""
        try:
            # 第一步：检索相关文档
            documents = self.retrieve_documents(question)
            
            # 第二步：使用简化的提示词生成答案
            prompt = f"""基于以下HFUT学生文档回答问题：

文档内容：
{documents}

问题：{question}

请简洁回答，格式：答案 + 【原文】相关文档片段"""

            # 调用API，使用较小的max_tokens
            response = self.client.chat.completions.create(
                model="deepseek/deepseek-chat",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,  # 大幅减少token使用
                temperature=0.7,
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"查询失败: {e}")
            return f"抱歉，查询失败: {str(e)}"

def main():
    """主函数 - 交互式问答"""
    print("=" * 60)
    print("合肥工业大学学生相关文档问答系统")
    print("=" * 60)
    print("系统已加载以下类别的文档：")
    print("- 学生申诉办法")
    print("- 学生奖励处罚办法") 
    print("- 学生奖学金助学金管理")
    print("- 学籍管理办法")
    print("=" * 60)
    
    # 初始化代理
    agent = HfutRagAgent()
    
    while True:
        try:
            # 获取用户问题
            question = input("\n请输入您的问题（输入 'quit' 退出）: ").strip()
            
            if question.lower() in ['quit', 'exit', '退出', 'q']:
                print("感谢使用！再见！")
                break
            
            if not question:
                print("请输入有效的问题。")
                continue
            
            print("\n正在查询中，请稍候...")
            
            # 获取答案
            answer = agent.ask_question(question)
            
            print("\n" + "=" * 60)
            print("答案：")
            print("=" * 60)
            print(answer)
            print("=" * 60)
            
        except KeyboardInterrupt:
            print("\n\n程序被用户中断。再见！")
            break
        except Exception as e:
            print(f"\n发生错误: {e}")
            print("请重试或输入 'quit' 退出。")

if __name__ == "__main__":
    main() 