#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
同花顺财经新闻爬虫
"""

from datetime import datetime

from bs4 import BeautifulSoup
from crawler.base_crawler import BaseCrawler


class ThsCrawler(BaseCrawler):
    """同花顺财经新闻爬虫"""

    def __init__(self):
        super().__init__()
        self.source_name = "同花顺财经"

    def get_news(self, hours=12):
        """
        爬取同花顺财经新闻
        
        Args:
            hours: 获取多少小时内的新闻，默认12小时
            
        Returns:
            list: 新闻列表
        """
        news_list = []
        try:
            # 同花顺财经首页
            url = "https://www.10jqka.com.cn/"

            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                response.encoding = 'utf-8'
                soup = BeautifulSoup(response.text, 'html.parser')

                # 查找新闻链接
                news_links = []

                # 尝试查找所有新闻链接
                all_links = soup.find_all('a', href=True)
                for link in all_links:
                    href = link.get('href', '')
                    title = link.get_text().strip()

                    # 过滤新闻链接（包含news或article的链接）
                    if ('news.10jqka.com.cn' in href or 'article' in href) and title and len(title) > 5:
                        news_links.append({
                            'title': title,
                            'url': href if href.startswith('http') else 'https:' + href if href.startswith('//') else 'https://' + href.lstrip('/')
                        })

                # 去重并限制数量
                seen_urls = set()
                unique_news = []
                for news in news_links:
                    if news['url'] not in seen_urls and len(unique_news) < 30:
                        seen_urls.add(news['url'])
                        unique_news.append(news)

                for news_item in unique_news:
                    try:
                        title = news_item['title']
                        url = news_item['url']

                        # 获取当前时间作为发布时间
                        pub_datetime = datetime.now()

                        # 尝试获取详细内容
                        content = ''
                        try:
                            detail_content = self._get_article_detail(url)
                            if detail_content:
                                content = detail_content
                        except:
                            pass

                        news_data = {
                            'source': '同花顺财经',
                            'title': title,
                            'content': content if content else title,
                            'publish_time': pub_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                            'url': url
                        }
                        news_list.append(news_data)

                    except Exception as e:
                        print(f"处理同花顺单条新闻时出错: {e}")
                        continue

            else:
                print(f"同花顺财经请求失败，状态码: {response.status_code}")

        except Exception as e:
            print(f"爬取同花顺财经新闻时出错: {e}")

        return news_list

    def _get_article_detail(self, url):
        """获取文章详情"""
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                response.encoding = 'utf-8'
                soup = BeautifulSoup(response.text, 'html.parser')

                # 尝试多种选择器获取文章内容
                content_div = (
                        soup.find('div', class_='article-content') or
                        soup.find('div', id='contentBody') or
                        soup.find('div', class_='text') or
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
