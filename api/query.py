from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import logging
import json
import traceback

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# 全局变量存储代理实例
agent = None

def init_agent():
    """初始化 RAG 代理"""
    global agent
    if agent is None:
        try:
            logger.info("正在初始化 HFUT RAG 代理...")
            
            # 检查环境变量
            if not os.getenv("OPENROUTER_API_KEY"):
                raise Exception("OPENROUTER_API_KEY 环境变量未设置")
            
            # 检查向量数据库
            if not os.path.exists("hfut_vector_db"):
                raise Exception("向量数据库文件夹不存在")
            
            from hfut_rag_agent import HfutRagAgent
            agent = HfutRagAgent()
            logger.info("HFUT RAG 代理初始化成功")
        except Exception as e:
            logger.error(f"初始化代理失败: {e}")
            logger.error(f"错误详情: {traceback.format_exc()}")
            raise

@app.route('/api/query', methods=['POST'])
def query():
    """处理查询请求"""
    try:
        # 确保代理已初始化
        if agent is None:
            init_agent()
        
        # 获取请求数据
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({'error': '请提供问题'}), 400
        
        question = data['question'].strip()
        if not question:
            return jsonify({'error': '问题不能为空'}), 400
        
        logger.info(f"收到查询: {question}")
        
        # 获取答案
        answer = agent.ask_question(question)
        
        logger.info("查询完成")
        
        return jsonify({
            'success': True,
            'answer': answer,
            'question': question
        })
        
    except Exception as e:
        logger.error(f"查询处理失败: {e}")
        logger.error(f"错误详情: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': f'查询处理失败: {str(e)}'
        }), 500

