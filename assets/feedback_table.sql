-- 反馈系统数据库表设计
-- 用于存储用户提交的问题、建议和反馈

-- 创建反馈表
CREATE TABLE IF NOT EXISTS feedback (
    id SERIAL PRIMARY KEY,
    user_case TEXT,              -- 用户咨询的案情（可选）
    user_question TEXT NOT NULL,  -- 用户的问题或建议
    contact VARCHAR(255),         -- 联系方式（可选，如手机号、邮箱）
    status VARCHAR(50) DEFAULT 'pending',  -- 状态: pending(待处理), processing(处理中), resolved(已解决)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reply TEXT,                   -- 开发者回复
    replied_at TIMESTAMP          -- 回复时间
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_feedback_status ON feedback(status);
CREATE INDEX IF NOT EXISTS idx_feedback_created_at ON feedback(created_at);

-- 创建查询日志表（可选，用于分析用户行为）
CREATE TABLE IF NOT EXISTS query_logs (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255),      -- 会话ID
    case_description TEXT,        -- 用户输入的案情
    response_length INTEGER,      -- 响应长度
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_query_logs_session ON query_logs(session_id);
CREATE INDEX IF NOT EXISTS idx_query_logs_created_at ON query_logs(created_at);

-- 注释
COMMENT ON TABLE feedback IS '用户反馈表';
COMMENT ON TABLE query_logs IS '查询日志表';
