"""
Reddit连接测试脚本

测试Reddit API连接和基础功能。
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.reddit_mcp.reddit_client import reddit_client, RedditClient
from src.reddit_mcp.error_handlers import handle_reddit_error

def test_connection():
    """测试Reddit API连接"""
    print("=" * 60)
    print("🧪 Reddit MCP Server - 连接测试")
    print("=" * 60)

    try:
        print("\n[1/4] 测试环境变量加载...")
        client = RedditClient()
        print("✅ 环境变量加载成功")

        print("\n[2/4] 测试Reddit客户端初始化...")
        reddit = client.reddit
        print(f"✅ Reddit客户端初始化成功")
        print(f"   用户代理: {reddit.config.user_agent}")

        print("\n[3/4] 测试API连接...")
        user = reddit.user.me()
        print(f"✅ API连接成功")
        print(f"   当前用户: {user.name}")

        print("\n[4/4] 获取用户详细信息...")
        print(f"   - 用户名: {user.name}")
        print(f"   - Link Karma: {user.link_karma}")
        print(f"   - Comment Karma: {user.comment_karma}")
        print(f"   - 总Karma: {user.link_karma + user.comment_karma}")
        print(f"   - 注册时间: {user.created_utc} (Unix时间戳)")
        print(f"   - Gold用户: {user.is_gold}")
        print(f"   - 已验证邮箱: {user.has_verified_email}")

        print("\n" + "=" * 60)
        print("🎉 所有测试通过！Reddit API连接正常！")
        print("=" * 60)

        return True

    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ 测试失败")
        print("=" * 60)

        error_info = handle_reddit_error(e)
        print(f"\n错误类型: {error_info['error_type']}")
        print(f"错误消息: {error_info['message']}")

        if error_info.get('suggestions'):
            print("\n建议解决方案:")
            for i, suggestion in enumerate(error_info['suggestions'], 1):
                print(f"  {i}. {suggestion}")

        print("\n" + "=" * 60)
        return False


def test_basic_api_calls():
    """测试基础API调用"""
    print("\n" + "=" * 60)
    print("🧪 基础API调用测试")
    print("=" * 60)

    try:
        reddit = reddit_client.reddit

        print("\n[1/3] 测试获取热门帖子...")
        hot_posts = list(reddit.subreddit('all').hot(limit=3))
        print(f"✅ 成功获取 {len(hot_posts)} 条热门帖子")
        for i, post in enumerate(hot_posts, 1):
            print(f"   {i}. {post.title[:50]}...")

        print("\n[2/3] 测试获取子版块信息...")
        python_sub = reddit.subreddit('python')
        print(f"✅ 成功获取 r/python 信息")
        print(f"   - 订阅者: {python_sub.subscribers}")
        print(f"   - 活跃用户: {python_sub.active}")
        print(f"   - 描述: {python_sub.public_description[:60]}...")

        print("\n[3/3] 测试搜索功能...")
        results = list(reddit.subreddit('all').search("python", limit=2))
        print(f"✅ 成功搜索到 {len(results)} 条结果")
        for i, post in enumerate(results, 1):
            print(f"   {i}. {post.title[:50]}...")

        print("\n" + "=" * 60)
        print("🎉 所有基础API测试通过！")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ API测试失败: {str(e)}")
        return False


if __name__ == "__main__":
    print("\n🚀 开始测试...\n")

    # 首先测试连接
    connection_ok = test_connection()

    if connection_ok:
        # 如果连接成功，测试基础API
        print("\n")
        api_ok = test_basic_api_calls()

        if api_ok:
            print("\n✨ 所有测试都通过了！MCP服务器可以正常工作了！")
            sys.exit(0)
        else:
            print("\n⚠️ 连接测试通过，但API测试失败。")
            sys.exit(1)
    else:
        print("\n❌ 连接测试失败，无法继续。")
        sys.exit(1)
