#!/usr/bin/env python3
"""
合肥工业大学学生文档问答系统 - 启动脚本
用于本地开发和测试
"""

import os
import sys
from api.query import app, init_agent

def main():
    """主函数"""
    print("=" * 60)
    print("合肥工业大学学生文档问答系统")
    print("=" * 60)
    print("正在启动服务...")
    
    # 检查环境变量
    if not os.getenv("OPENROUTER_API_KEY"):
        print("❌ 错误: 未设置 OPENROUTER_API_KEY 环境变量")
        print("请设置环境变量: export OPENROUTER_API_KEY=your_api_key")
        sys.exit(1)
    
    try:
        # 初始化代理
        print("正在初始化 RAG 代理...")
        init_agent()
        print("✅ RAG 代理初始化成功")
        
        # 启动服务器
        port = int(os.environ.get('PORT', 5000))
        print(f"🚀 服务启动在: http://localhost:{port}")
        print("按 Ctrl+C 停止服务")
        print("=" * 60)
        
        app.run(host='0.0.0.0', port=port, debug=False)
        
    except KeyboardInterrupt:
        print("\n\n👋 服务已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 