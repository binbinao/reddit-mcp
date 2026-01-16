"""
速率限制和重试逻辑

管理Reddit API的速率限制，并提供自动重试机制。
"""

import time
import logging
from typing import Optional, Callable, Any
from functools import wraps
from prawcore.exceptions import ResponseException

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    速率限制管理器

    注意：PRAW已经内置了速率限制处理，这个类主要用于：
    1. 提供额外的重试逻辑
    2. 记录速率限制事件
    3. 提供自定义的等待时间
    """

    def __init__(self):
        self.last_request_time: float = 0
        self.min_interval: float = 1.0  # 最小请求间隔（秒）
        self.rate_limit_hits: int = 0

    def wait_if_needed(self) -> None:
        """
        如果距离上次请求时间太短，则等待

        Args:
            None
        """
        now = time.time()
        elapsed = now - self.last_request_time

        if elapsed < self.min_interval:
            wait_time = self.min_interval - elapsed
            logger.debug(f"速率限制：等待 {wait_time:.2f} 秒")
            time.sleep(wait_time)

        self.last_request_time = time.time()

    def handle_rate_limit_error(self, error: ResponseException) -> None:
        """
        处理速率限制错误（429）

        Args:
            error: ResponseException对象
        """
        if error.response.status_code == 429:
            self.rate_limit_hits += 1
            logger.warning(f"遇到速率限制错误（第{self.rate_limit_hits}次）")

            # 尝试从响应头中获取重试时间
            retry_after = error.response.headers.get('Retry-After')
            if retry_after:
                try:
                    wait_time = int(retry_after)
                    logger.warning(f"Reddit API要求等待 {wait_time} 秒")
                    time.sleep(wait_time)
                except ValueError:
                    # 如果无法解析，使用默认等待时间
                    logger.warning("无法解析Retry-After头，使用默认等待时间")
                    time.sleep(60)  # 默认等待60秒
            else:
                # 没有Retry-After头，使用默认等待时间
                logger.warning("没有Retry-After头，使用默认等待时间")
                time.sleep(60)


def retry_on_rate_limit(max_retries: int = 3, default_wait: float = 60.0):
    """
    装饰器：在遇到速率限制错误时自动重试

    Args:
        max_retries: 最大重试次数
        default_wait: 默认等待时间（秒）

    Returns:
        装饰器函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)

                except ResponseException as e:
                    last_exception = e

                    if e.response.status_code == 429:
                        logger.warning(
                            f"函数 {func.__name__} 遇到速率限制错误 "
                            f"(尝试 {attempt + 1}/{max_retries})"
                        )

                        if attempt < max_retries - 1:
                            # 尝试从响应头获取等待时间
                            retry_after = e.response.headers.get('Retry-After')
                            if retry_after:
                                try:
                                    wait_time = int(retry_after)
                                except ValueError:
                                    wait_time = default_wait
                            else:
                                wait_time = default_wait

                            logger.info(f"等待 {wait_time} 秒后重试...")
                            time.sleep(wait_time)
                        else:
                            logger.error(f"达到最大重试次数 ({max_retries})")
                    else:
                        # 其他错误，直接抛出
                        raise e

                except Exception as e:
                    # 非速率限制错误，直接抛出
                    raise e

            # 所有重试都失败了
            raise last_exception

        return wrapper
    return decorator


class RateLimitInfo:
    """速率限制信息容器"""

    @staticmethod
    def get_status() -> dict:
        """
        获取当前速率限制状态

        Returns:
            包含速率限制信息的字典
        """
        # 注意：PRAW的auth对象内部维护了速率限制信息
        # 但我们没有直接访问这些信息的公共API
        # 这里返回一些通用信息
        return {
            "status": "PRAW automatically manages rate limits",
            "default_limit": "600 requests per 60 seconds",
            "retry_policy": "PRAW will automatically retry with exponential backoff",
            "note": "If you encounter rate limit errors frequently, PRAW will handle them automatically"
        }

    @staticmethod
    def format_warning_message() -> str:
        """
        格式化速率限制警告消息

        Returns:
            Markdown格式的警告消息
        """
        return (
            "## ⚠️ Reddit API速率限制提醒\n\n"
            "Reddit API有速率限制，通常为**60秒内最多600次请求**。\n\n"
            "好消息是：\n"
            "- ✅ PRAW（我们使用的库）会自动管理速率限制\n"
            "- ✅ 遇到限制时会自动等待并重试\n"
            "- ✅ 不需要你手动处理速率限制\n\n"
            "如果你仍然频繁遇到问题：\n"
            "- 📉 减少请求数量\n"
            "- 🔄 使用分页而非一次性获取所有数据\n"
            "- ⏳ 在多次请求之间添加适当延迟\n"
        )