@app.route('/api/health', methods=['GET'])
def health():
    """健康检查端点"""
    try:
        # 检查环境变量
        api_key = os.getenv('OPENROUTER_API_KEY')
        api_key_status = "已设置" if api_key else "未设置"
        
        # 检查向量数据库
        vector_db_exists = os.path.exists("hfut_vector_db")
        vector_db_status = "存在" if vector_db_exists else "不存在"
        
        # 检查代理状态
        agent_status = "已初始化" if agent is not None else "未初始化"
        
        return jsonify({
            'status': 'healthy',
            'message': 'HFUT RAG API 服务运行正常',
            'details': {
                'api_key': api_key_status,
                'vector_db': vector_db_status,
                'agent': agent_status
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'健康检查失败: {str(e)}'
        }), 500

@app.route('/api/init', methods=['POST'])
def init():
    """手动初始化代理"""
    try:
        init_agent()
        return jsonify({
            'success': True,
            'message': '代理初始化成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'代理初始化失败: {str(e)}'
        }), 500

@app.route('/test', methods=['GET'])
def test_page():
    """测试页面"""
    with open('test_page.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/', methods=['GET'])
def index():
    """返回前端页面"""
    return '''
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>合肥工业大学学生文档问答系统</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                padding: 40px;
                max-width: 800px;
                width: 100%;
                max-height: 90vh;
                overflow-y: auto;
            }
            
            .header {
                text-align: center;
                margin-bottom: 30px;
            }
            
            .header h1 {
                color: #333;
                font-size: 2.5em;
                margin-bottom: 10px;
                background: linear-gradient(135deg, #667eea, #764ba2);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            
            .header p {
                color: #666;
                font-size: 1.1em;
            }
            
            .input-section {
                margin-bottom: 30px;
            }
            
            .input-group {
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
            }
            
            input[type="text"] {
                flex: 1;
                padding: 15px 20px;
                border: 2px solid #e1e5e9;
                border-radius: 10px;
                font-size: 16px;
                transition: border-color 0.3s ease;
            }
            
            input[type="text"]:focus {
                outline: none;
                border-color: #667eea;
            }
            
            button {
                padding: 15px 30px;
                background: linear-gradient(135deg, #667eea, #764ba2);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                cursor: pointer;
                transition: transform 0.2s ease;
                white-space: nowrap;
            }
            
            button:hover {
                transform: translateY(-2px);
            }
            
            button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            
            .loading {
                text-align: center;
                color: #666;
                font-style: italic;
            }
            
            .answer-section {
                background: #f8f9fa;
                border-radius: 15px;
                padding: 25px;
                border-left: 5px solid #667eea;
            }
            
            .answer-section h3 {
                color: #333;
                margin-bottom: 15px;
                font-size: 1.3em;
            }
            
            .answer-content {
                color: #555;
                line-height: 1.6;
                white-space: pre-wrap;
                font-size: 15px;
            }
            
            .error {
                background: #fee;
                border: 1px solid #fcc;
                color: #c33;
                padding: 15px;
                border-radius: 10px;
                margin-top: 20px;
            }
            
            .examples {
                background: #f0f4ff;
                border-radius: 10px;
                padding: 20px;
                margin-top: 20px;
            }
            
            .examples h4 {
                color: #333;
                margin-bottom: 10px;
            }
            
            .example-item {
                color: #666;
                margin: 5px 0;
                cursor: pointer;
                padding: 8px 12px;
                border-radius: 6px;
                transition: background-color 0.2s ease;
            }
            
            .example-item:hover {
                background: #e1e5e9;
            }
            
            .api-status {
                text-align: center;
                margin-bottom: 20px;
                padding: 10px;
                border-radius: 8px;
                font-size: 14px;
            }
            
            .api-status.online {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            
            .api-status.offline {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            
            .debug-info {
                background: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                padding: 15px;
                margin: 20px 0;
                font-size: 12px;
                color: #666;
            }
            
            @media (max-width: 600px) {
                .container {
                    padding: 20px;
                }
                
                .header h1 {
                    font-size: 2em;
                }
                
                .input-group {
                    flex-direction: column;
                }
                
                button {
                    width: 100%;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>合肥工业大学学生文档问答系统</h1>
                <p>基于 RAG 技术的智能问答系统，为您提供准确的学生相关文档信息</p>
            </div>
            
            <div id="apiStatus" class="api-status">
                正在检查服务状态...
            </div>
            
            <div id="debugInfo" class="debug-info" style="display: none;">
                <strong>调试信息:</strong>
                <div id="debugContent"></div>
            </div>
            
            <div class="input-section">
                <div class="input-group">
                    <input type="text" id="questionInput" placeholder="请输入您的问题，例如：如何申请奖学金？" />
                    <button onclick="askQuestion()" id="askButton">提问</button>
                </div>
                
                <div class="examples">
                    <h4>💡 示例问题：</h4>
                    <div class="example-item" onclick="setQuestion('如何申请国家奖学金？')">如何申请国家奖学金？</div>
                    <div class="example-item" onclick="setQuestion('学生违纪处分有哪些？')">学生违纪处分有哪些？</div>
                    <div class="example-item" onclick="setQuestion('转专业的条件和流程是什么？')">转专业的条件和流程是什么？</div>
                    <div class="example-item" onclick="setQuestion('学生申诉的程序是什么？')">学生申诉的程序是什么？</div>
                </div>
            </div>
            
            <div id="loading" class="loading" style="display: none;">
                正在查询中，请稍候...
            </div>
            
            <div id="answerSection" style="display: none;">
                <div class="answer-section">
                    <h3>📋 答案</h3>
                    <div id="answerContent" class="answer-content"></div>
                </div>
            </div>
            
            <div id="errorSection" style="display: none;">
                <div class="error" id="errorContent"></div>
            </div>
        </div>

        <script>
            // 检查 API 状态
            async function checkApiStatus() {
                const statusDiv = document.getElementById('apiStatus');
                const debugInfo = document.getElementById('debugInfo');
                const debugContent = document.getElementById('debugContent');
                
                try {
                    const response = await fetch('/api/health');
                    const data = await response.json();
                    
                    if (response.ok && data.status === 'healthy') {
                        statusDiv.textContent = '✅ 服务在线';
                        statusDiv.className = 'api-status online';
                        
                        // 显示调试信息
                        debugInfo.style.display = 'block';
                        debugContent.innerHTML = `
                            API密钥: ${data.details?.api_key || '未知'}<br>
                            向量数据库: ${data.details?.vector_db || '未知'}<br>
                            代理状态: ${data.details?.agent || '未知'}
                        `;
                    } else {
                        throw new Error(data.message || '服务响应异常');
                    }
                } catch (error) {
                    statusDiv.textContent = '❌ 服务离线 - ' + error.message;
                    statusDiv.className = 'api-status offline';
                    
                    // 显示调试信息
                    debugInfo.style.display = 'block';
                    debugContent.innerHTML = `错误: ${error.message}`;
                }
            }
            
            function setQuestion(question) {
                document.getElementById('questionInput').value = question;
            }
            
            async function askQuestion() {
                const questionInput = document.getElementById('questionInput');
                const askButton = document.getElementById('askButton');
                const loading = document.getElementById('loading');
                const answerSection = document.getElementById('answerSection');
                const errorSection = document.getElementById('errorSection');
                const answerContent = document.getElementById('answerContent');
                const errorContent = document.getElementById('errorContent');
                
                const question = questionInput.value.trim();
                
                if (!question) {
                    alert('请输入问题');
                    return;
                }
                
                // 显示加载状态
                askButton.disabled = true;
                loading.style.display = 'block';
                answerSection.style.display = 'none';
                errorSection.style.display = 'none';
                
                try {
                    const response = await fetch('/api/query', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ question: question })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        answerContent.textContent = data.answer;
                        answerSection.style.display = 'block';
                    } else {
                        errorContent.textContent = data.error || '查询失败';
                        errorSection.style.display = 'block';
                    }
                } catch (error) {
                    errorContent.textContent = '网络错误，请重试。请确保 API 服务正在运行。';
                    errorSection.style.display = 'block';
                } finally {
                    askButton.disabled = false;
                    loading.style.display = 'none';
                }
            }
            
            // 支持回车键提交
            document.getElementById('questionInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    askQuestion();
                }
            });
            
            // 页面加载时检查 API 状态
            window.addEventListener('load', checkApiStatus);
        </script>
    </body>
    </html>
    '''

# Vercel 函数入口点
def handler(request, context):
    """Vercel 函数入口点"""
    return app(request, context)

if __name__ == '__main__':
    # 初始化代理
    try:
        init_agent()
    except Exception as e:
        print(f"初始化失败: {e}")
        print("服务将在首次请求时尝试初始化")
    
    # 启动服务器
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False) 