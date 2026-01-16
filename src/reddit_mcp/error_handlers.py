"""
错误处理工具

处理Reddit API和MCP服务器可能遇到的各种错误。
"""

import logging
from typing import Dict, Any, Optional
from prawcore.exceptions import (
    PrawcoreException,
    ResponseException,
    RequestException,
    NotFound,
    Redirect
)

logger = logging.getLogger(__name__)


class RedditMCPError(Exception):
    """Reddit MCP服务器的基础异常类"""

    def __init__(self, message: str, error_type: str = "general", suggestions: Optional[list] = None):
        self.message = message
        self.error_type = error_type
        self.suggestions = suggestions or []
        super().__init__(self.message)


def handle_reddit_error(error: Exception) -> Dict[str, Any]:
    """
    处理Reddit API错误并返回用户友好的错误信息

    Args:
        error: 捕获的异常对象

    Returns:
        包含错误详细信息和解决建议的字典

    Example:
        >>> try:
        ...     reddit.subreddit('invalid').info()
        ... except Exception as e:
        ...     error_info = handle_reddit_error(e)
        >>> print(error_info['error'])
        "找不到该子版块"
    """
    error_info = {
        "success": False,
        "error_type": "unknown",
        "error": str(error),
        "message": "",
        "suggestions": []
    }

    # 认证错误 (401)
    if isinstance(error, ResponseException) and error.response.status_code == 401:
        error_info.update({
            "error_type": "authentication",
            "message": "❌ 认证失败：无法访问Reddit API",
            "suggestions": [
                "检查 .env 文件中的凭证是否正确",
                "确认Reddit应用类型是 'script'（不是 'web' 或其他）",
                "检查用户名和密码是否正确（区分大小写）",
                "确认 client_id 和 client_secret 没有多余的空格",
                "尝试重新创建Reddit应用"
            ]
        })

    # 速率限制错误 (429)
    elif isinstance(error, ResponseException) and error.response.status_code == 429:
        error_info.update({
            "error_type": "rate_limit",
            "message": "⏳ 请求太频繁，已达到Reddit API速率限制",
            "suggestions": [
                "PRAW会自动等待并重试，请稍候",
                "Reddit API通常限制为60秒内600次请求",
                "如果频繁遇到此问题，可能需要减少请求频率",
                "考虑使用分页而非一次性获取大量数据"
            ]
        })

    # 资源未找到错误 (404)
    elif isinstance(error, (NotFound, ResponseException)):
        if isinstance(error, ResponseException) and error.response.status_code == 404:
            error_info.update({
                "error_type": "not_found",
                "message": "🔍 找不到请求的资源",
                "suggestions": [
                    "检查子版块名称是否拼写正确（区分大小写）",
                    "确认该子版块仍然存在（可能已被删除或设为私有）",
                    "检查帖子ID是否正确",
                    "某些子版块可能需要特殊权限才能访问"
                ])
        else:
            error_info.update({
                "error_type": "not_found",
                "message": "🔍 找不到请求的资源",
                "suggestions": ["请检查提供的参数是否正确"]
            })

    # 服务器错误 (5xx)
    elif isinstance(error, ResponseException) and 500 <= error.response.status_code < 600:
        error_info.update({
            "error_type": "server_error",
            "message": "🌐 Reddit服务器暂时不可用",
            "suggestions": [
                "Reddit服务器可能暂时出现问题，请稍后重试",
                "检查Reddit服务状态：https://www.redditstatus.com/",
                "如果问题持续，请稍后再试"
            ]
        })

    # 网络请求错误
    elif isinstance(error, RequestException):
        error_info.update({
            "error_type": "network_error",
            "message": "🔌 网络连接错误",
            "suggestions": [
                "检查你的网络连接是否正常",
                "确认能够访问reddit.com",
                "检查防火墙或代理设置",
                "如果使用VPN，尝试切换服务器或关闭VPN"
            ]
        })

    # 其他PRAW核心错误
    elif isinstance(error, PrawcoreException):
        error_info.update({
            "error_type": "prawcore_error",
            "message": f"⚠️ Reddit API错误: {str(error)}",
            "suggestions": [
                "查看详细错误信息以了解更多",
                "如果问题持续，请检查Reddit API文档",
                "确认你的Reddit应用配置正确"
            ]
        })

    # 其他未知的错误
    else:
        error_info.update({
            "error_type": "unknown",
            "message": f"❓ 发生未知错误: {str(error)}",
            "suggestions": [
                "检查你的输入参数",
                "查看错误详情以获取更多信息",
                "如果问题持续，请提交Issue"
            ]
        })

    logger.error(f"Error handled: {error_info['error_type']} - {error_info['message']}")
    return error_info


def format_error_response(error_info: Dict[str, Any]) -> str:
    """
    格式化错误信息为用户友好的Markdown文本

    Args:
        error_info: 错误信息字典

    Returns:
        格式化的Markdown错误消息
    """
    response = f"## ❌ 错误发生\n\n"
    response += f"**错误类型**: {error_info['error_type']}\n\n"
    response += f"**消息**: {error_info['message']}\n\n"

    if error_info.get('error'):
        response += f"**详细错误**: `{error_info['error']}`\n\n"

    if error_info.get('suggestions'):
        response += "### 💡 建议解决方案\n\n"
        for i, suggestion in enumerate(error_info['suggestions'], 1):
            response += f"{i}. {suggestion}\n"

    return response


def log_tool_call(tool_name: str, args: Dict[str, Any], result: Dict[str, Any]) -> None:
    """
    记录工具调用信息（用于调试和监控）

    Args:
        tool_name: 工具名称
        args: 调用参数
        result: 执行结果
    """
    logger.info(f"Tool '{tool_name}' called with args: {args}")
    if not result.get('success', True):
        logger.warning(f"Tool '{tool_name}' failed: {result.get('error', 'Unknown error')}")
    else:
        logger.info(f"Tool '{tool_name}' executed successfully")
