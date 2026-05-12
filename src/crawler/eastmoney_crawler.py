#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
东方财富网新闻爬虫
"""

from datetime import datetime

from bs4 import BeautifulSoup
from crawler.base_crawler import BaseCrawler


class EastmoneyCrawler(BaseCrawler):
    """东方财富网新闻爬虫"""

    def __init__(self):
        super().__init__()
        self.source_name = "东方财富网"

    def get_news(self, hours=12):
        """
        爬取东方财富网滚动新闻
        
        Args:
            hours: 获取多少小时内的新闻，默认12小时
            
        Returns:
            list: 新闻列表
        """
        news_list = []
        try:
            # 东方财富网滚动新闻页面
            url = "https://roll.eastmoney.com/"

            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                response.encoding = 'utf-8'
                soup = BeautifulSoup(response.text, 'html.parser')

                # 查找所有包含链接的列表项
                all_links = soup.find_all('a', href=True)

                for link in all_links[:100]:  # 限制处理数量
                    try:
                        title = link.get_text().strip()
                        href = link.get('href', '')

                        # 过滤掉无效链接和标题
                        if not title or len(title) < 5 or not href:
                            continue

                        # 过滤掉分类页面链接
                        if href.endswith('.html') and '/' not in href and len(href) < 20:
                            continue

                        # 如果URL不是完整路径，添加域名
                        if not href.startswith('http'):
                            if href.startswith('/'):
                                href = 'https://roll.eastmoney.com' + href
                            else:
                                href = 'https://roll.eastmoney.com/' + href

                        # 获取当前时间作为发布时间（因为页面中没有明确的时间信息）
                        pub_datetime = datetime.now()

                        # 获取详细内容
                        content = ''
                        if href and href.startswith('http'):
                            try:
                                detail_content = self._get_article_detail(href)
                                if detail_content:
                                    content = detail_content
                            except:
                                pass

                        news_item = {
                            'source': '东方财富网',
                            'title': title,
                            'content': content if content else title,
                            'publish_time': pub_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                            'url': href
                        }
                        news_list.append(news_item)

                        # 限制新闻数量
                        if len(news_list) >= 20:
                            break

                    except Exception as e:
                        print(f"处理东方财富网单条新闻时出错: {e}")
                        continue
            else:
                print(f"东方财富网请求失败，状态码: {response.status_code}")

        except Exception as e:
            print(f"爬取东方财富网新闻时出错: {e}")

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
                        soup.find('div', class_='Body') or
                        soup.find('div', id='ContentBody') or
                        soup.find('div', class_='article-content') or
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
