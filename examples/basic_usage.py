"""
Reddit MCP服务器基本使用示例

演示如何直接使用Python API与Reddit交互（不通过MCP协议）。
这可以用来测试Reddit客户端和各个工具的功能。
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.reddit_mcp.reddit_client import reddit_client
from src.reddit_mcp.response_formatters import ResponseFormatter
from src.reddit_mcp.error_handlers import handle_reddit_error


def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def example_1_check_connection():
    """示例1: 检查连接"""
    print_section("示例1: 检查Reddit API连接")

    try:
        result = reddit_client.check_connection()
        if result["status"] == "success":
            print(f"✅ 连接成功！")
            print(f"   用户名: {result['username']}")
            print(f"   Link Karma: {result['link_karma']}")
            print(f"   Comment Karma: {result['comment_karma']}")
        else:
            print(f"❌ 连接失败: {result.get('error')}")
    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_2_get_user_info():
    """示例2: 获取用户信息"""
    print_section("示例2: 获取当前用户信息")

    try:
        reddit = reddit_client.reddit
        user = reddit.user.me()
        user_info = ResponseFormatter.format_user(user)

        print(f"用户名: {user_info['username']}")
        print(f"总Karma: {user_info['total_karma_formatted']}")
        print(f"  - Link Karma: {user_info['link_karma_formatted']}")
        print(f"  - Comment Karma: {user_info['comment_karma_formatted']}")
        print(f"注册时间: {user_info['created_date']}")
        print(f"个人主页: {user_info['profile_url']}")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_3_get_subreddit_info():
    """示例3: 获取子版块信息"""
    print_section("示例3: 获取 r/python 子版块信息")

    try:
        reddit = reddit_client.reddit
        subreddit = reddit.subreddit('python')
        sub_info = ResponseFormatter.format_subreddit_info(subreddit)

        print(f"名称: r/{sub_info['name']}")
        print(f"标题: {sub_info['title']}")
        print(f"订阅者: {sub_info['subscribers_formatted']} ({sub_info['subscribers']:,})")
        print(f"活跃用户: {sub_info['active']:,}")
        print(f"描述: {sub_info['description'][:100]}...")
        print(f"URL: {sub_info['url']}")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_4_get_subreddit_posts():
    """示例4: 获取子版块帖子"""
    print_section("示例4: 获取 r/technology 的热门帖子（前5条）")

    try:
        reddit = reddit_client.reddit
        subreddit = reddit.subreddit('technology')
        posts = list(subreddit.hot(limit=5))

        print(f"找到 {len(posts)} 个帖子:\n")

        for i, post in enumerate(posts, 1):
            post_info = ResponseFormatter.format_post(post, detailed=True)
            print(f"{i}. {post_info['title'][:70]}...")
            print(f"   作者: u/{post_info['author']} | "
                  f"评分: {post_info['score_formatted']} | "
                  f"评论: {post_info['num_comments_formatted']}")
            print(f"   链接: {post_info['url']}\n")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_5_get_post_details():
    """示例5: 获取帖子详情"""
    print_section("示例5: 获取热门帖子的详情")

    try:
        reddit = reddit_client.reddit

        # 获取一个热门帖子
        subreddit = reddit.subreddit('all')
        post = next(subreddit.hot(limit=1))

        post_info = ResponseFormatter.format_post(post, detailed=True)

        print(f"标题: {post_info['title']}")
        print(f"作者: u/{post_info['author']}")
        print(f"子版块: r/{post_info['subreddit']}")
        print(f"评分: {post_info['score_formatted']} ({post_info.get('upvote_ratio', 0)*100:.1f}% 赞同)")
        print(f"评论数: {post_info['num_comments_formatted']}")
        print(f"创建时间: {post_info['created_date']}")

        if post_info.get('is_self') and post_info.get('selftext'):
            print(f"\n内容预览:\n{post_info['selftext']}")

        print(f"\n帖子URL: {post_info['url']}")
        print(f"Reddit链接: https://www.reddit.com{post.permalink}")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_6_get_post_comments():
    """示例6: 获取帖子评论"""
    print_section("示例6: 获取热门帖子的评论（前3条）")

    try:
        reddit = reddit_client.reddit

        # 获取一个热门帖子
        subreddit = reddit.subreddit('all')
        post = next(subreddit.hot(limit=1))

        # 获取评论
        post.comment_sort = 'best'
        post.comments.replace_more(limit=0)
        comments = list(post.comments)[:3]

        print(f"帖子: {post.title[:60]}...\n")

        for i, comment in enumerate(comments, 1):
            comment_info = ResponseFormatter.format_comment(comment, max_depth=2)
            print(f"{i}. u/{comment_info['author']} ({comment_info['score_formatted']})")
            print(f"   {comment_info['body'][:150]}...\n")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_7_search_posts():
    """示例7: 搜索帖子"""
    print_section("示例7: 搜索关于'MCP'的帖子（前5条）")

    try:
        reddit = reddit_client.reddit
        results = list(reddit.subreddit("all").search("MCP", limit=5))

        print(f"找到 {len(results)} 个搜索结果:\n")

        for i, post in enumerate(results, 1):
            post_info = ResponseFormatter.format_post(post)
            print(f"{i}. {post_info['title'][:70]}...")
            print(f"   子版块: r/{post_info['subreddit']} | "
                  f"评分: {post_info['score_formatted']} | "
                  f"作者: u/{post_info['author']}")
            print(f"   链接: {post_info['url']}\n")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def example_8_get_subreddit_rules():
    """示例8: 获取子版块规则"""
    print_section("示例8: 获取 r/python 的规则")

    try:
        reddit = reddit_client.reddit
        subreddit = reddit.subreddit('python')
        rules = list(subreddit.rules())

        print(f"r/python 有 {len(rules)} 条规则:\n")

        for i, rule in enumerate(rules, 1):
            print(f"{i}. {rule.short_name}")
            if rule.description:
                print(f"   {rule.description[:100]}...")

    except Exception as e:
        error_info = handle_reddit_error(e)
        print(f"❌ 错误: {error_info['message']}")


def main():
    """运行所有示例"""
    print("\n" + "🚀" * 35)
    print("  Reddit MCP Server - 基本使用示例")
    print("🚀" * 35)

    # 运行所有示例
    example_1_check_connection()
    example_2_get_user_info()
    example_3_get_subreddit_info()
    example_4_get_subreddit_posts()
    example_5_get_post_details()
    example_6_get_post_comments()
    example_7_search_posts()
    example_8_get_subreddit_rules()

    print("\n" + "=" * 70)
    print("  ✅ 所有示例运行完成！")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 程序被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ 程序出错: {str(e)}")
        sys.exit(1)
