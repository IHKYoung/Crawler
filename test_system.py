#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
舆情检测系统测试脚本
"""

import sys
import time
from datetime import datetime

def test_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        from crawler import NewsCrawler
        print("✅ NewsCrawler 导入成功")
    except ImportError as e:
        print(f"❌ NewsCrawler 导入失败: {e}")
        return False
    
    try:
        from analyzer import SentimentAnalyzer
        print("✅ SentimentAnalyzer 导入成功")
    except ImportError as e:
        print(f"❌ SentimentAnalyzer 导入失败: {e}")
        return False
    
    try:
        from app import app
        print("✅ Flask应用导入成功")
    except ImportError as e:
        print(f"❌ Flask应用导入失败: {e}")
        return False
    
    return True

def test_crawler():
    """测试爬虫功能"""
    print("\n🕷️  测试爬虫功能...")
    
    try:
        from crawler import NewsCrawler
        crawler = NewsCrawler()
        
        # 测试爬取少量新闻
        test_keyword = "人工智能"
        print(f"正在测试爬取关键词: {test_keyword}")
        
        news_data = crawler.crawl_news(test_keyword, max_results=5)
        
        if news_data:
            print(f"✅ 爬取成功，获取到 {len(news_data)} 条新闻")
            for i, news in enumerate(news_data[:2], 1):
                print(f"  新闻{i}: {news.get('title', '无标题')}")
        else:
            print("⚠️  未获取到新闻数据（可能是网络问题）")
        
        return True
        
    except Exception as e:
        print(f"❌ 爬虫测试失败: {e}")
        return False

def test_analyzer():
    """测试情感分析功能"""
    print("\n💭 测试情感分析功能...")
    
    try:
        from analyzer import SentimentAnalyzer
        analyzer = SentimentAnalyzer()
        
        # 测试数据
        test_news = [
            {
                'title': '人工智能技术取得重大突破',
                'summary': '最新研究显示，AI技术在多个领域都有显著进步',
                'source_name': '科技日报',
                'crawl_time': datetime.now().isoformat()
            },
            {
                'title': '股市出现大幅下跌',
                'summary': '受多种因素影响，市场表现不佳',
                'source_name': '财经网',
                'crawl_time': datetime.now().isoformat()
            }
        ]
        
        # 进行情感分析
        result = analyzer.analyze_sentiment(test_news)
        
        print(f"✅ 情感分析完成")
        print(f"  整体情感: {result['overall_sentiment']['label']}")
        print(f"  情感分数: {result['overall_sentiment']['score']}")
        print(f"  描述: {result['overall_sentiment']['description']}")
        print(f"  关键词数量: {len(result['keyword_analysis'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ 情感分析测试失败: {e}")
        return False

def test_flask_app():
    """测试Flask应用"""
    print("\n🌐 测试Flask应用...")
    
    try:
        from app import app
        
        # 测试应用创建
        with app.test_client() as client:
            # 测试主页
            response = client.get('/')
            if response.status_code == 200:
                print("✅ 主页访问正常")
            else:
                print(f"❌ 主页访问失败: {response.status_code}")
                return False
            
            # 测试API端点
            response = client.get('/api/history')
            if response.status_code == 200:
                print("✅ API端点访问正常")
            else:
                print(f"❌ API端点访问失败: {response.status_code}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Flask应用测试失败: {e}")
        return False

def test_static_files():
    """测试静态文件"""
    print("\n📁 测试静态文件...")
    
    import os
    
    required_files = [
        'templates/index.html',
        'static/css/style.css',
        'static/js/app.js'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} 存在")
        else:
            print(f"❌ {file_path} 缺失")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"⚠️  缺少文件: {', '.join(missing_files)}")
        return False
    
    return True

def main():
    """主测试函数"""
    print("🧪 舆情检测系统测试")
    print("=" * 50)
    
    tests = [
        ("模块导入", test_imports),
        ("静态文件", test_static_files),
        ("Flask应用", test_flask_app),
        ("情感分析", test_analyzer),
        ("爬虫功能", test_crawler)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 测试: {test_name}")
        print("-" * 30)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统可以正常运行")
        print("\n🚀 启动系统:")
        print("python run.py")
    else:
        print("⚠️  部分测试失败，请检查相关配置")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 