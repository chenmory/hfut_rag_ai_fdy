#!/usr/bin/env python3
"""
直接设置 API 密钥脚本
"""

import os

def main():
    # 您提供的 API 密钥
    api_key = "879d8c06868903688c2350c728968115c95c888570218109c29d7c8676c4638f"
    
    print("=" * 50)
    print("设置 API 密钥")
    print("=" * 50)
    
    # 设置环境变量
    os.environ['OPENROUTER_API_KEY'] = api_key
    print(f"✅ API 密钥已设置: {api_key[:10]}...")
    
    # 创建 .env 文件
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(f'OPENROUTER_API_KEY={api_key}\n')
    print("✅ .env 文件已创建")
    
    # 验证设置
    current_key = os.getenv('OPENROUTER_API_KEY')
    if current_key == api_key:
        print("✅ 环境变量设置成功")
    else:
        print("❌ 环境变量设置失败")
    
    print("\n" + "=" * 50)
    print("下一步:")
    print("1. 运行: python test_env.py (检查环境配置)")
    print("2. 运行: python simple_test.py (测试基本 API)")
    print("3. 运行: python start.py (启动完整服务)")
    print("=" * 50)

if __name__ == "__main__":
    main() 