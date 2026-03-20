import json
import os
from langchain.tools import tool
from typing import List, Dict
from langchain.tools import ToolRuntime


def _load_legal_articles() -> Dict:
    """加载本地法律条文数据库"""
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    data_path = os.path.join(workspace_path, "assets/legal_articles.json")
    
    with open(data_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def _match_keywords(case_description: str, article_keywords: List[str]) -> int:
    """匹配案情描述中的关键词，返回匹配数量"""
    match_count = 0
    for keyword in article_keywords:
        if keyword in case_description:
            match_count += 1
    return match_count


def _search_articles_by_keywords(case_description: str) -> List[Dict]:
    """根据案情关键词搜索相关法律条文"""
    legal_data = _load_legal_articles()
    results = []
    
    for law_name, articles in legal_data.items():
        for article in articles:
            match_count = _match_keywords(case_description, article["关键词"])
            if match_count > 0:
                results.append({
                    "法律": law_name,
                    "条号": article["条号"],
                    "条款": article["条款"],
                    "匹配关键词数": match_count
                })
    
    # 按匹配度排序
    results.sort(key=lambda x: x["匹配关键词数"], reverse=True)
    return results[:5]  # 返回匹配度最高的5条


@tool
def search_legal_articles(case_description: str, runtime: ToolRuntime = None) -> str:
    """
    根据案情描述查询相关的法律条文。
    
    Args:
        case_description: 案情描述，应包含案件的关键信息，如行为类型、涉及人员、后果等
        
    Returns:
        相关法律条文的列表，包含法律名称、条号、条款内容
    """
    try:
        if not case_description or not case_description.strip():
            return "请提供详细的案情描述，以便查询相关的法律条文。"
        
        # 搜索相关的法律条文
        results = _search_articles_by_keywords(case_description)
        
        if not results:
            return "根据案情描述，未在法律数据库中找到匹配的法律条文。请尝试提供更详细的案情信息，或确认案件类型是否在数据库范围内。"
        
        # 格式化输出结果
        output = f"根据案情描述「{case_description}」，找到以下相关法律条文：\n\n"
        for i, result in enumerate(results, 1):
            output += f"## {i}. {result['法律']} - {result['条号']}\n"
            output += f"{result['条款']}\n"
            output += f"（匹配度：{result['匹配关键词数']} 个关键词）\n\n"
        
        return output
        
    except FileNotFoundError:
        return "错误：法律条文数据库文件不存在，请联系管理员。"
    except json.JSONDecodeError:
        return "错误：法律条文数据库文件格式错误，请联系管理员。"
    except Exception as e:
        return f"查询法律条文时发生错误：{str(e)}"
