#!/usr/bin/env python3
"""
环境变量设置脚本
"""

import os
import sys

def main():
    print("=" * 50)
    print("环境变量设置")
    print("=" * 50)
    
    # 检查当前环境变量
    current_key = os.getenv('OPENROUTER_API_KEY')
    if current_key:
        print(f"当前 OPENROUTER_API_KEY: {current_key[:10]}...")
    else:
        print("当前 OPENROUTER_API_KEY: 未设置")
    
    # 提示用户输入
    print("\n请输入您的 OpenRouter API 密钥:")
    print("(如果不想设置，直接按回车跳过)")
    
    api_key = input("API 密钥: ").strip()
    
    if api_key:
        # 设置环境变量
        os.environ['OPENROUTER_API_KEY'] = api_key
        print(f"✅ API 密钥已设置: {api_key[:10]}...")
        
        # 创建 .env 文件
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(f'OPENROUTER_API_KEY={api_key}\n')
        print("✅ .env 文件已创建")
    else:
        print("跳过 API 密钥设置")
    
    print("\n" + "=" * 50)
    print("下一步:")
    print("1. 运行: python simple_test.py (测试基本 API)")
    print("2. 运行: python start.py (启动完整服务)")
    print("=" * 50)

if __name__ == "__main__":
    main() 