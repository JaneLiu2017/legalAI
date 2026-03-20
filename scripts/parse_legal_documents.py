#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
法律条文解析工具
支持从 PDF 和 TXT 格式的法律文档中提取结构化数据
"""

import os
import re
import json
from typing import List, Dict, Optional
import argparse

import pdfplumber


def read_pdf_file(file_path: str) -> str:
    """读取 PDF 文件内容"""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        raise Exception(f"读取 PDF 文件失败: {e}")


def read_txt_file(file_path: str) -> str:
    """读取 TXT 文件内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        # 尝试其他编码
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
        except Exception as e:
            raise Exception(f"读取 TXT 文件失败: {e}")
    except Exception as e:
        raise Exception(f"读取 TXT 文件失败: {e}")


def extract_articles(text: str, law_name: str) -> List[Dict]:
    """
    从法律文本中提取条文
    支持多种条文格式，如：
    - 第二百三十四条
    - 第234条
    - 第1条
    - 第一条
    """
    articles = []

    # 匹配条文格式：第 + 数字/中文数字 + 条
    # 例如：第二百三十四条、第234条、第一条、第1条
    pattern = r'第([一二三四五六七八九十百千万\d]+)条[。\s]'

    matches = list(re.finditer(pattern, text))

    for i, match in enumerate(matches):
        article_num = match.group(1)
        start_pos = match.start()

        # 找到条文内容的开始位置（跳过条号）
        content_start = match.end()

        # 找到条文内容的结束位置（下一个条号或文件结尾）
        if i + 1 < len(matches):
            content_end = matches[i + 1].start()
        else:
            content_end = len(text)

        # 提取条文内容
        content = text[content_start:content_end].strip()

        # 清理内容（去除空行和多余空格）
        content = '\n'.join([line.strip() for line in content.split('\n') if line.strip()])

        if content:  # 只添加有内容的条文
            articles.append({
                "条号": f"第{article_num}条",
                "条款": content
            })

    return articles


def extract_articles_from_directory(directory: str) -> Dict[str, List[Dict]]:
    """
    从目录中的所有法律文件提取条文
    支持文件命名格式：法律名称.pdf 或 法律名称.txt
    """
    result = {}

    if not os.path.exists(directory):
        raise Exception(f"目录不存在: {directory}")

    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)

        # 跳过子目录
        if not os.path.isfile(filepath):
            continue

        # 检查文件扩展名
        if filename.lower().endswith('.pdf'):
            text = read_pdf_file(filepath)
            law_name = os.path.splitext(filename)[0]
            articles = extract_articles(text, law_name)
            if articles:
                result[law_name] = articles

        elif filename.lower().endswith('.txt'):
            text = read_txt_file(filepath)
            law_name = os.path.splitext(filename)[0]
            articles = extract_articles(text, law_name)
            if articles:
                result[law_name] = articles

    return result


def save_to_json(data: Dict, output_path: str):
    """保存为 JSON 文件"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ 已保存到: {output_path}")


def generate_keywords_prompt(article: Dict, law_name: str) -> str:
    """生成用于提取关键词的 Prompt"""
    return f"""请分析以下法律条文，提取 3-5 个最关键的关键词，用于法律检索。

法律名称：{law_name}
条号：{article['条号']}
条款内容：
{article['条款']}

请只返回关键词列表，用英文逗号分隔，例如：
故意伤害, 伤害, 殴打, 人身伤害

关键词："""


def generate_keywords_with_llm(articles_data: Dict):
    """使用 LLM 自动生成关键词"""
    print("⏳ 正在使用 LLM 生成关键词...")
    print("提示：首次运行可能需要安装依赖，请稍候...")

    try:
        from langchain_core.messages import HumanMessage, SystemMessage
        from coze_coding_dev_sdk import LLMClient
        from coze_coding_utils.runtime_ctx.context import new_context

        ctx = new_context(method="extract_keywords")
        client = LLMClient(ctx=ctx)

        for law_name, articles in articles_data.items():
            print(f"\n📄 正在处理: {law_name} ({len(articles)} 条)")

            for i, article in enumerate(articles, 1):
                if '关键词' in article and article['关键词']:
                    print(f"  ⏭️  第 {i}/{len(articles)} 条（已有关键词）")
                    continue

                print(f"  ⏳  第 {i}/{len(articles)} 条...")

                prompt = generate_keywords_prompt(article, law_name)

                messages = [
                    SystemMessage(content="你是专业的法律文本分析专家，擅长从法律条文中提取关键词。"),
                    HumanMessage(content=prompt)
                ]

                try:
                    response = client.invoke(
                        messages=messages,
                        model="doubao-seed-1-8-251228",
                        temperature=0.3,
                        max_completion_tokens=100
                    )

                    # 提取关键词（处理可能的 list 类型响应）
                    if isinstance(response.content, list):
                        text_content = " ".join(item.get("text", "") for item in response.content if isinstance(item, dict))
                    else:
                        text_content = response.content

                    keywords = [kw.strip() for kw in text_content.split(',') if kw.strip()]
                    article['关键词'] = keywords
                    print(f"      ✅ 关键词: {', '.join(keywords)}")

                except Exception as e:
                    print(f"      ❌ 生成关键词失败: {e}")
                    article['关键词'] = []

        print("\n✅ 关键词生成完成！")

    except ImportError as e:
        print(f"❌ 无法导入 LLM 模块: {e}")
        print("提示：关键词将为空，后续可手动添加或重新运行此脚本")
    except Exception as e:
        print(f"❌ 生成关键词时出错: {e}")


def main():
    parser = argparse.ArgumentParser(description='法律条文解析工具')
    parser.add_argument('-d', '--directory', default='assets/law_documents',
                        help='法律文件所在目录（默认: assets/law_documents）')
    parser.add_argument('-o', '--output', default='assets/legal_articles.json',
                        help='输出 JSON 文件路径（默认: assets/legal_articles.json）')
    parser.add_argument('--no-keywords', action='store_true',
                        help='不使用 LLM 生成关键词（关键词将为空）')

    args = parser.parse_args()

    print("=" * 60)
    print("📚 法律条文解析工具")
    print("=" * 60)

    # 1. 提取条文
    print(f"\n📂 正在从目录读取法律文件: {args.directory}")
    try:
        articles_data = extract_articles_from_directory(args.directory)

        total_articles = sum(len(articles) for articles in articles_data.values())
        print(f"✅ 成功提取 {len(articles_data)} 部法律，共 {total_articles} 条条文")

        for law_name, articles in articles_data.items():
            print(f"   - {law_name}: {len(articles)} 条")

    except Exception as e:
        print(f"❌ 提取条文失败: {e}")
        return

    # 2. 生成关键词（可选）
    if not args.no_keywords:
        generate_keywords_with_llm(articles_data)
    else:
        print("\n⚠️  跳过关键词生成（关键词将为空）")

    # 3. 保存结果
    print(f"\n💾 正在保存到: {args.output}")
    save_to_json(articles_data, args.output)

    # 4. 统计信息
    print("\n" + "=" * 60)
    print("📊 解析统计")
    print("=" * 60)
    print(f"法律文件数量: {len(articles_data)}")
    print(f"条文总数: {total_articles}")
    print(f"输出文件: {args.output}")
    print("\n✅ 解析完成！")


if __name__ == "__main__":
    main()
