#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
爬虫基类
定义通用的爬虫接口和方法
"""

import os
from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import requests


class BaseCrawler(ABC):
    """爬虫基类"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.source_name = ""  # 来源名称，子类需要设置

    @abstractmethod
    def get_news(self):
        """获取新闻列表（子类必须实现）"""
        pass

    def clean_text(self, text):
        """清理文本中的特殊字符，将NBSP转换为普通空格"""
        if not text:
            return text
        # 将NBSP (\u00A0) 替换为普通空格
        text = text.replace('\u00A0', ' ')
        # 将其他常见的Unicode空格字符也转换为普通空格
        text = text.replace('\u2000', ' ')  # EN QUAD
        text = text.replace('\u2001', ' ')  # EM QUAD
        text = text.replace('\u2002', ' ')  # EN SPACE
        text = text.replace('\u2003', ' ')  # EM SPACE
        text = text.replace('\u2004', ' ')  # THREE-PER-EM SPACE
        text = text.replace('\u2005', ' ')  # FOUR-PER-EM SPACE
        text = text.replace('\u2006', ' ')  # SIX-PER-EM SPACE
        text = text.replace('\u2007', ' ')  # FIGURE SPACE
        text = text.replace('\u2008', ' ')  # PUNCTUATION SPACE
        text = text.replace('\u2009', ' ')  # THIN SPACE
        text = text.replace('\u200A', ' ')  # HAIR SPACE
        text = text.replace('\u202F', ' ')  # NARROW NO-BREAK SPACE
        text = text.replace('\u205F', ' ')  # MEDIUM MATHEMATICAL SPACE
        text = text.replace('\u3000', ' ')  # IDEOGRAPHIC SPACE
        # 去除首尾空白
        text = text.strip()
        return text

    def save_to_txt(self, news_list, filename):
        """将新闻保存到txt文件"""
        try:
            # 创建data文件夹（如果不存在）
            data_dir = 'data'
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)

            # 完整文件路径
            filepath = os.path.join(data_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"{self.source_name}新闻爬取结果 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"共爬取到 {len(news_list)} 条新闻\n\n")

                for i, news in enumerate(news_list, 1):
                    # 清理文本中的特殊字符
                    title = self.clean_text(news['title'])
                    content = self.clean_text(news['content'])
                    source = self.clean_text(news['source'])
                    publish_time = self.clean_text(news['publish_time'])
                    url = self.clean_text(news['url'])

                    f.write(f"【新闻 {i}】\n")
                    f.write(f"来源: {source}\n")
                    f.write(f"标题: {title}\n")
                    f.write(f"发布时间: {publish_time}\n")
                    f.write(f"链接: {url}\n")
                    f.write(f"内容:\n{content}\n")
                    f.write("\n" + "-" * 80 + "\n\n")

            print(f"成功保存 {len(news_list)} 条新闻到 {filepath}")
            return True
        except Exception as e:
            print(f"保存文件时出错: {e}")
            return False

    def filter_by_time(self, news_list, hours=12):
        """过滤指定时间范围内的新闻"""
        filtered_news = []
        cutoff_time = datetime.now() - timedelta(hours=hours)

        for news in news_list:
            try:
                pub_time = datetime.strptime(news['publish_time'], '%Y-%m-%d %H:%M:%S')
                if pub_time >= cutoff_time:
                    filtered_news.append(news)
            except Exception as e:
                print(f"时间过滤错误: {e}")
                continue

        return filtered_news
