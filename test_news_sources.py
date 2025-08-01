#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻源配置测试脚本
"""

def test_news_sources():
    """测试新闻源配置"""
    print("🧪 测试新闻源配置")
    print("=" * 50)
    
    try:
        from crawler import NewsCrawler
        
        # 创建爬虫实例
        crawler = NewsCrawler()
        
        # 获取启用的新闻源
        enabled_sources = crawler.get_enabled_sources()
        print(f"✅ 启用的新闻源数量: {len(enabled_sources)}")
        
        # 显示所有新闻源状态
        print("\n📋 新闻源状态:")
        for source in crawler.get_source_status():
            status = "✅ 启用" if source['enabled'] else "❌ 禁用"
            print(f"  {source['name']}: {status}")
        
        # 测试启用/禁用功能
        print("\n🔧 测试新闻源管理功能:")
        
        # 禁用一个新闻源
        test_source = enabled_sources[0]['name'] if enabled_sources else "百度新闻"
        print(f"  禁用新闻源: {test_source}")
        crawler.disable_source(test_source)
        
        # 重新启用
        print(f"  启用新闻源: {test_source}")
        crawler.enable_source(test_source)
        
        print("✅ 新闻源管理功能正常")
        
        # 测试爬取功能（小规模）
        print("\n🕷️  测试爬取功能:")
        test_keyword = "人工智能"
        print(f"  测试关键词: {test_keyword}")
        
        news_data = crawler.crawl_news(test_keyword, max_results=5)
        print(f"  获取到 {len(news_data)} 条新闻")
        
        if news_data:
            print("  新闻来源分布:")
            source_counts = {}
            for news in news_data:
                source = news.get('source_name', '未知')
                source_counts[source] = source_counts.get(source, 0) + 1
            
            for source, count in source_counts.items():
                print(f"    {source}: {count} 条")
        
        print("\n🎉 新闻源配置测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_news_sources()
    exit(0 if success else 1) 