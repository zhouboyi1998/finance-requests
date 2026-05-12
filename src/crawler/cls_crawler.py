#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
财联社新闻爬虫
"""

import time
from datetime import datetime

from crawler.base_crawler import BaseCrawler


class ClsCrawler(BaseCrawler):
    """财联社新闻爬虫"""

    def __init__(self):
        super().__init__()
        self.source_name = "财联社"

    def get_news(self, hours=12):
        """
        爬取财联社新闻
        
        Args:
            hours: 获取多少小时内的新闻，默认12小时
            
        Returns:
            list: 新闻列表
        """
        news_list = []
        try:
            # 财联社电报接口
            url = "https://www.cls.cn/nodeapi/telegraphList"
            params = {
                'app': 'CailianpressWeb',
                'category': '',
                'lastTime': int(time.time()),
                'pageSize': 100,
            }

            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                # 财联社API可能返回 'error' 或 'code'
                if data.get('error') == 0 or data.get('code') == 0 or data.get('code') == 200:
                    articles = data.get('data', {}).get('roll_data', [])

                    if not articles:
                        # 尝试其他可能的数据结构
                        articles = data.get('data', []) if isinstance(data.get('data'), list) else []

                    for article in articles:
                        try:
                            publish_time = article.get('ctime') or article.get('publish_time')
                            if publish_time:
                                # 转换为datetime对象（处理时间戳）
                                if isinstance(publish_time, (int, float)):
                                    pub_datetime = datetime.fromtimestamp(publish_time)
                                else:
                                    continue

                                # 检查是否在指定小时内
                                if datetime.now() - pub_datetime <= __import__('datetime').timedelta(hours=hours):
                                    title = article.get('title', '') or article.get('brief', '')
                                    content = article.get('content', '') or article.get('brief', '')
                                    summary = article.get('summary', '')

                                    # 如果内容为空，使用摘要
                                    if not content and summary:
                                        content = summary

                                    news_item = {
                                        'source': '财联社',
                                        'title': title,
                                        'content': content,
                                        'publish_time': pub_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                                        'url': article.get('url', '') or article.get('link', '')
                                    }
                                    news_list.append(news_item)
                        except Exception as e:
                            print(f"处理财联社单条新闻时出错: {e}")
                            continue
            else:
                print(f"财联社请求失败，状态码: {response.status_code}")

        except Exception as e:
            print(f"爬取财联社新闻时出错: {e}")

        return news_list
