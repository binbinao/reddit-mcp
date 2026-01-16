"""
Reddit客户端初始化和管理

使用PRAW (Python Reddit API Wrapper)来与Reddit API进行交互。
"""

import os
import logging
from typing import Optional
from dotenv import load_dotenv
import praw
from prawcore.exceptions import PrawcoreException, ResponseException

logger = logging.getLogger(__name__)


class RedditClient:
    """
    Reddit客户端封装类，负责初始化和管理PRAW Reddit实例。

    使用单例模式确保整个应用只有一个Reddit实例。
    """

    _instance: Optional['RedditClient'] = None
    _reddit: Optional[praw.Reddit] = None

    def __new__(cls) -> 'RedditClient':
        """单例模式实现"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化Reddit客户端"""
        if self._reddit is None:
            self._initialize_reddit()

    def _load_env_vars(self) -> dict:
        """
        加载环境变量

        Returns:
            包含所有必需环境变量的字典

        Raises:
            ValueError: 如果缺少必需的环境变量
        """
        load_dotenv()

        required_vars = [
            'REDDIT_CLIENT_ID',
            'REDDIT_CLIENT_SECRET',
            'REDDIT_USER_AGENT',
            'REDDIT_USERNAME',
            'REDDIT_PASSWORD'
        ]

        env_vars = {}
        missing_vars = []

        for var in required_vars:
            value = os.getenv(var)
            if value is None:
                missing_vars.append(var)
            else:
                env_vars[var] = value.strip()  # 去除可能的空格

        if missing_vars:
            raise ValueError(
                f"缺少必需的环境变量: {', '.join(missing_vars)}\n"
                "请确保已创建 .env 文件并配置了所有必需的凭证。\n"
                "可以复制 .env.example 为 .env 并填写你的Reddit API凭证。"
            )

        logger.info("环境变量加载成功")
        return env_vars

    def _initialize_reddit(self) -> None:
        """
        初始化PRAW Reddit实例

        使用凭证通过Reddit OAuth进行认证。
        脚本类型的应用会自动获取refresh_token。

        Raises:
            Exception: 如果Reddit客户端初始化失败
        """
        try:
            env_vars = self._load_env_vars()

            self._reddit = praw.Reddit(
                client_id=env_vars['REDDIT_CLIENT_ID'],
                client_secret=env_vars['REDDIT_CLIENT_SECRET'],
                user_agent=env_vars['REDDIT_USER_AGENT'],
                username=env_vars['REDDIT_USERNAME'],
                password=env_vars['REDDIT_PASSWORD'],
                # 重要：禁用读取时的注释检查以提高性能
                comment_sort='best',
                timeout=30,
                # 自动重试配置
                retry_on_error=True,
            )

            # 测试连接
            self._reddit.user.me()
            logger.info(f"Reddit客户端初始化成功，认证用户: {self._reddit.user.me()}")

        except ResponseException as e:
            if e.response.status_code == 401:
                raise Exception(
                    "认证失败：401 Unauthorized\n\n"
                    "可能的原因：\n"
                    "1. client_id 或 client_secret 错误\n"
                    "2. 用户名或密码错误\n"
                    "3. Reddit应用类型不是 'script'\n"
                    "4. 环境变量中有额外的空格\n\n"
                    f"错误详情: {str(e)}"
                )
            else:
                raise Exception(f"Reddit API错误: {e.response.status_code} - {str(e)}")

        except PrawcoreException as e:
            raise Exception(f"Reddit连接失败: {str(e)}")

        except Exception as e:
            raise Exception(f"Reddit客户端初始化失败: {str(e)}")

    @property
    def reddit(self) -> praw.Reddit:
        """
        获取Reddit实例

        Returns:
            praw.Reddit: 已初始化的Reddit实例

        Raises:
            Exception: 如果Reddit实例未初始化
        """
        if self._reddit is None:
            raise Exception("Reddit客户端未初始化")
        return self._reddit

    def check_connection(self) -> dict:
        """
        检查Reddit API连接状态

        Returns:
            包含连接状态信息的字典

        Example:
            {
                "status": "success",
                "username": "my_username",
                "karma": 1234,
                "message": "连接成功"
            }
        """
        try:
            user = self._reddit.user.me()
            return {
                "status": "success",
                "username": str(user.name),
                "link_karma": user.link_karma,
                "comment_karma": user.comment_karma,
                "message": "✅ Reddit API连接成功"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": "❌ Reddit API连接失败"
            }

    def get_rate_limit_info(self) -> dict:
        """
        获取Reddit API速率限制信息

        Returns:
            包含速率限制信息的字典
        """
        try:
            # PRAW会自动管理速率限制，这里返回一些有用的信息
            return {
                "status": "success",
                "message": "Reddit API速率限制由PRAW自动管理",
                "note": "通常Reddit API限制为60秒内600次请求",
                "retry_hint": "如果遇到速率限制错误，PRAW会自动等待并重试"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }


# 全局Reddit客户端实例
reddit_client = RedditClient()
