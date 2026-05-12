#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
新浪财经新闻爬虫
"""

from datetime import datetime

from bs4 import BeautifulSoup
from crawler.base_crawler import BaseCrawler


class SinaFinanceCrawler(BaseCrawler):
    """新浪财经新闻爬虫"""

    def __init__(self):
        super().__init__()
        self.source_name = "新浪财经"

    def get_news(self, hours=12):
        """
        爬取新浪财经新闻
        
        Args:
            hours: 获取多少小时内的新闻，默认12小时
            
        Returns:
            list: 新闻列表
        """
        news_list = []
        try:
            # 新浪财经7x24小时直播接口
            url = "https://feed.mix.sina.com.cn/api/roll/get"
            params = {
                'pageid': 155,
                'lid': 1686,
                'k': '',
                'num': 50,
                'page': 1
            }

            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('result') is not None:
                    articles = data.get('result', {}).get('data', [])

                    for article in articles:
                        try:
                            publish_time_raw = article.get('ctime')
                            if publish_time_raw:
                                # 处理时间戳或时间字符串
                                try:
                                    # 如果是字符串形式的数字，转换为整数
                                    if isinstance(publish_time_raw, str) and publish_time_raw.isdigit():
                                        publish_time_raw = int(publish_time_raw)

                                    if isinstance(publish_time_raw, (int, float)):
                                        # 时间戳格式
                                        pub_datetime = datetime.fromtimestamp(publish_time_raw)
                                    elif isinstance(publish_time_raw, str):
                                        # 字符串格式，尝试多种解析方式
                                        try:
                                            pub_datetime = datetime.strptime(publish_time_raw, '%Y-%m-%d %H:%M:%S')
                                        except ValueError:
                                            try:
                                                pub_datetime = datetime.strptime(publish_time_raw, '%Y-%m-%d %H:%M')
                                            except ValueError:
                                                continue
                                    else:
                                        continue
                                except Exception as e:
                                    print(f"时间解析错误: {publish_time_raw}, 错误: {e}")
                                    continue

                                # 检查是否在指定小时内
                                if datetime.now() - pub_datetime <= __import__('datetime').timedelta(hours=hours):
                                    title = article.get('title', '')
                                    intro = article.get('intro', '')
                                    url = article.get('url', '')

                                    # 获取详细内容（可选）
                                    content = intro
                                    if url:
                                        try:
                                            detail_content = self._get_article_detail(url)
                                            if detail_content:
                                                content = detail_content
                                        except:
                                            pass

                                    news_item = {
                                        'source': '新浪财经',
                                        'title': title,
                                        'content': content,
                                        'publish_time': pub_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                                        'url': url
                                    }
                                    news_list.append(news_item)
                        except Exception as e:
                            print(f"处理新浪财经单条新闻时出错: {e}")
                            continue
            else:
                print(f"新浪财经请求失败，状态码: {response.status_code}")

        except Exception as e:
            print(f"爬取新浪财经新闻时出错: {e}")

        return news_list

    def _get_article_detail(self, url):
        """获取文章详情"""
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                # 关键修复：设置正确的编码为UTF-8
                response.encoding = 'utf-8'
                soup = BeautifulSoup(response.text, 'html.parser')

                # 尝试多种选择器获取文章内容
                content_div = (
                        soup.find('div', class_='article-content') or
                        soup.find('div', id='artibody') or
                        soup.find('div', class_='post_content') or
                        soup.find('article')
                )

                if content_div:
                    # 提取文本内容
                    paragraphs = content_div.find_all('p')
                    text_content = '\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                    return text_content[:2000]  # 限制长度
        except Exception as e:
            print(f"获取文章详情失败: {e}")
        return None
