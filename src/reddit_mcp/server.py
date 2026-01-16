"""
Reddit MCP Server主文件

提供Reddit数据访问的MCP服务器。
使用MCP Python SDK实现。
"""

import logging
from typing import Any
import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource
)

from .reddit_client import reddit_client
from .error_handlers import handle_reddit_error, format_error_response, log_tool_call
from .response_formatters import ResponseFormatter

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建MCP服务器实例
server = Server(
    name="reddit-mcp",
    version="1.0.0",
    description="Reddit数据访问服务 - 让AI助手访问Reddit帖子、评论、子版块和用户信息"
)


def create_tool_result(content: str) -> list[TextContent]:
    """
    创建MCP工具结果

    Args:
        content: 要返回的文本内容

    Returns:
        MCP TextContent列表
    """
    return [TextContent(type="text", text=content)]


def create_error_result(error_info: dict) -> list[TextContent]:
    """
    创建MCP错误结果

    Args:
        error_info: 错误信息字典

    Returns:
        MCP TextContent列表（格式化的错误信息）
    """
    error_text = format_error_response(error_info)
    return [TextContent(type="text", text=error_text)]


@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    列出所有可用的MCP工具

    Returns:
        工具定义列表
    """
    tools = [
        Tool(
            name="check_connection",
            description="检查Reddit API连接状态。验证你的Reddit凭证是否正确配置。",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_current_user",
            description="获取当前认证用户的详细信息，包括用户名、karma、注册时间等。不需要任何参数，自动使用已认证的用户。",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_user_karma",
            description=(
                "获取指定用户的karma明细，包括link karma和comment karma。"
                "如果不提供用户名，则返回当前认证用户的karma信息。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": "要查询的Reddit用户名（可选，默认为当前用户）"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="get_user_overview",
            description=(
                "获取用户的最近活动概览，包括最近的帖子和评论。"
                "如果不提供用户名，则返回当前认证用户的活动。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": "要查询的Reddit用户名（可选，默认为当前用户）"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回的活动数量（可选，默认为10，最大为100）",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "format": {
                        "type": "string",
                        "description": "输出格式：'json'或'markdown'（可选，默认为'markdown'）",
                        "enum": ["json", "markdown"],
                        "default": "markdown"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="get_subreddit_info",
            description=(
                "获取指定子版块的详细信息，包括描述、订阅者数量、活跃用户等。"
                "子版块名称不需要包含'r/'前缀。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "subreddit": {
                        "type": "string",
                        "description": "子版块名称（例如：'python', 'technology'）"
                    }
                },
                "required": ["subreddit"]
            }
        ),
        Tool(
            name="get_subreddit_posts",
            description=(
                "获取指定子版块的帖子列表。支持多种排序方式：hot（热门）、new（最新）、"
                "top（最佳）、rising（上升趋势）。可以指定返回数量和时间范围。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "subreddit": {
                        "type": "string",
                        "description": "子版块名称（例如：'python', 'technology'）"
                    },
                    "sort": {
                        "type": "string",
                        "description": "排序方式",
                        "enum": ["hot", "new", "top", "rising"],
                        "default": "hot"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回的帖子数量（默认为25，最大为100）",
                        "default": 25,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "time": {
                        "type": "string",
                        "description": "时间范围（仅对top排序有效）：hour、day、week、month、year、all",
                        "enum": ["hour", "day", "week", "month", "year", "all"],
                        "default": "day"
                    },
                    "format": {
                        "type": "string",
                        "description": "输出格式：'json'或'markdown'（默认为'markdown'）",
                        "enum": ["json", "markdown"],
                        "default": "markdown"
                    }
                },
                "required": ["subreddit"]
            }
        ),
        Tool(
            name="get_subreddit_rules",
            description=(
                "获取指定子版块的规则列表。每个子版块都有自己的社区规则。"
                "子版块名称不需要包含'r/'前缀。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "subreddit": {
                        "type": "string",
                        "description": "子版块名称（例如：'python', 'technology'）"
                    },
                    "format": {
                        "type": "string",
                        "description": "输出格式：'json'或'markdown'（默认为'markdown'）",
                        "enum": ["json", "markdown"],
                        "default": "markdown"
                    }
                },
                "required": ["subreddit"]
            }
        ),
        Tool(
            name="get_post_details",
            description=(
                "获取指定帖子的完整详情，包括标题、作者、内容、评分、评论数等。"
                "需要提供帖子的ID或完整URL。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {
                        "type": "string",
                        "description": "帖子ID（例如：'14xyz123'）或完整Reddit URL"
                    },
                    "detailed": {
                        "type": "boolean",
                        "description": "是否返回详细信息（包括完整内容、媒体链接等）",
                        "default": False
                    }
                },
                "required": ["post_id"]
            }
        ),
        Tool(
            name="get_post_comments",
            description=(
                "获取指定帖子的评论树。支持设置评论深度和返回数量。"
                "可以返回JSON或Markdown格式的评论。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {
                        "type": "string",
                        "description": "帖子ID（例如：'14xyz123'）或完整Reddit URL"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回的评论数量（默认为20，最大为100）",
                        "default": 20,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "max_depth": {
                        "type": "integer",
                        "description": "最大评论深度（默认为3，表示只获取前3层嵌套评论）",
                        "default": 3,
                        "minimum": 1,
                        "maximum": 10
                    },
                    "sort": {
                        "type": "string",
                        "description": "评论排序方式：best（最佳）、top（最高分）、new（最新）、controversial（争议）",
                        "enum": ["best", "top", "new", "controversial"],
                        "default": "best"
                    },
                    "format": {
                        "type": "string",
                        "description": "输出格式：'json'或'markdown'（默认为'markdown'）",
                        "enum": ["json", "markdown"],
                        "default": "markdown"
                    }
                },
                "required": ["post_id"]
            }
        ),
        Tool(
            name="search_posts",
            description=(
                "在整个Reddit上搜索帖子。支持搜索关键词、子版块等。"
                "可以限制搜索范围并设置返回数量。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词或查询语句"
                    },
                    "subreddit": {
                        "type": "string",
                        "description": "限制搜索的子版块（可选）"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回的搜索结果数量（默认为25，最大为100）",
                        "default": 25,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "sort": {
                        "type": "string",
                        "description": "排序方式：relevance（相关性）、new（最新）、top（热门）、comments（评论最多）",
                        "enum": ["relevance", "new", "top", "comments"],
                        "default": "relevance"
                    },
                    "time": {
                        "type": "string",
                        "description": "时间范围：hour、day、week、month、year、all",
                        "enum": ["hour", "day", "week", "month", "year", "all"],
                        "default": "all"
                    },
                    "format": {
                        "type": "string",
                        "description": "输出格式：'json'或'markdown'（默认为'markdown'）",
                        "enum": ["json", "markdown"],
                        "default": "markdown"
                    }
                },
                "required": ["query"]
            }
        )
    ]

    return tools


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """
    处理工具调用

    Args:
        name: 工具名称
        arguments: 工具参数

    Returns:
        工具执行结果（TextContent列表）
    """
    try:
        logger.info(f"调用工具: {name}，参数: {arguments}")

        # 3.3: 连接状态检查工具
        if name == "check_connection":
            return await tool_check_connection()

        # 用户信息工具（第四阶段实现）
        elif name == "get_current_user":
            return await tool_get_current_user()
        elif name == "get_user_karma":
            username = arguments.get("username")
            return await tool_get_user_karma(username)
        elif name == "get_user_overview":
            username = arguments.get("username")
            limit = arguments.get("limit", 10)
            format_type = arguments.get("format", "markdown")
            return await tool_get_user_overview(username, limit, format_type)

        # 子版块工具（第五阶段实现）
        elif name == "get_subreddit_info":
            subreddit = arguments.get("subreddit")
            return await tool_get_subreddit_info(subreddit)
        elif name == "get_subreddit_posts":
            subreddit = arguments.get("subreddit")
            sort = arguments.get("sort", "hot")
            limit = arguments.get("limit", 25)
            time = arguments.get("time", "day")
            format_type = arguments.get("format", "markdown")
            return await tool_get_subreddit_posts(subreddit, sort, limit, time, format_type)
        elif name == "get_subreddit_rules":
            subreddit = arguments.get("subreddit")
            format_type = arguments.get("format", "markdown")
            return await tool_get_subreddit_rules(subreddit, format_type)

        # 帖子和评论工具（第六阶段实现）
        elif name == "get_post_details":
            post_id = arguments.get("post_id")
            detailed = arguments.get("detailed", False)
            return await tool_get_post_details(post_id, detailed)
        elif name == "get_post_comments":
            post_id = arguments.get("post_id")
            limit = arguments.get("limit", 20)
            max_depth = arguments.get("max_depth", 3)
            sort = arguments.get("sort", "best")
            format_type = arguments.get("format", "markdown")
            return await tool_get_post_comments(post_id, limit, max_depth, sort, format_type)
        elif name == "search_posts":
            query = arguments.get("query")
            subreddit = arguments.get("subreddit")
            limit = arguments.get("limit", 25)
            sort = arguments.get("sort", "relevance")
            time = arguments.get("time", "all")
            format_type = arguments.get("format", "markdown")
            return await tool_search_posts(query, subreddit, limit, sort, time, format_type)

        else:
            error_msg = f"未知工具: {name}"
            logger.error(error_msg)
            return create_tool_result(f"## ❌ 错误\n\n{error_msg}")

    except Exception as e:
        logger.error(f"工具调用失败: {name} - {str(e)}", exc_info=True)
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


# ============================================================================
# 工具实现函数（这些函数将在后续阶段实现具体逻辑）
# ============================================================================

async def tool_check_connection() -> list[TextContent]:
    """检查Reddit API连接状态"""
    try:
        result = reddit_client.check_connection()
        if result["status"] == "success":
            content = (
                f"## ✅ Reddit API连接成功\n\n"
                f"**用户名**: {result['username']}\n"
                f"**Link Karma**: {result['link_karma']}\n"
                f"**Comment Karma**: {result['comment_karma']}\n\n"
                f"你的Reddit凭证配置正确！🎉"
            )
            return create_tool_result(content)
        else:
            error_info = {
                "success": False,
                "error_type": "connection",
                "message": result.get("message", "连接失败"),
                "error": result.get("error", "未知错误"),
                "suggestions": [
                    "检查 .env 文件中的凭证是否正确",
                    "确认Reddit应用类型是 'script'",
                    "检查网络连接是否正常"
                ]
            }
            return create_error_result(error_info)
    except Exception as e:
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_current_user() -> list[TextContent]:
    """获取当前认证用户信息"""
    try:
        reddit = reddit_client.reddit
        user = reddit.user.me()

        user_info = ResponseFormatter.format_user(user)

        # 格式化为Markdown
        content = (
            f"## 👤 当前用户信息\n\n"
            f"**用户名**: {user_info['username']}\n\n"
            f"### Karma统计\n\n"
            f"- **Link Karma**: {user_info['link_karma_formatted']}\n"
            f"- **Comment Karma**: {user_info['comment_karma_formatted']}\n"
            f"- **总Karma**: {user_info['total_karma_formatted']}\n\n"
            f"### 账户信息\n\n"
            f"- **注册时间**: {user_info['created_date']}\n"
            f"- **Reddit Gold**: {'✅ 是' if user_info['is_gold'] else '❌ 否'}\n"
            f"- **已验证邮箱**: {'✅ 是' if user_info['has_verified_email'] else '❌ 否'}\n"
            f"- **版主**: {'✅ 是' if user_info['is_mod'] else '❌ 否'}\n\n"
            f"**个人主页**: [访问]({user_info['profile_url']})\n\n"
            f"✅ 用户信息获取成功！"
        )

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取当前用户信息失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_user_karma(username: str = None) -> list[TextContent]:
    """获取用户karma信息"""
    try:
        reddit = reddit_client.reddit

        # 如果没有提供用户名，使用当前用户
        if username is None:
            user = reddit.user.me()
        else:
            user = reddit.redditor(username)
            # 触发API调用来验证用户是否存在
            user.id

        user_info = ResponseFormatter.format_user(user)

        content = (
            f"## 🏆 Karma统计 - u/{user_info['username']}\n\n"
            f"### 总览\n\n"
            f"- **Link Karma**: {user_info['link_karma_formatted']} (发布帖子获得)\n"
            f"- **Comment Karma**: {user_info['comment_karma_formatted']} (发表评论获得)\n"
            f"- **总Karma**: {user_info['total_karma_formatted']}\n\n"
        )

        # 添加一些有趣的对比
        total = user_info['total_karma']
        if total > 100000:
            level = "🌟 Reddit大明星"
        elif total > 50000:
            level = "⭐ 资深用户"
        elif total > 10000:
            level = "✨ 活跃用户"
        elif total > 1000:
            level = "👍 正在成长"
        else:
            level = "🌱 新手"

        content += f"### 社区等级\n\n{level}\n\n"

        # 添加Reddit Karma说明
        content += (
            f"### ℹ️ 关于Karma\n\n"
            f"- **Link Karma**: 其他用户给你的帖子点赞会增加Link Karma\n"
            f"- **Comment Karma**: 其他用户给你的评论点赞会增加Comment Karma\n"
            f"- Karma是Reddit的声望系统，可以用来展示你的社区贡献\n\n"
        )

        content += f"**个人主页**: [访问]({user_info['profile_url']})\n"

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取用户karma失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_user_overview(username: str = None, limit: int = 10, format_type: str = "markdown") -> list[TextContent]:
    """获取用户活动概览"""
    try:
        reddit = reddit_client.reddit

        # 验证参数
        limit = max(1, min(limit, 100))  # 限制在1-100之间

        # 如果没有提供用户名，使用当前用户
        if username is None:
            user = reddit.user.me()
            username = str(user.name)
        else:
            user = reddit.redditor(username)
            user.id  # 触发API调用来验证用户

        # 获取用户最近的提交（帖子和评论）
        submissions = list(user.submissions.new(limit=limit))
        comments = list(user.comments.new(limit=limit))

        user_info = ResponseFormatter.format_user(user)

        if format_type == "json":
            # 返回JSON格式
            data = {
                "user": user_info,
                "submissions": [
                    ResponseFormatter.format_post(sub) for sub in submissions
                ],
                "comments": [
                    {
                        "id": comment.id,
                        "body": comment.body[:200] + "..." if len(comment.body) > 200 else comment.body,
                        "score": comment.score,
                        "subreddit": str(comment.subreddit),
                        "created_date": ResponseFormatter.format_timestamp(comment.created_utc)
                    }
                    for comment in comments
                ]
            }
            return create_tool_result(ResponseFormatter.to_json(data))

        # Markdown格式
        content = (
            f"## 📊 用户活动概览 - u/{username}\n\n"
            f"### 用户信息\n\n"
            f"- **总Karma**: {user_info['total_karma_formatted']}\n"
            f"- **Link Karma**: {user_info['link_karma_formatted']}\n"
            f"- **Comment Karma**: {user_info['comment_karma_formatted']}\n\n"
        )

        # 添加最近提交
        content += f"### 📝 最近提交（最多{limit}条）\n\n"
        if submissions:
            for i, post in enumerate(submissions, 1):
                post_type = "📄 帖子" if post.is_self else "🔗 链接"
                content += (
                    f"**{i}. {post_type}**: {post.title[:60]}{'...' if len(post.title) > 60 else ''}\n"
                    f"   - 评分: {post.score} | "
                    f"评论: {post.num_comments} | "
                    f"子版块: r/{post.subreddit}\n"
                    f"   - [查看帖子](https://www.reddit.com{post.permalink})\n\n"
                )
        else:
            content += "没有找到最近的提交。\n\n"

        # 添加最近评论
        content += f"### 💬 最近评论（最多{limit}条）\n\n"
        if comments:
            for i, comment in enumerate(comments, 1):
                content += (
                    f"**{i}.** 在 r/{comment.subreddit}:\n"
                    f"   {comment.body[:150]}{'...' if len(comment.body) > 150 else ''}\n"
                    f"   - 评分: {comment.score} | [查看评论](https://www.reddit.com{comment.permalink})\n\n"
                )
        else:
            content += "没有找到最近的评论。\n\n"

        content += f"**个人主页**: [访问]({user_info['profile_url']})\n"

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取用户活动概览失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_subreddit_info(subreddit: str) -> list[TextContent]:
    """获取子版块信息"""
    try:
        reddit = reddit_client.reddit
        sub = reddit.subreddit(subreddit)

        # 触发API调用以验证子版块存在
        sub.id

        sub_info = ResponseFormatter.format_subreddit_info(sub)

        content = (
            f"## 📺 r/{sub_info['name']}\n\n"
            f"### 基本信息\n\n"
            f"- **标题**: {sub_info['title']}\n"
            f"- **订阅者**: {sub_info['subscribers_formatted']} ({sub_info['subscribers']:,})\n"
            f"- **活跃用户**: {sub_info['active']:,}\n"
            f"- **创建时间**: {sub_info['created_date']}\n"
            f"- **18+内容**: {'是' if sub_info['over18'] else '否'}\n\n"
        )

        # 添加描述
        if sub_info['description']:
            content += f"### 描述\n\n{sub_info['description']}\n\n"

        content += f"**链接**: [访问 r/{sub_info['name']}]({sub_info['url']})\n\n"
        content += "✅ 子版块信息获取成功！"

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取子版块信息失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_subreddit_posts(subreddit: str, sort: str = "hot", limit: int = 25, time: str = "day", format_type: str = "markdown") -> list[TextContent]:
    """获取子版块帖子列表"""
    try:
        reddit = reddit_client.reddit
        sub = reddit.subreddit(subreddit)

        # 验证参数
        limit = max(1, min(limit, 100))  # 限制在1-100之间

        # 根据排序方式获取帖子
        if sort == "hot":
            posts = list(sub.hot(limit=limit))
        elif sort == "new":
            posts = list(sub.new(limit=limit))
        elif sort == "top":
            posts = list(sub.top(time_filter=time, limit=limit))
        elif sort == "rising":
            posts = list(sub.rising(limit=limit))
        else:
            posts = list(sub.hot(limit=limit))

        if not posts:
            return create_tool_result(f"## 📰 r/{subreddit}\n\n没有找到帖子。")

        # 格式化帖子
        formatted_posts = [ResponseFormatter.format_post(post, detailed=True) for post in posts]

        if format_type == "json":
            data = {
                "subreddit": subreddit,
                "sort": sort,
                "time_filter": time if sort == "top" else None,
                "count": len(formatted_posts),
                "posts": formatted_posts
            }
            return create_tool_result(ResponseFormatter.to_json(data))

        # Markdown格式
        title_map = {
            "hot": "🔥 热门帖子",
            "new": "🆕 最新帖子",
            "top": "🏆 最佳帖子",
            "rising": "📈 上升趋势"
        }

        content = ResponseFormatter.to_markdown_posts(
            formatted_posts,
            title=f"{title_map.get(sort, '帖子')} - r/{subreddit}"
        )

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取子版块帖子失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_subreddit_rules(subreddit: str, format_type: str = "markdown") -> list[TextContent]:
    """获取子版块规则"""
    try:
        reddit = reddit_client.reddit
        sub = reddit.subreddit(subreddit)

        # 获取子版块规则
        rules = list(sub.rules())

        if not rules:
            return create_tool_result(f"## 📋 r/{subreddit} - 规则\n\n该子版块没有设置规则。")

        if format_type == "json":
            data = {
                "subreddit": subreddit,
                "rules_count": len(rules),
                "rules": [
                    {
                        "short_name": rule.short_name,
                        "description": rule.description,
                        "kind": rule.kind,
                        "violation_reason": rule.violation_reason,
                        "priority": rule.priority
                    }
                    for rule in rules
                ]
            }
            return create_tool_result(ResponseFormatter.to_json(data))

        # Markdown格式
        content = f"## 📋 r/{subreddit} - 规则 ({len(rules)}条)\n\n"

        for i, rule in enumerate(rules, 1):
            content += f"### {i}. {rule.short_name}\n\n"
            if rule.description:
                content += f"{rule.description}\n\n"
            if rule.kind:
                content += f"*类型: {rule.kind}*\n\n"
            if rule.violation_reason:
                content += f"*违规原因: {rule.violation_reason}*\n\n"
            content += "---\n\n"

        content += f"**链接**: [访问 r/{subreddit}](https://www.reddit.com/r/{subreddit})\n"
        content += "\n请遵守这些规则，以避免你的内容被删除或账户被封禁。"

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取子版块规则失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_post_details(post_id: str, detailed: bool = False) -> list[TextContent]:
    """获取帖子详情"""
    try:
        reddit = reddit_client.reddit

        # 处理输入：可能是完整的URL，也可能是帖子ID
        post_id = post_id.strip()
        if post_id.startswith('http'):
            # 如果是URL，提取帖子ID
            submission = reddit.submission(url=post_id)
        else:
            # 如果是ID，直接获取
            submission = reddit.submission(post_id)

        # 触发API调用来验证帖子存在
        submission.title

        # 格式化帖子信息
        post_info = ResponseFormatter.format_post(submission, detailed=detailed)

        content = f"## 📄 {post_info['title']}\n\n"
        content += f"### 基本信息\n\n"
        content += f"- **作者**: u/{post_info['author']}\n"
        content += f"- **子版块**: r/{post_info['subreddit']}\n"
        content += f"- **评分**: {post_info['score_formatted']} ({post_info.get('upvote_ratio', 0)}% 赞同率)\n"
        content += f"- **评论数**: {post_info['num_comments_formatted']}\n"
        content += f"- **创建时间**: {post_info['created_date']}\n\n"

        if detailed:
            if post_info.get('is_self') and post_info.get('selftext'):
                content += f"### 内容\n\n{post_info['selftext']}\n\n"
            elif not post_info.get('is_self') and post_info.get('url'):
                content += f"### 链接\n\n{post_info['url']}\n\n"

            if post_info.get('over_18'):
                content += "⚠️ **此帖子包含18+内容**\n\n"
            if post_info.get('spoiler'):
                content += "⚠️ **此帖子包含剧透**\n\n"
            if post_info.get('stickied'):
                content += "📌 **此帖子已被置顶**\n\n"
            if post_info.get('locked'):
                content += "🔒 **此帖子已被锁定**\n\n"

        content += f"**查看帖子**: [访问Reddit]({post_info['url']})\n\n"

        content += f"**获取评论**: 使用 `get_post_comments` 工具获取该帖子的评论\n\n"

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取帖子详情失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_get_post_comments(post_id: str, limit: int = 20, max_depth: int = 3, sort: str = "best", format_type: str = "markdown") -> list[TextContent]:
    """获取帖子评论"""
    try:
        reddit = reddit_client.reddit

        # 验证参数
        limit = max(1, min(limit, 100))
        max_depth = max(1, min(max_depth, 10))

        # 处理输入
        post_id = post_id.strip()
        if post_id.startswith('http'):
            submission = reddit.submission(url=post_id)
        else:
            submission = reddit.submission(post_id)

        # 设置评论替换方式以获取完整评论树
        submission.comment_sort = sort
        submission.comments.replace_more(limit=0)  # 不折叠"load more comments"

        # 获取顶层评论
        comments = list(submission.comments)[:limit]

        if not comments:
            return create_tool_result(f"## 💬 评论\n\n该帖子没有评论。")

        # 格式化评论
        formatted_comments = []
        for comment in comments:
            if hasattr(comment, 'body'):  # 只处理真正的评论
                formatted_comment = ResponseFormatter.format_comment(comment, max_depth=max_depth - 1)
                formatted_comments.append(formatted_comment)

        if not formatted_comments:
            return create_tool_result(f"## 💬 评论\n\n该帖子没有可显示的评论。")

        if format_type == "json":
            data = {
                "post_id": submission.id,
                "post_title": submission.title,
                "comment_count": len(formatted_comments),
                "comments": formatted_comments
            }
            return create_tool_result(ResponseFormatter.to_json(data))

        # Markdown格式
        content = f"## 💬 评论 - {submission.title[:60]}{'...' if len(submission.title) > 60 else ''}\n\n"
        content += f"**排序方式**: {sort} | **最大深度**: {max_depth}\n\n"

        for i, comment in enumerate(formatted_comments, 1):
            content += f"### {i}. u/{comment['author']} ({comment['score_formatted']})\n\n"
            content += f"{comment['body']}\n\n"
            content += f"*📅 {comment['created_date']}*\n\n"

            if comment.get('replies'):
                reply_count = sum(1 for c in comment['replies'] if not c.get('error'))
                if reply_count > 0:
                    content += f"**回复数**: {reply_count}\n\n"
                    # 显示第一层回复（如果深度允许）
                    if max_depth > 1:
                        for reply in comment['replies'][:3]:  # 只显示前3条回复
                            if not reply.get('error'):
                                content += f"  > u/{reply['author']} ({reply['score_formatted']}): {reply['body'][:100]}...\n"
                        if len(comment['replies']) > 3:
                            content += f"  > ... 还有 {len(comment['replies']) - 3} 条回复\n"
                        content += "\n"

            content += "---\n\n"

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"获取帖子评论失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


async def tool_search_posts(query: str, subreddit: str = None, limit: int = 25, sort: str = "relevance", time: str = "all", format_type: str = "markdown") -> list[TextContent]:
    """搜索帖子"""
    try:
        reddit = reddit_client.reddit

        # 验证参数
        limit = max(1, min(limit, 100))

        # 选择搜索范围
        if subreddit:
            search_sub = reddit.subreddit(subreddit)
            results = search_sub.search(query, sort=sort, time_filter=time, limit=limit)
            search_title = f"r/{subreddit}"
        else:
            results = reddit.subreddit("all").search(query, sort=sort, time_filter=time, limit=limit)
            search_title = "整个Reddit"

        # 转换为列表
        posts = list(results)

        if not posts:
            return create_tool_result(
                f"## 🔍 搜索结果\n\n"
                f"**查询**: {query}\n"
                f"**范围**: {search_title}\n\n"
                f"没有找到匹配的帖子。"
            )

        # 格式化帖子
        formatted_posts = [ResponseFormatter.format_post(post, detailed=True) for post in posts]

        if format_type == "json":
            data = {
                "query": query,
                "subreddit": subreddit,
                "sort": sort,
                "time_filter": time,
                "results_count": len(formatted_posts),
                "posts": formatted_posts
            }
            return create_tool_result(ResponseFormatter.to_json(data))

        # Markdown格式
        title = f"搜索结果: '{query}' - {search_title}"
        content = ResponseFormatter.to_markdown_posts(formatted_posts, title=title)

        # 添加搜索信息
        content = content.replace(f"找到 {len(formatted_posts)} 个帖子", f"找到 {len(formatted_posts)} 个帖子")
        content = content.replace(
            f"## {title}",
            f"## 🔍 搜索结果: '{query}'\n\n"
            f"**范围**: {search_title} | "
            f"**排序**: {sort} | "
            f"**时间**: {time}\n\n"
            f"找到 {len(formatted_posts)} 个匹配的帖子"
        )

        return create_tool_result(content)

    except Exception as e:
        logger.error(f"搜索帖子失败: {str(e)}")
        error_info = handle_reddit_error(e)
        return create_error_result(error_info)


# ============================================================================
# 服务器入口
# ============================================================================

async def main():
    """启动MCP服务器"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
