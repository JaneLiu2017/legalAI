# 法律查询智能体小程序 - 快速开始

## 🚀 5 分钟快速部署

### 前提条件

- ✅ 拥有一台云服务器（2核4G以上）
- ✅ 已购买域名（可选，小程序必需）
- ✅ 已注册微信小程序账号

### 步骤 1：克隆项目

```bash
git clone https://github.com/JaneLiu2017/legalAI.git
cd legalAI
```

### 步骤 2：启动后端服务

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
cd src
python api_server.py
```

服务将在 `http://localhost:8000` 启动

### 步骤 3：测试 API

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"case_description": "张三故意伤害李四"}'
```

### 步骤 4：配置小程序

1. 用微信开发者工具打开 `miniprogram` 目录
2. 修改 `miniprogram/app.js` 中的 `apiBaseUrl`
3. 使用真机预览

## 📱 小程序开发

### 安装微信开发者工具

下载：https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html

### 导入项目

1. 点击 "+" 导入项目
2. 选择 `miniprogram` 目录
3. 填入 AppID
4. 点击导入

### 本地调试

1. 在微信开发者工具中点击"编译"
2. 点击"真机调试"在手机上测试

## 🔧 配置说明

### 环境变量

创建 `.env` 文件：

```env
# 数据库配置
DATABASE_URL=postgresql://user:password@localhost/dbname

# API 密钥
COZE_WORKLOAD_IDENTITY_API_KEY=your_key
COZE_INTEGRATION_MODEL_BASE_URL=your_url
```

### 修改法律数据库

编辑 `assets/legal_articles.json` 添加新的法律条文

或使用解析工具：

```bash
# 将法律文件放入 assets/law_documents/
python3 scripts/parse_legal_documents.py
```

## 📊 数据库初始化

```bash
# 安装 PostgreSQL
sudo apt install postgresql

# 创建数据库
sudo -u postgres psql
CREATE DATABASE legal_ai;
\q

# 导入表结构
psql -U postgres -d legal_ai -f assets/feedback_table.sql
```

## 🎯 主要功能

### 1. 法律查询

用户输入案情 → 系统匹配法律条文 → 返回查询结果

### 2. 反馈功能

用户提交问题/建议 → 存储到数据库 → 开发者查看

### 3. 查询历史

自动保存最近查询记录

## 📖 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/query` | POST | 法律查询 |
| `/api/feedback` | POST | 提交反馈 |
| `/api/feedbacks` | GET | 获取反馈列表 |

## 🐛 常见问题

### Q: 小程序无法连接后端？

A: 检查以下几点：
1. 确保后端服务已启动
2. 检查防火墙是否开放端口
3. 小程序必须使用 HTTPS

### Q: 查询不到法律条文？

A: 可能原因：
1. 案情描述不够准确
2. 数据库未包含相关法律
3. 可以通过反馈功能添加新法律

### Q: 如何添加新的法律条文？

A: 有两种方式：
1. 直接编辑 `assets/legal_articles.json`
2. 将法律文件放入 `assets/law_documents/`，运行解析工具

## 📚 文档

- [完整部署指南](DEPLOYMENT.md)
- [API 文档](API.md)
- [贡献指南](CONTRIBUTING.md)

## 💡 开发建议

1. 先在本地测试后端 API
2. 使用微信开发者工具调试小程序
3. 真机测试确保兼容性
4. 部署前进行性能优化

## 🚢 部署清单

- [ ] 服务器环境准备
- [ ] 数据库安装和配置
- [ ] 后端服务部署
- [ ] 域名购买和备案
- [ ] HTTPS 证书配置
- [ ] Nginx 反向代理配置
- [ ] 小程序开发和测试
- [ ] 小程序提交审核

## 📞 获取帮助

如有问题，请：
1. 查看部署文档
2. 提交 Issue
3. 通过小程序反馈功能联系我们

## 🎉 开始使用

祝你的法律查询小程序运行顺利！
