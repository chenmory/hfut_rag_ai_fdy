#!/usr/bin/env python3
"""
简化的 API 测试脚本
用于诊断服务问题
"""

import os
import sys
import requests
import json
from flask import Flask, jsonify

# 创建简单的测试 Flask 应用
app = Flask(__name__)

@app.route('/api/health', methods=['GET'])
def health():
    """健康检查端点"""
    return jsonify({
        'status': 'healthy',
        'message': '测试 API 服务运行正常'
    })

@app.route('/api/test', methods=['POST'])
def test():
    """测试端点"""
    return jsonify({
        'success': True,
        'message': '测试成功',
        'data': '这是一个测试响应'
    })

@app.route('/', methods=['GET'])
def index():
    """简单的前端页面"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>API 测试页面</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .status { padding: 10px; margin: 10px 0; border-radius: 5px; }
            .success { background: #d4edda; color: #155724; }
            .error { background: #f8d7da; color: #721c24; }
            button { padding: 10px 20px; margin: 5px; cursor: pointer; }
        </style>
    </head>
    <body>
        <h1>API 服务测试</h1>
        <div id="status">点击按钮测试 API</div>
        <button onclick="testHealth()">测试健康检查</button>
        <button onclick="testQuery()">测试查询接口</button>
        
        <script>
            async function testHealth() {
                const statusDiv = document.getElementById('status');
                try {
                    const response = await fetch('/api/health');
                    const data = await response.json();
                    statusDiv.innerHTML = '<div class="status success">✅ 健康检查成功: ' + JSON.stringify(data) + '</div>';
                } catch (error) {
                    statusDiv.innerHTML = '<div class="status error">❌ 健康检查失败: ' + error.message + '</div>';
                }
            }
            
            async function testQuery() {
                const statusDiv = document.getElementById('status');
                try {
                    const response = await fetch('/api/test', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ test: 'data' })
                    });
                    const data = await response.json();
                    statusDiv.innerHTML = '<div class="status success">✅ 查询测试成功: ' + JSON.stringify(data) + '</div>';
                } catch (error) {
                    statusDiv.innerHTML = '<div class="status error">❌ 查询测试失败: ' + error.message + '</div>';
                }
            }
        </script>
    </body>
    </html>
    '''

def main():
    """主函数"""
    print("=" * 50)
    print("API 服务测试")
    print("=" * 50)
    
    # 检查环境变量
    api_key = os.getenv('OPENROUTER_API_KEY')
    if api_key:
        print("✅ OPENROUTER_API_KEY: 已设置")
    else:
        print("❌ OPENROUTER_API_KEY: 未设置")
        print("请设置环境变量: export OPENROUTER_API_KEY=your_api_key")
    
    # 检查向量数据库
    if os.path.exists('hfut_vector_db'):
        print("✅ 向量数据库: 存在")
    else:
        print("❌ 向量数据库: 不存在")
    
    print("\n启动测试服务器...")
    print("访问: http://localhost:5000")
    print("按 Ctrl+C 停止")
    print("=" * 50)
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n服务已停止")

if __name__ == "__main__":
    main() 