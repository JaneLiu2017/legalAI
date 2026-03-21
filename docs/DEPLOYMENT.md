# 法律查询智能体小程序 - 部署指南

## 📋 项目概述

这是一个基于大语言模型的法律条文查询小程序，用户可以通过输入案情描述，快速获取相关的法律条文。同时提供反馈功能，方便用户提交问题和建议。

## 🏗️ 技术架构

```
小程序前端 (微信小程序)
         ↓
    FastAPI 后端
         ↓
  PostgreSQL 数据库
```

## 📦 部署步骤

### 1. 后端部署

#### 1.1 准备服务器

- 服务器配置：2核4G 以上
- 操作系统：Ubuntu 20.04 或 CentOS 7+
- Python 版本：3.9+

#### 1.2 安装依赖

```bash
# 克隆项目
git clone https://github.com/JaneLiu2017/legalAI.git
cd legalAI

# 安装 Python 依赖
pip install -r requirements.txt

# 安装 FastAPI 和 uvicorn
pip install fastapi uvicorn

# 安装 PostgreSQL 客户端
pip install psycopg-binary
```

#### 1.3 配置数据库

```bash
# 安装 PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# 创建数据库
sudo -u postgres psql
CREATE DATABASE legal_ai;
CREATE USER legal_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE legal_ai TO legal_user;
\q

# 导入表结构
psql -U legal_user -d legal_ai -f assets/feedback_table.sql
```

#### 1.4 配置环境变量

创建 `.env` 文件：

```env
# 数据库配置
DATABASE_URL=postgresql://legal_user:your_password@localhost/legal_ai

# API 配置
COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key
COZE_INTEGRATION_MODEL_BASE_URL=your_base_url
```

#### 1.5 启动服务

```bash
# 开发模式
cd src
python api_server.py

# 生产模式（使用 gunicorn）
pip install gunicorn
gunicorn api_server:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### 1.6 使用 systemd 管理服务（推荐）

创建服务文件 `/etc/systemd/system/legal-api.service`：

```ini
[Unit]
Description=Legal Query API Service
After=network.target

[Service]
User=your_user
WorkingDirectory=/path/to/legalAI/src
ExecStart=/usr/bin/gunicorn api_server:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
Restart=always
Environment=PYTHONPATH=/path/to/legalAI

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start legal-api
sudo systemctl enable legal-api
sudo systemctl status legal-api
```

### 2. 小程序部署

#### 2.1 修改配置

编辑 `miniprogram/app.js`，修改 API 地址：

```javascript
globalData: {
  userInfo: null,
  // 修改为你的服务器地址
  apiBaseUrl: 'https://your-domain.com'  // 生产环境必须使用 HTTPS
}
```

#### 2.2 注册微信小程序

1. 访问 [微信公众平台](https://mp.weixin.qq.com/)
2. 注册小程序账号
3. 获取 AppID

#### 2.3 使用微信开发者工具

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 导入项目（选择 `miniprogram` 目录）
3. 填入 AppID
4. 点击"上传"

#### 2.4 配置服务器域名

在微信公众平台配置服务器域名：

- request 合法域名：`https://your-domain.com`

#### 2.5 提交审核

1. 完善小程序信息
2. 提交审核
3. 审核通过后发布

### 3. 域名和 HTTPS 配置

#### 3.1 购买域名

- 推荐使用阿里云、腾讯云等
- 域名需要备案（中国大陆）

#### 3.2 配置 DNS 解析

将域名解析到你的服务器 IP

#### 3.3 配置 HTTPS（必需）

小程序要求必须使用 HTTPS：

```bash
# 安装 Nginx
sudo apt install nginx

# 申请 Let's Encrypt 免费证书
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com

# 配置 Nginx 反向代理
sudo nano /etc/nginx/sites-available/legal-api
```

Nginx 配置：

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

重启 Nginx：

```bash
sudo nginx -t
sudo systemctl restart nginx
```

## 🔧 API 接口文档

### 1. 法律查询接口

**接口**: `POST /api/query`

**请求参数**:
```json
{
  "case_description": "张三故意伤害李四",
  "session_id": "optional_session_id"
}
```

**响应**:
```json
{
  "success": true,
  "data": "查询结果...",
  "session_id": "session_id"
}
```

### 2. 提交反馈接口

**接口**: `POST /api/feedback`

**请求参数**:
```json
{
  "user_case": "用户咨询的案情（可选）",
  "user_question": "问题描述或建议",
  "contact": "联系方式（可选）"
}
```

**响应**:
```json
{
  "success": true,
  "message": "反馈提交成功",
  "feedback_id": 1
}
```

### 3. 获取反馈列表（管理员接口）

**接口**: `GET /api/feedbacks`

**响应**:
```json
{
  "feedbacks": [...],
  "total": 10
}
```

## 🔍 测试

### 测试后端 API

```bash
# 健康检查
curl http://your-domain.com/health

# 法律查询
curl -X POST http://your-domain.com/api/query \
  -H "Content-Type: application/json" \
  -d '{"case_description": "张三故意伤害李四"}'

# 提交反馈
curl -X POST http://your-domain.com/api/feedback \
  -H "Content-Type: application/json" \
  -d '{"user_question": "建议添加更多法律条文"}'
```

## 📊 监控和日志

### 查看服务日志

```bash
# systemd 服务日志
sudo journalctl -u legal-api -f

# Nginx 日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### 性能监控

可以使用 Prometheus + Grafana 进行监控

## 🚀 性能优化

1. **使用 CDN 加速静态资源**
2. **启用 Redis 缓存查询结果**
3. **使用负载均衡**
4. **数据库读写分离**

## 📝 维护

### 更新代码

```bash
cd /path/to/legalAI
git pull
pip install -r requirements.txt
sudo systemctl restart legal-api
```

### 备份数据库

```bash
# 备份
pg_dump -U legal_user legal_ai > backup.sql

# 恢复
psql -U legal_user legal_ai < backup.sql
```

## 🆘 常见问题

### 1. 小程序无法连接后端

- 检查域名是否配置 HTTPS
- 检查服务器防火墙是否开放 443 端口
- 检查 Nginx 配置是否正确

### 2. 查询速度慢

- 优化数据库索引
- 添加 Redis 缓存
- 使用更强大的服务器

### 3. 反馈数据丢失

- 确保数据库配置正确
- 定期备份数据库
- 检查磁盘空间

## 📞 技术支持

如有问题，请通过小程序反馈功能联系我们。

## 📄 许可证

MIT License
