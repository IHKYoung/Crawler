#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新闻功能：摘要、标题跳转、原始时间
"""

def test_news_features():
    """测试新闻功能"""
    print("🧪 测试新闻功能")
    print("=" * 50)
    
    try:
        from crawler import NewsCrawler
        
        # 创建爬虫实例
        crawler = NewsCrawler()
        
        # 测试爬取
        print("📰 测试新闻爬取...")
        results = crawler.crawl_news("人工智能", 3)
        
        if not results:
            print("❌ 没有爬取到新闻数据")
            return False
        
        print(f"✅ 成功爬取到 {len(results)} 条新闻")
        print()
        
        # 检查每条新闻的功能
        for i, news in enumerate(results, 1):
            print(f"📋 新闻 {i}:")
            print(f"   标题: {news.get('title', '无标题')}")
            print(f"   摘要: {news.get('summary', '无摘要')[:100]}...")
            print(f"   链接: {news.get('link', '无链接')}")
            print(f"   原始时间: {news.get('original_time', '无时间信息')}")
            print(f"   来源: {news.get('source_name', '未知来源')}")
            print()
        
        # 检查功能完整性
        has_summary = any(news.get('summary') for news in results)
        has_links = any(news.get('link') for news in results)
        has_original_time = any(news.get('original_time') for news in results)
        
        print("📊 功能检查结果:")
        print(f"   ✅ 摘要功能: {'正常' if has_summary else '需要改进'}")
        print(f"   ✅ 标题跳转: {'正常' if has_links else '需要改进'}")
        print(f"   ✅ 原始时间: {'正常' if has_original_time else '需要改进'}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_news_features()
    exit(0 if success else 1) 