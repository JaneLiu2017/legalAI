# 法律查询智能体 API 文档

## 基础信息

- **Base URL**: `https://your-domain.com`
- **Content-Type**: `application/json`
- **编码**: `UTF-8`

## 接口列表

### 1. 健康检查

检查服务是否正常运行。

**接口**: `GET /health`

**请求示例**:
```bash
curl http://localhost:8000/health
```

**响应示例**:
```json
{
  "status": "healthy",
  "agent_ready": true
}
```

### 2. 法律查询

根据案情描述查询相关法律条文。

**接口**: `POST /api/query`

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| case_description | string | 是 | 案情描述，最多500字 |
| session_id | string | 否 | 会话ID，用于多轮对话 |

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "case_description": "张三故意伤害李四，将其打成轻伤",
    "session_id": "session_123"
  }'
```

**响应示例** (成功):
```json
{
  "success": true,
  "data": "## 案情分析\n张三故意对李四实施伤害行为...",
  "session_id": "session_123"
}
```

**响应示例** (失败):
```json
{
  "success": false,
  "error": "查询失败: 案情描述不能为空"
}
```

**错误码**:

| HTTP 状态码 | 说明 |
|------------|------|
| 200 | 请求成功 |
| 400 | 请求参数错误 |
| 500 | 服务器内部错误 |
| 503 | 服务未就绪 |

### 3. 提交反馈

用户提交问题或建议。

**接口**: `POST /api/feedback`

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| user_case | string | 否 | 用户咨询的案情（可选） |
| user_question | string | 是 | 问题描述或建议，最多500字 |
| contact | string | 否 | 联系方式（手机号或邮箱） |

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_case": "查询故意伤害相关法律",
    "user_question": "希望能添加更多关于正当防卫的法律条文",
    "contact": "13800138000"
  }'
```

**响应示例** (成功):
```json
{
  "success": true,
  "message": "反馈提交成功，感谢您的建议！",
  "feedback_id": 1
}
```

**响应示例** (失败):
```json
{
  "success": false,
  "message": "反馈提交失败: 网络错误"
}
```

### 4. 获取反馈列表

获取所有反馈记录（管理员接口）。

**接口**: `GET /api/feedbacks`

**请求示例**:
```bash
curl http://localhost:8000/api/feedbacks
```

**响应示例**:
```json
{
  "feedbacks": [
    {
      "user_case": "查询故意伤害相关法律",
      "user_question": "希望能添加更多关于正当防卫的法律条文",
      "contact": "13800138000",
      "timestamp": "2024-03-20T10:30:00",
      "status": "pending"
    }
  ],
  "total": 1
}
```

## 数据模型

### LegalQueryRequest

```typescript
interface LegalQueryRequest {
  case_description: string;  // 案情描述
  session_id?: string;       // 会话ID
}
```

### LegalQueryResponse

```typescript
interface LegalQueryResponse {
  success: boolean;          // 是否成功
  data?: string;             // 查询结果
  error?: string;            // 错误信息
  session_id?: string;       // 会话ID
}
```

### FeedbackRequest

```typescript
interface FeedbackRequest {
  user_case?: string;        // 用户咨询的案情
  user_question: string;     // 问题描述
  contact?: string;          // 联系方式
}
```

### FeedbackResponse

```typescript
interface FeedbackResponse {
  success: boolean;          // 是否成功
  message: string;           // 提示信息
  feedback_id?: number;      // 反馈ID
}
```

## 使用示例

### Python

```python
import requests

# 法律查询
response = requests.post(
    'http://localhost:8000/api/query',
    json={
        'case_description': '张三故意伤害李四'
    }
)
result = response.json()
print(result['data'])

# 提交反馈
response = requests.post(
    'http://localhost:8000/api/feedback',
    json={
        'user_question': '希望能添加更多法律条文'
    }
)
print(response.json())
```

### JavaScript

```javascript
// 法律查询
fetch('http://localhost:8000/api/query', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    case_description: '张三故意伤害李四'
  })
})
.then(res => res.json())
.then(data => console.log(data));

// 提交反馈
fetch('http://localhost:8000/api/feedback', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    user_question: '希望能添加更多法律条文'
  })
})
.then(res => res.json())
.then(data => console.log(data));
```

### 小程序

```javascript
// 法律查询
wx.request({
  url: `${app.globalData.apiBaseUrl}/api/query`,
  method: 'POST',
  data: {
    case_description: '张三故意伤害李四'
  },
  success(res) {
    if (res.data.success) {
      console.log(res.data.data);
    }
  }
});

// 提交反馈
wx.request({
  url: `${app.globalData.apiBaseUrl}/api/feedback`,
  method: 'POST',
  data: {
    user_question: '希望能添加更多法律条文'
  },
  success(res) {
    if (res.data.success) {
      wx.showToast({ title: '提交成功' });
    }
  }
});
```

## 错误处理

所有错误响应都包含 `error` 字段：

```json
{
  "success": false,
  "error": "错误描述"
}
```

常见错误：

| 错误信息 | 原因 | 解决方案 |
|---------|------|---------|
| "Agent 服务未就绪" | Agent 未正确初始化 | 检查日志，重新启动服务 |
| "案情描述不能为空" | 未提供案情描述 | 确保传入 case_description |
| "查询失败" | 内部错误 | 检查服务器日志 |
| "网络错误" | 连接失败 | 检查网络和服务状态 |

## 性能优化建议

1. **启用缓存**: 对相同案情查询结果进行缓存
2. **异步处理**: 大量数据查询使用异步接口
3. **限流**: 防止恶意请求，建议每分钟不超过 60 次
4. **监控**: 监控 API 响应时间和错误率

## 安全建议

1. **HTTPS**: 生产环境必须使用 HTTPS
2. **认证**: 管理员接口需要添加认证
3. **限流**: 防止 API 滥用
4. **数据验证**: 严格验证所有输入参数
5. **日志**: 记录所有 API 调用便于审计

## 版本历史

### v1.0.0 (2024-03-20)

- 初始版本
- 支持法律查询
- 支持反馈提交
- 支持反馈列表查询

## 支持

如有问题，请通过以下方式联系：

- 提交 Issue
- 发送邮件
- 使用小程序反馈功能
