#!/usr/bin/env python3
"""
调试版本的启动脚本
"""

import os
import sys
import time

def main():
    print("=" * 60)
    print("调试启动脚本")
    print("=" * 60)
    
    try:
        # 检查环境变量
        api_key = os.getenv('OPENROUTER_API_KEY')
        if not api_key:
            print("❌ 错误: OPENROUTER_API_KEY 未设置")
            return
        
        print(f"✅ API 密钥: {api_key[:10]}...")
        
        # 检查向量数据库
        if not os.path.exists('hfut_vector_db'):
            print("❌ 错误: 向量数据库文件夹不存在")
            return
        
        print("✅ 向量数据库存在")
        
        # 导入必要的模块
        print("正在导入模块...")
        try:
            from api.query import app
            print("✅ Flask 应用导入成功")
        except Exception as e:
            print(f"❌ Flask 应用导入失败: {e}")
            return
        
        # 启动服务器
        print("正在启动服务器...")
        port = 5000
        
        print(f"🚀 服务将启动在: http://localhost:{port}")
        print("按 Ctrl+C 停止服务")
        print("=" * 60)
        
        # 启动服务器
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
        
    except KeyboardInterrupt:
        print("\n\n👋 服务已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 