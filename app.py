from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
from datetime import datetime
import json
from crawler import NewsCrawler
from analyzer import SentimentAnalyzer
import threading
import time

app = Flask(__name__)
CORS(app)

# 全局变量存储爬取结果
crawled_data = {}
analysis_results = {}

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search():
    """搜索API"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        
        if not keyword:
            return jsonify({'error': '请输入关键词'}), 400
        
        # 创建爬虫实例
        crawler = NewsCrawler()
        
        # 开始爬取（异步）
        def crawl_async():
            global crawled_data, analysis_results
            try:
                # 爬取新闻
                news_data = crawler.crawl_news(keyword)
                crawled_data[keyword] = news_data
                
                # 分析情感
                analyzer = SentimentAnalyzer()
                analysis = analyzer.analyze_sentiment(news_data)
                analysis_results[keyword] = analysis
                
                print(f"爬取完成: {keyword}, 获取到 {len(news_data)} 条新闻")
            except Exception as e:
                print(f"爬取失败: {str(e)}")
        
        # 启动异步爬取
        thread = threading.Thread(target=crawl_async)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'message': '搜索已开始，请稍后查看结果',
            'keyword': keyword,
            'status': 'processing'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/results/<keyword>')
def get_results(keyword):
    """获取搜索结果"""
    try:
        news_data = crawled_data.get(keyword, [])
        analysis = analysis_results.get(keyword, {})
        
        return jsonify({
            'keyword': keyword,
            'news_count': len(news_data),
            'news_data': news_data,
            'analysis': analysis,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status/<keyword>')
def get_status(keyword):
    """获取爬取状态"""
    has_data = keyword in crawled_data
    has_analysis = keyword in analysis_results
    
    return jsonify({
        'keyword': keyword,
        'has_data': has_data,
        'has_analysis': has_analysis,
        'news_count': len(crawled_data.get(keyword, [])),
        'status': 'completed' if has_data else 'processing'
    })

@app.route('/api/sources')
def get_sources():
    """获取新闻源状态"""
    try:
        crawler = NewsCrawler()
        sources = crawler.get_source_status()
        return jsonify({
            'sources': sources,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sources/<source_name>/<action>', methods=['POST'])
def manage_source(source_name, action):
    """管理新闻源（启用/禁用）"""
    try:
        crawler = NewsCrawler()
        
        if action == 'enable':
            success = crawler.enable_source(source_name)
        elif action == 'disable':
            success = crawler.disable_source(source_name)
        else:
            return jsonify({'error': '无效的操作'}), 400
        
        return jsonify({
            'success': success,
            'message': f'已{action}新闻源: {source_name}' if success else f'操作失败: {source_name}',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history')
def get_history():
    """获取搜索历史"""
    history = []
    for keyword in crawled_data.keys():
        history.append({
            'keyword': keyword,
            'news_count': len(crawled_data[keyword]),
            'has_analysis': keyword in analysis_results,
            'timestamp': datetime.now().isoformat()
        })
    
    return jsonify({'history': history})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 