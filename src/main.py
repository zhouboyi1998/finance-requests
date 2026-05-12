#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
财经新闻爬虫主程序
负责调度和管理各个新闻源爬虫
"""

import time
from datetime import datetime

from crawler.cls_crawler import ClsCrawler
from crawler.eastmoney_crawler import EastmoneyCrawler
from crawler.sina_finance_crawler import SinaFinanceCrawler
from crawler.ths_crawler import ThsCrawler


class NewsCrawlerManager:
    """新闻爬虫管理器"""

    def __init__(self):
        # 初始化各个爬虫
        self.crawlers = {
            'cls_news': ClsCrawler(),
            'sina_finance_news': SinaFinanceCrawler(),
            'eastmoney_news': EastmoneyCrawler(),
            'ths_news': ThsCrawler(),
        }

    def crawl_and_save(self, hours=12):
        """
        爬取所有新闻源并分别保存
        
        Args:
            hours: 获取多少小时内的新闻，默认12小时
        """
        print("开始爬取财经新闻...")
        print("=" * 50)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        for source_key, crawler in self.crawlers.items():
            try:
                print(f"\n正在爬取{crawler.source_name}新闻...")

                # 爬取新闻
                news_list = crawler.get_news(hours=hours)
                print(f"{crawler.source_name}: 获取到 {len(news_list)} 条新闻")

                # 生成文件名：时间戳_来源.txt
                filename = f"{timestamp}_{source_key}.txt"

                # 保存文件
                if news_list:
                    crawler.save_to_txt(news_list, filename)
                else:
                    print(f"{crawler.source_name}: 未获取到{hours}小时内的新闻")

                # 添加延迟避免频繁请求
                time.sleep(2)

            except Exception as e:
                print(f"爬取{crawler.source_name}新闻时出错: {e}")
                continue

        print("\n" + "=" * 50)
        print("所有新闻源爬取完成！")


def main():
    """主函数"""
    manager = NewsCrawlerManager()

    try:
        manager.crawl_and_save(hours=12)
    except KeyboardInterrupt:
        print("\n用户中断爬取")
    except Exception as e:
        print(f"程序运行出错: {e}")


if __name__ == '__main__':
    main()
