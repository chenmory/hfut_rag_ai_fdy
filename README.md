# 合肥工业大学学生文档问答系统

基于 RAG (Retrieval-Augmented Generation) 技术的智能问答系统，专门用于回答合肥工业大学学生相关文档的问题。

## 🚀 快速开始

### 本地运行

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **设置环境变量**
   ```bash
   export OPENROUTER_API_KEY=your_api_key_here
   ```

3. **启动服务**
   ```bash
   python start.py
   ```

4. **访问应用**
   打开浏览器访问 `http://localhost:5000`

### 部署到 Vercel

1. **推送代码到 GitHub**
2. **在 Vercel 中导入项目**
3. **配置环境变量** `OPENROUTER_API_KEY`
4. **部署完成**

详细部署说明请查看 [部署说明.md](./部署说明.md)

## 📁 项目结构

```
rag/
├── api/
│   └── query.py          # Flask API 服务
├── hfut_rag_agent.py     # RAG 代理核心代码
├── hfut_vector_db/       # 向量数据库文件
├── index.html            # 前端页面
├── start.py              # 本地启动脚本
├── requirements.txt      # Python 依赖
├── vercel.json          # Vercel 配置
├── README.md            # 项目说明
└── 部署说明.md          # 部署指南
```

## 🎯 功能特性

- ✅ **智能问答**: 基于 RAG 技术，提供准确的学生文档信息
- ✅ **响应式设计**: 支持桌面和移动设备
- ✅ **实时状态检查**: 显示 API 服务状态
- ✅ **示例问题**: 提供常见问题的快速访问
- ✅ **错误处理**: 完善的错误提示和处理机制

## 📚 支持的文档类型

- 学生申诉办法
- 学生奖励处罚办法
- 学生奖学金助学金管理
- 学籍管理办法

## 🔧 API 接口

### 健康检查
```
GET /api/health
```

### 查询接口
```
POST /api/query
Content-Type: application/json

{
  "question": "如何申请奖学金？"
}
```

## 🛠️ 技术栈

- **后端**: Python, Flask, LangChain, FAISS
- **前端**: HTML, CSS, JavaScript
- **AI模型**: DeepSeek Chat (通过 OpenRouter)
- **向量数据库**: FAISS
- **部署**: Vercel

## 📝 使用示例

1. 打开网页应用
2. 在输入框中输入问题
3. 点击"提问"按钮
4. 查看 AI 生成的答案

## 🔑 环境变量

- `OPENROUTER_API_KEY`: OpenRouter API 密钥

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 📞 支持

如有问题，请查看 [部署说明.md](./部署说明.md) 中的故障排除部分。 