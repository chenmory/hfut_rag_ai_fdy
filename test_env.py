#!/usr/bin/env python3
"""
环境变量测试脚本
"""

import os

def main():
    print("=" * 50)
    print("环境变量检查")
    print("=" * 50)
    
    # 检查 API 密钥
    api_key = os.getenv('OPENROUTER_API_KEY')
    if api_key:
        print("✅ OPENROUTER_API_KEY: 已设置")
        print(f"   密钥前10位: {api_key[:10]}...")
    else:
        print("❌ OPENROUTER_API_KEY: 未设置")
    
    # 检查向量数据库文件
    vector_db_path = "hfut_vector_db"
    if os.path.exists(vector_db_path):
        print("✅ 向量数据库文件夹: 存在")
        files = os.listdir(vector_db_path)
        print(f"   文件数量: {len(files)}")
        for file in files:
            print(f"   - {file}")
    else:
        print("❌ 向量数据库文件夹: 不存在")
    
    # 检查 Python 依赖
    try:
        import flask
        print("✅ Flask: 已安装")
    except ImportError:
        print("❌ Flask: 未安装")
    
    try:
        import langchain
        print("✅ LangChain: 已安装")
    except ImportError:
        print("❌ LangChain: 未安装")
    
    try:
        import faiss
        print("✅ FAISS: 已安装")
    except ImportError:
        print("❌ FAISS: 未安装")
    
    print("=" * 50)

if __name__ == "__main__":
    main() 