#!/usr/bin/env python3
"""
Twitter账户信息获取脚本
从API获取Twitter用户信息并保存到文件
"""

import argparse
import requests
import json
import os
import sys
from datetime import datetime

def get_api_key():
    """从环境变量获取API密钥"""
    api_key = os.environ.get('X_API_KEY')
    if not api_key:
        print("❌ 错误: 未找到API密钥!")
        print("请设置环境变量 X_API_KEY:")
        print("  export X_API_KEY='your-api-key-here'")
        sys.exit(1)
    return api_key

def extract_username(url):
    """从URL或用户名字符串中提取用户名"""
    # 去除空白字符
    url = url.strip()
    
    # 如果是完整URL，提取用户名
    if 'twitter.com/' in url or 'x.com/' in url:
        # 处理各种可能的URL格式
        username = url.split('/')[-1]
        # 去除可能的查询参数
        username = username.split('?')[0]
    else:
        # 直接是用户名
        username = url
    
    # 去除@符号（如果有）
    username = username.lstrip('@')
    
    return username

def get_twitter_info(username, api_key=None, *, blipbird=False):
    """调用API获取Twitter用户信息"""
    if blipbird:
        if api_key is not None:
            raise ValueError("不能将旧密钥传给 Blipbird")
        api_key = os.getenv("BLIPBIRD_API_KEY", "").strip()
        if not api_key:
            sys.exit("请设置 BLIPBIRD_API_KEY")
        url = "https://api.blipbird.com/twitter/user/info"
    else:
        url = "https://api.twitterapi.io/twitter/user/info"

    # 请求头
    headers = {"X-API-Key": api_key}
    
    try:
        print(f"📡 正在获取 @{username} 的信息...")
        response = requests.get(
            url, headers=headers, params={"userName": username},
            timeout=30, allow_redirects=False,
        )
        if response.is_redirect:
            return None
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ 获取用户 @{username} 信息失败: {e}")
        return None

def parse_user_data(data):
    """解析用户数据，提取所需信息"""
    if not isinstance(data, dict) or data.get('status') != 'success':
        return None
    
    user_data = data.get('data')
    if not isinstance(user_data, dict) or not user_data.get('userName'):
        return None
    
    # 提取所需信息
    result = {
        'username': user_data.get('userName', 'N/A'),
        'name': user_data.get('name', 'N/A'),
        'followers': user_data.get('followers', 0),
        'following': user_data.get('following', 0),
        'tweets_posted': user_data.get('statusesCount', 0),
        'favorites_count': user_data.get('favouritesCount', 0),  # 用户点赞的数量
        'media_count': user_data.get('mediaCount', 0),
        'created_at': user_data.get('createdAt', 'N/A'),
        'verified': user_data.get('isBlueVerified', False),
        'description': user_data.get('description', 'N/A')
    }
    
    # 注意：API返回的数据中没有直接的评论数、转推数等统计
    # favouritesCount 是该用户点赞别人的数量，不是获得的赞
    
    return result

def save_results(results, output_file='output.md'):
    """保存结果到Markdown文件"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Twitter账户信息统计报告\n\n")
        f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # 创建Markdown表格
        f.write("## 账户统计数据\n\n")
        f.write("| 用户名 | 显示名 | Followers | Following | Tweets Posted | Likes Given | Media Count | 创建时间 | 蓝V认证 |\n")
        f.write("|--------|--------|-----------|-----------|---------------|-------------|-------------|----------|----------|\n")
        
        for result in results:
            if result:
                f.write(f"| @{result['username']} ")
                f.write(f"| {result['name']} ")
                f.write(f"| {result['followers']:,} ")
                f.write(f"| {result['following']:,} ")
                f.write(f"| {result['tweets_posted']:,} ")
                f.write(f"| {result['favorites_count']:,} ")
                f.write(f"| {result['media_count']:,} ")
                f.write(f"| {result['created_at'][:10] if len(result['created_at']) > 10 else result['created_at']} ")
                f.write(f"| {'✅' if result['verified'] else '❌'} |\n")
        
        # 添加用户简介部分
        f.write("\n## 用户简介\n\n")
        for result in results:
            if result and result['description'] != 'N/A':
                f.write(f"### @{result['username']}\n")
                f.write(f"{result['description']}\n\n")
        
        # 添加说明
        f.write("\n## 注意事项\n\n")
        f.write("- **Likes Given**: 该用户给别人点赞的数量，不是获得的赞\n")
        f.write("- API未提供评论数(Comments)和转推数(Retweets)的统计\n")
        f.write("- 如需更详细的互动数据，可能需要使用其他API端点\n")

def main():
    """主函数"""
    # 获取API密钥
    parser = argparse.ArgumentParser()
    parser.add_argument("--blipbird", action="store_true", help="使用 BLIPBIRD_API_KEY 按账户付费查询")
    args = parser.parse_args()
    api_key = None if args.blipbird else get_api_key()
    
    # 读取URL文件
    try:
        with open('url.txt', 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        print("❌ 错误: 未找到 url.txt 文件!")
        print("请创建 url.txt 文件并添加Twitter账户URL")
        sys.exit(1)
    
    if not urls:
        print("❌ 错误: url.txt 文件为空!")
        print("请在 url.txt 中添加Twitter账户URL")
        sys.exit(1)
    
    # 处理每个URL
    results = []
    for url in urls:
        username = extract_username(url)
        if username:
            data = get_twitter_info(username, api_key, blipbird=args.blipbird)
            result = parse_user_data(data)
            if args.blipbird and not result:
                sys.exit(f"@{username} 查询失败，保留原有 output.md")
            if result:
                results.append(result)
                print(f"✅ 成功获取 @{username} 的信息")

    # 保存结果
    if results:
        save_results(results)
        print(f"\n📝 结果已保存到 output.md")
        print(f"   共获取 {len(results)} 个账户的信息")
    else:
        print("\n❌ 未能获取任何账户信息")

if __name__ == "__main__":
    main()