"""
响应格式化工具

将Reddit API返回的数据格式化为JSON或Markdown格式。
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """响应格式化器，支持JSON和Markdown两种输出格式"""

    @staticmethod
    def to_json(data: Any, pretty: bool = True) -> str:
        """
        将数据格式化为JSON字符串

        Args:
            data: 要格式化的数据
            pretty: 是否美化输出（添加缩进）

        Returns:
            JSON格式的字符串
        """
        try:
            if pretty:
                return json.dumps(data, ensure_ascii=False, indent=2, default=str)
            return json.dumps(data, ensure_ascii=False, default=str)
        except Exception as e:
            logger.error(f"JSON格式化失败: {e}")
            return f"JSON格式化错误: {str(e)}"

    @staticmethod
    def format_timestamp(timestamp: float) -> str:
        """
        格式化Unix时间戳为可读的日期时间

        Args:
            timestamp: Unix时间戳

        Returns:
            格式化的日期时间字符串（例如：2024-01-15 14:30:00）
        """
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return "未知时间"

    @staticmethod
    def format_number(num: int) -> str:
        """
        格式化数字，使其更易读（例如：1500 -> 1.5k）

        Args:
            num: 要格式化的数字

        Returns:
            格式化后的字符串
        """
        if num >= 1_000_000:
            return f"{num / 1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num / 1_000:.1f}k"
        else:
            return str(num)

    @staticmethod
    def format_subreddit_info(subreddit) -> Dict[str, Any]:
        """
        格式化子版块信息

        Args:
            subreddit: PRAW Subreddit对象

        Returns:
            格式化后的子版块信息字典
        """
        try:
            return {
                "name": str(subreddit.display_name),
                "title": subreddit.title,
                "description": subreddit.public_description,
                "subscribers": subreddit.subscribers,
                "subscribers_formatted": ResponseFormatter.format_number(subreddit.subscribers),
                "active_users": subreddit.active,
                "created_utc": subreddit.created_utc,
                "created_date": ResponseFormatter.format_timestamp(subreddit.created_utc),
                "over18": subreddit.over18,
                "url": f"https://www.reddit.com/r/{subreddit.display_name}"
            }
        except Exception as e:
            logger.error(f"格式化子版块信息失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def format_post(post, detailed: bool = False) -> Dict[str, Any]:
        """
        格式化帖子信息

        Args:
            post: PRAW Submission对象
            detailed: 是否返回详细信息（包括自文本、媒体等）

        Returns:
            格式化后的帖子信息字典
        """
        try:
            data = {
                "id": post.id,
                "title": post.title,
                "author": str(post.author) if post.author else "[deleted]",
                "score": post.score,
                "score_formatted": ResponseFormatter.format_number(post.score),
                "upvote_ratio": round(post.upvote_ratio * 100, 1),
                "num_comments": post.num_comments,
                "num_comments_formatted": ResponseFormatter.format_number(post.num_comments),
                "subreddit": str(post.subreddit),
                "url": f"https://www.reddit.com{post.permalink}",
                "created_utc": post.created_utc,
                "created_date": ResponseFormatter.format_timestamp(post.created_utc),
                "is_self": post.is_self,
            }

            if detailed:
                # 添加详细信息
                if post.is_self and post.selftext:
                    data["selftext"] = post.selftext[:500] + "..." if len(post.selftext) > 500 else post.selftext
                if not post.is_self:
                    data["url"] = post.url  # 原始URL（图片、文章链接等）
                    data["permalink"] = f"https://www.reddit.com{post.permalink}"  # Reddit帖子页面
                data["over_18"] = post.over_18
                data["spoiler"] = post.spoiler
                data["stickied"] = post.stickied
                data["locked"] = post.locked
                data["distinguished"] = post.distinguished  # 是否为特殊标记（管理员等）

            return data
        except Exception as e:
            logger.error(f"格式化帖子信息失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def format_comment(comment, max_depth: int = 3) -> Dict[str, Any]:
        """
        格式化评论信息（支持嵌套）

        Args:
            comment: PRAW Comment对象
            max_depth: 最大递归深度

        Returns:
            格式化后的评论信息字典
        """
        try:
            data = {
                "id": comment.id,
                "author": str(comment.author) if comment.author else "[deleted]",
                "body": comment.body[:500] + "..." if len(comment.body) > 500 else comment.body,
                "score": comment.score,
                "score_formatted": ResponseFormatter.format_number(comment.score),
                "created_utc": comment.created_utc,
                "created_date": ResponseFormatter.format_timestamp(comment.created_utc),
                "depth": comment.depth,
                "parent_id": comment.parent_id
            }

            # 递归处理子评论
            if max_depth > 0 and hasattr(comment, 'replies') and comment.replies:
                data["replies"] = [
                    ResponseFormatter.format_comment(reply, max_depth - 1)
                    for reply in comment.replies
                ]
            else:
                data["replies"] = []

            return data
        except Exception as e:
            logger.error(f"格式化评论信息失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def format_user(user) -> Dict[str, Any]:
        """
        格式化用户信息

        Args:
            user: PRAW Redditor对象

        Returns:
            格式化后的用户信息字典
        """
        try:
            return {
                "username": user.name,
                "link_karma": user.link_karma,
                "link_karma_formatted": ResponseFormatter.format_number(user.link_karma),
                "comment_karma": user.comment_karma,
                "comment_karma_formatted": ResponseFormatter.format_number(user.comment_karma),
                "total_karma": user.link_karma + user.comment_karma,
                "total_karma_formatted": ResponseFormatter.format_number(user.link_karma + user.comment_karma),
                "created_utc": user.created_utc,
                "created_date": ResponseFormatter.format_timestamp(user.created_utc),
                "is_gold": user.is_gold,
                "is_mod": any(subreddit for subreddit in user.moderated()),
                "has_verified_email": user.has_verified_email,
                "profile_url": f"https://www.reddit.com/user/{user.name}"
            }
        except Exception as e:
            logger.error(f"格式化用户信息失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def to_markdown_posts(posts: List[Dict[str, Any]], title: str = "Posts") -> str:
        """
        将帖子列表转换为Markdown格式

        Args:
            posts: 帖子列表（已格式化）
            title: Markdown标题

        Returns:
            Markdown格式的字符串
        """
        if not posts:
            return f"## {title}\n\n没有找到帖子。"

        md = f"## {title}\n\n找到 {len(posts)} 个帖子\n\n"

        for i, post in enumerate(posts, 1):
            md += f"### {i}. {post.get('title', 'Unknown')}\n\n"
            md += f"**👤 作者**: {post.get('author', 'Unknown')} | "
            md += f"**📊 评分**: {post.get('score_formatted', '0')} | "
            md += f"**💬 评论**: {post.get('num_comments_formatted', '0')}\n\n"
            md += f"**🏷️ 子版块**: r/{post.get('subreddit', 'Unknown')} | "
            md += f"**📅 创建于**: {post.get('created_date', 'Unknown')}\n\n"
            md += f"**🔗 链接**: [查看帖子]({post.get('url', '#')})\n\n"

            if post.get('selftext'):
                md += f"**📝 内容预览**:\n{post.get('selftext')}\n\n"

            md += "---\n\n"

        return md

    @staticmethod
    def to_markdown_comments(comments: List[Dict[str, Any]], title: str = "Comments") -> str:
        """
        将评论列表转换为Markdown格式

        Args:
            comments: 评论列表（已格式化）
            title: Markdown标题

        Returns:
            Markdown格式的字符串
        """
        if not comments:
            return f"## {title}\n\n没有找到评论。"

        md = f"## {title}\n\n找到 {len(comments)} 条评论\n\n"

        for i, comment in enumerate(comments, 1):
            md += f"### {i}. @{comment.get('author', 'Unknown')} ({comment.get('score_formatted', '0')})\n\n"
            md += f"{comment.get('body', '')}\n\n"
            md += f"*📅 {comment.get('created_date', 'Unknown')} | 深度: {comment.get('depth', 0)}*\n\n"

            if comment.get('replies'):
                md += f"**回复数**: {len(comment['replies'])}\n\n"

            md += "---\n\n"

        return md

    @staticmethod
    def truncate_text(text: str, max_length: int = 1000) -> str:
        """
        截断文本到指定长度

        Args:
            text: 要截断的文本
            max_length: 最大长度

        Returns:
            截断后的文本，如果被截断则添加"..."
        """
        if not text:
            return ""

        if len(text) <= max_length:
            return text

        # 尝试在空格或标点符号处截断
        truncated = text[:max_length]
        last_space = max(truncated.rfind(' '), truncated.rfind('.'), truncated.rfind('!'), truncated.rfind('?'))

        if last_space > max_length * 0.8:  # 如果截断点在合理位置
            truncated = truncated[:last_space]

        return truncated + "..."
