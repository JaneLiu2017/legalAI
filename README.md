# legalAI - 法律条款查询智能体

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![WeChat](https://img.shields.io/badge/WeChat-Miniprogram-brightgreen.svg)](https://developers.weixin.qq.com/miniprogram/dev/framework/)

## 📖 项目简介

法律条款查询智能体是一个基于大语言模型的法律助手，能够根据用户的案情描述，从本地法律条文数据库中快速检索并返回相关的法律条款。

**亮点功能**：
- 🚀 **智能检索**：基于关键词匹配 + LLM 自动生成关键词
- 📱 **小程序支持**：提供完整的小程序前端，随时随地查询
- 💬 **反馈系统**：用户可以提交问题和建议，帮助系统改进
- 📄 **灵活导入**：支持从 PDF/TXT 文件自动提取法律条文

## 🎯 主要功能

### 核心功能
- 🔍 **案情分析**：理解案情描述中的关键信息
- 📚 **条文检索**：从本地法律数据库中检索相关条文
- ⚖️ **法律解读**：结合案情解释法律条文的适用性

### 小程序功能
- 📱 **移动端查询**：在手机上随时查询法律条文
- 💬 **问题反馈**：遇到问题可以随时反馈给开发者
- 📊 **查询历史**：自动保存最近查询记录
- ❓ **常见问题**：内置 FAQ，快速解答常见疑问

## 🏗️ 项目结构

```
.
├── assets/
│   ├── legal_articles.json      # 法律条文数据库
│   ├── law_documents/           # 法律文档源文件（PDF/TXT）
│   └── feedback_log.json        # 反馈日志
├── config/
│   └── agent_llm_config.json    # Agent 配置文件
├── docs/                        # 文档
│   ├── DEPLOYMENT.md            # 完整部署指南
│   ├── QUICK_START.md           # 快速开始
│   └── API.md                   # API 接口文档
├── miniprogram/                 # 小程序前端
│   ├── pages/                   # 小程序页面
│   │   ├── index/               # 首页
│   │   ├── query/               # 查询页面
│   │   └── feedback/            # 反馈页面
│   ├── app.js                   # 小程序逻辑
│   └── app.json                 # 小程序配置
├── scripts/
│   └── parse_legal_documents.py # 法律文档解析工具
├── src/
│   ├── agents/
│   │   └── agent.py             # Agent 核心逻辑
│   ├── tools/
│   │   └── legal_search_tool.py # 法律查询工具
│   └── api_server.py            # FastAPI 服务器
└── requirements.txt             # 依赖包
```

## 🚀 快速开始

### 方式一：本地运行（Agent 模式）

```bash
# 运行流程
bash scripts/local_run.sh -m flow

# 运行节点
bash scripts/local_run.sh -m node -n node_name
```

### 方式二：API 服务模式

```bash
# 启动 FastAPI 服务
cd src
python api_server.py

# 服务将在 http://localhost:8000 启动
```

### 方式三：部署小程序

详见 [部署指南](docs/DEPLOYMENT.md)

## 📱 小程序部署

### 1. 启动后端服务

```bash
cd src
python api_server.py
```

### 2. 配置小程序

编辑 `miniprogram/app.js`，修改 API 地址：

```javascript
globalData: {
  apiBaseUrl: 'http://your-server-ip:8000'  // 修改为你的服务器地址
}
```

### 3. 使用微信开发者工具

1. 下载 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 导入 `miniprogram` 目录
3. 点击编译，即可预览

详细步骤请查看 [快速开始](docs/QUICK_START.md)

## 💡 使用示例

### 示例 1：故意伤害案件

**输入**：
```
张三故意伤害李四，将其打成轻伤，需要承担什么法律责任？
```

**输出**：
- 检索到《刑法》第二百三十四条
- 分析可能面临的刑事处罚和民事赔偿

### 示例 2：醉酒驾驶案件

**输入**：
```
王某醉酒后驾驶机动车，血液酒精含量为120mg/100ml
```

**输出**：
- 检索到《道路交通安全法》第九十一条
- 说明吊销驾照和刑事责任

### 示例 3：劳动合同纠纷

**输入**：
```
公司无故单方面解除劳动合同
```

**输出**：
- 检索到《劳动合同法》相关条文
- 提供维权建议

## 📚 扩展法律数据库

### 方式一：直接编辑 JSON

编辑 `assets/legal_articles.json`：

```json
{
  "法律名称": [
    {
      "条号": "第XXX条",
      "条款": "法律条款内容",
      "关键词": ["关键词1", "关键词2"]
    }
  ]
}
```

### 方式二：从 PDF/TXT 导入

```bash
# 1. 将法律文件放入 assets/law_documents/ 目录
# 支持 .pdf 和 .txt 格式

# 2. 运行解析工具
python3 scripts/parse_legal_documents.py

# 3. 工具会自动：
#    - 提取条文内容
#    - 使用 LLM 生成关键词
#    - 更新 legal_articles.json
```

## 🔌 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/query` | POST | 法律查询 |
| `/api/feedback` | POST | 提交反馈 |
| `/api/feedbacks` | GET | 获取反馈列表 |

详细 API 文档请查看 [API.md](docs/API.md)

## 🛠️ 技术栈

### 后端
- **大语言模型**：豆包 (doubao-seed-1-8-251228)
- **框架**：LangChain + LangGraph
- **Web 框架**：FastAPI
- **数据库**：PostgreSQL
- **语言**：Python 3.9+

### 小程序
- **框架**：微信小程序原生开发
- **UI**：WXML + WXSS
- **语言**：JavaScript

### 工具
- **PDF 解析**：pdfplumber
- **关键词生成**：LLM 自动生成
- **部署**：Nginx + Systemd

## 📊 性能优化

- ✅ 关键词匹配：O(n) 时间复杂度
- ✅ 滑动窗口：保留最近 20 轮对话
- ✅ 向量化存储：支持扩展为向量检索
- ✅ 缓存机制：可配置 Redis 缓存

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

## 📝 文档

- [部署指南](docs/DEPLOYMENT.md) - 完整的生产环境部署教程
- [快速开始](docs/QUICK_START.md) - 5 分钟快速上手
- [API 文档](docs/API.md) - 完整的 API 接口说明

## 🐛 常见问题

### Q: 小程序无法连接后端？

A: 检查以下几点：
1. 确保后端服务已启动
2. 检查 API 地址配置是否正确
3. 生产环境必须使用 HTTPS

### Q: 查询不到法律条文？

A: 可能原因：
1. 案情描述不够准确
2. 数据库未包含相关法律
3. 可以通过反馈功能添加新法律

### Q: 如何添加新的法律条文？

A: 有两种方式：
1. 直接编辑 `assets/legal_articles.json`
2. 将法律文件放入 `assets/law_documents/`，运行解析工具

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 📞 联系方式

- 提交 Issue
- 通过小程序反馈功能
- 发送邮件

## 🙏 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - 强大的 LLM 应用框架
- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的 Web 框架
- [微信小程序](https://developers.weixin.qq.com/miniprogram/dev/framework/) - 小程序开发平台

---

⭐ 如果这个项目对你有帮助，请给它一个 Star！
