#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
法律查询智能体 API 服务
提供 HTTP 接口供小程序调用
"""

import os
import sys
from datetime import datetime
from typing import Optional
import json

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# 添加项目路径到 sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.agent import build_agent
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.base import BaseCheckpointSaver

# 初始化 FastAPI 应用
app = FastAPI(
    title="法律查询智能体 API",
    description="为小程序提供法律条文查询服务",
    version="1.0.0"
)

# 配置 CORS（允许小程序跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局 Agent 实例
agent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化 Agent
    global agent
    print("🚀 正在初始化法律查询 Agent...")
    try:
        agent = build_agent()
        print("✅ Agent 初始化成功！")
    except Exception as e:
        print(f"❌ Agent 初始化失败: {e}")
        agent = None
    yield
    # 关闭时清理资源
    print("👋 应用关闭")


app.router.lifespan_context = lifespan


# ============ 数据模型 ============

class LegalQueryRequest(BaseModel):
    """法律查询请求"""
    case_description: str
    session_id: Optional[str] = None  # 会话ID，用于多轮对话


class LegalQueryResponse(BaseModel):
    """法律查询响应"""
    success: bool
    data: Optional[str] = None
    error: Optional[str] = None
    session_id: Optional[str] = None


class FeedbackRequest(BaseModel):
    """反馈提交请求"""
    user_case: Optional[str] = None  # 用户咨询的案情（可选）
    user_question: str  # 用户的问题或建议
    contact: Optional[str] = None  # 联系方式（可选）


class FeedbackResponse(BaseModel):
    """反馈提交响应"""
    success: bool
    message: str
    feedback_id: Optional[int] = None


# ============ API 接口 ============

@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "法律查询智能体 API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy" if agent else "unhealthy",
        "agent_ready": agent is not None
    }


@app.post("/api/query", response_model=LegalQueryResponse)
async def query_legal_articles(request: LegalQueryRequest):
    """
    法律条文查询接口

    Args:
        request: 包含案情描述的请求

    Returns:
        查询结果或错误信息
    """
    if not agent:
        raise HTTPException(status_code=503, detail="Agent 服务未就绪，请稍后重试")

    if not request.case_description or not request.case_description.strip():
        raise HTTPException(status_code=400, detail="案情描述不能为空")

    try:
        print(f"📥 收到查询请求: {request.case_description[:50]}...")

        # 创建消息
        message = HumanMessage(content=request.case_description)

        # 调用 Agent（使用异步接口）
        config = {"configurable": {"thread_id": request.session_id or "default"}}
        response = await agent.ainvoke({"messages": [message]}, config=config)

        # 提取响应内容
        if hasattr(response, 'messages') and response.messages:
            last_message = response.messages[-1]
            if hasattr(last_message, 'content'):
                result = last_message.content
            else:
                result = str(last_message)
        else:
            result = str(response)

        print(f"✅ 查询成功: {len(result)} 字符")

        return LegalQueryResponse(
            success=True,
            data=result,
            session_id=request.session_id
        )

    except Exception as e:
        print(f"❌ 查询失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@app.post("/api/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    提交用户反馈

    Args:
        request: 反馈内容

    Returns:
        提交结果
    """
    try:
        # 这里可以连接数据库存储反馈
        # 暂时先记录到日志文件
        feedback_data = {
            "user_case": request.user_case,
            "user_question": request.user_question,
            "contact": request.contact,
            "timestamp": datetime.now().isoformat(),
            "status": "pending"  # pending, processing, resolved
        }

        # 记录到文件（生产环境应该存入数据库）
        feedback_log_path = os.path.join(
            os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
            "assets/feedback_log.json"
        )

        # 读取现有反馈
        feedbacks = []
        if os.path.exists(feedback_log_path):
            try:
                with open(feedback_log_path, 'r', encoding='utf-8') as f:
                    feedbacks = json.load(f)
            except Exception:
                feedbacks = []

        # 添加新反馈
        feedbacks.append(feedback_data)

        # 保存反馈
        with open(feedback_log_path, 'w', encoding='utf-8') as f:
            json.dump(feedbacks, f, ensure_ascii=False, indent=2)

        feedback_id = len(feedbacks)

        print(f"📝 收到反馈 #{feedback_id}: {request.user_question[:50]}...")

        return FeedbackResponse(
            success=True,
            message="反馈提交成功，感谢您的建议！",
            feedback_id=feedback_id
        )

    except Exception as e:
        print(f"❌ 反馈提交失败: {e}")
        raise HTTPException(status_code=500, detail=f"反馈提交失败: {str(e)}")


@app.get("/api/feedbacks")
async def list_feedbacks():
    """
    获取所有反馈（管理员接口）

    Returns:
        反馈列表
    """
    try:
        feedback_log_path = os.path.join(
            os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
            "assets/feedback_log.json"
        )

        if not os.path.exists(feedback_log_path):
            return {"feedbacks": [], "total": 0}

        with open(feedback_log_path, 'r', encoding='utf-8') as f:
            feedbacks = json.load(f)

        return {
            "feedbacks": feedbacks,
            "total": len(feedbacks)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取反馈列表失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print("🚀 法律查询智能体 API 服务")
    print("=" * 60)

    # 运行服务器
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 开发模式，代码变更自动重启
        log_level="info"
    )
