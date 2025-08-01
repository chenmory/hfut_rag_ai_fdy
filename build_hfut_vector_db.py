import os
import logging
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_hfut_documents(input_folder="hfut_comprehensive_content"):
    """加载HFUT文档"""
    documents = []
    
    # 遍历文件夹中的所有txt文件
    for filename in os.listdir(input_folder):
        if filename.endswith('.txt'):
            file_path = os.path.join(input_folder, filename)
            
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                # 创建Document对象
                doc = Document(
                    page_content=content,
                    metadata={
                        "source": filename,
                        "file_path": file_path,
                        "category": filename.split('_')[0] if '_' in filename else "其他"
                    }
                )
                documents.append(doc)
                logger.info(f"加载文档: {filename}")
                
            except Exception as e:
                logger.error(f"加载文档失败 {filename}: {e}")
    
    logger.info(f"总共加载了 {len(documents)} 个文档")
    return documents

def split_documents(documents, chunk_size=1000, chunk_overlap=200):
    """分割文档为小块"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
    )
    
    split_docs = text_splitter.split_documents(documents)
    logger.info(f"文档分割完成，共生成 {len(split_docs)} 个文本块")
    return split_docs

def build_vector_database(split_docs, output_dir="hfut_vector_db"):
    """构建向量数据库"""
    logger.info("正在初始化嵌入模型...")
    embedding_model = HuggingFaceEmbeddings(model_name="thenlper/gte-small")
    
    logger.info("正在构建向量数据库...")
    vectordb = FAISS.from_documents(split_docs, embedding_model)
    
    # 保存向量数据库
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    vectordb.save_local(output_dir)
    logger.info(f"向量数据库已保存到: {output_dir}")
    
    return vectordb

def main():
    """主函数"""
    logger.info("开始构建HFUT文档向量数据库...")
    
    # 1. 加载文档
    documents = load_hfut_documents()
    
    # 2. 分割文档
    split_docs = split_documents(documents)
    
    # 3. 构建向量数据库
    vectordb = build_vector_database(split_docs)
    
    logger.info("HFUT文档向量数据库构建完成！")

if __name__ == "__main__":
    main() 