import jieba
import re
from collections import Counter
import numpy as np
from datetime import datetime

class SentimentAnalyzer:
    def __init__(self):
        # 情感词典
        self.positive_words = {
            '利好', '增长', '上涨', '突破', '创新', '成功', '优秀', '领先', '突破性', '重大',
            '积极', '正面', '乐观', '看好', '强劲', '稳定', '提升', '改善', '发展', '进步',
            '合作', '共赢', '机遇', '前景', '希望', '信心', '支持', '认可', '赞誉', '好评'
        }
        
        self.negative_words = {
            '下跌', '下滑', '亏损', '失败', '问题', '风险', '危机', '困难', '挑战', '压力',
            '负面', '消极', '悲观', '担忧', '恐慌', '动荡', '不稳定', '下降', '恶化', '退步',
            '冲突', '矛盾', '威胁', '危险', '损失', '伤害', '批评', '质疑', '争议', '丑闻'
        }
        
        # 权重词典
        self.weight_words = {
            '非常': 2.0, '极其': 2.0, '特别': 1.5, '十分': 1.5, '很': 1.3, '比较': 1.2,
            '有点': 0.8, '稍微': 0.7, '略微': 0.7, '几乎': 0.5, '差不多': 0.5
        }
        
        # 否定词
        self.negation_words = {'不', '没', '无', '非', '未', '别', '莫', '勿', '毋', '弗'}
    
    def analyze_sentiment(self, news_data):
        """分析新闻情感"""
        if not news_data:
            return self._empty_analysis()
        
        # 统计信息
        total_news = len(news_data)
        source_stats = {}
        sentiment_scores = []
        
        # 分析每条新闻
        for news in news_data:
            # 获取文本内容
            text = f"{news.get('title', '')} {news.get('summary', '')}"
            
            # 计算情感分数
            score = self._calculate_sentiment_score(text)
            sentiment_scores.append(score)
            
            # 统计来源
            source = news.get('source_name', '未知')
            if source not in source_stats:
                source_stats[source] = {'count': 0, 'total_score': 0}
            source_stats[source]['count'] += 1
            source_stats[source]['total_score'] += score
        
        # 计算整体情感
        avg_sentiment = np.mean(sentiment_scores) if sentiment_scores else 0
        sentiment_label = self._get_sentiment_label(avg_sentiment)
        
        # 计算来源平均情感
        for source in source_stats:
            source_stats[source]['avg_score'] = source_stats[source]['total_score'] / source_stats[source]['count']
            source_stats[source]['sentiment'] = self._get_sentiment_label(source_stats[source]['avg_score'])
        
        # 关键词分析
        keywords = self._extract_keywords(news_data)
        
        # 时间分布
        time_distribution = self._analyze_time_distribution(news_data)
        
        return {
            'overall_sentiment': {
                'score': round(avg_sentiment, 3),
                'label': sentiment_label,
                'description': self._get_sentiment_description(avg_sentiment)
            },
            'source_analysis': source_stats,
            'keyword_analysis': keywords,
            'time_distribution': time_distribution,
            'statistics': {
                'total_news': total_news,
                'positive_count': len([s for s in sentiment_scores if s > 0.1]),
                'negative_count': len([s for s in sentiment_scores if s < -0.1]),
                'neutral_count': len([s for s in sentiment_scores if -0.1 <= s <= 0.1])
            },
            'analysis_time': datetime.now().isoformat()
        }
    
    def _calculate_sentiment_score(self, text):
        """计算情感分数"""
        if not text:
            return 0
        
        # 分词
        words = list(jieba.cut(text))
        
        score = 0
        negation_count = 0
        
        for i, word in enumerate(words):
            word_score = 0
            
            # 检查是否为正向词
            if word in self.positive_words:
                word_score = 1
            # 检查是否为负向词
            elif word in self.negative_words:
                word_score = -1
            
            if word_score != 0:
                # 检查权重词
                weight = 1.0
                if i > 0 and words[i-1] in self.weight_words:
                    weight = self.weight_words[words[i-1]]
                
                # 检查否定词
                negation = False
                for j in range(max(0, i-3), i):
                    if words[j] in self.negation_words:
                        negation = True
                        break
                
                if negation:
                    word_score = -word_score
                    negation_count += 1
                
                score += word_score * weight
        
        # 归一化分数
        if len(words) > 0:
            score = score / len(words)
        
        return score
    
    def _get_sentiment_label(self, score):
        """获取情感标签"""
        if score > 0.1:
            return 'positive'
        elif score < -0.1:
            return 'negative'
        else:
            return 'neutral'
    
    def _get_sentiment_description(self, score):
        """获取情感描述"""
        if score > 0.3:
            return '非常积极'
        elif score > 0.1:
            return '较为积极'
        elif score > -0.1:
            return '中性'
        elif score > -0.3:
            return '较为消极'
        else:
            return '非常消极'
    
    def _extract_keywords(self, news_data):
        """提取关键词"""
        all_text = ' '.join([
            f"{news.get('title', '')} {news.get('summary', '')}"
            for news in news_data
        ])
        
        # 分词
        words = list(jieba.cut(all_text))
        
        # 过滤停用词和短词
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        filtered_words = [word for word in words if len(word) > 1 and word not in stop_words]
        
        # 统计词频
        word_counts = Counter(filtered_words)
        
        # 返回前10个关键词
        return [{'word': word, 'count': count} for word, count in word_counts.most_common(10)]
    
    def _analyze_time_distribution(self, news_data):
        """分析时间分布"""
        time_stats = {
            'today': 0,
            'yesterday': 0,
            'this_week': 0,
            'this_month': 0,
            'older': 0
        }
        
        current_time = datetime.now()
        
        for news in news_data:
            crawl_time = news.get('crawl_time')
            if crawl_time:
                try:
                    news_time = datetime.fromisoformat(crawl_time.replace('Z', '+00:00'))
                    time_diff = current_time - news_time
                    
                    if time_diff.days == 0:
                        time_stats['today'] += 1
                    elif time_diff.days == 1:
                        time_stats['yesterday'] += 1
                    elif time_diff.days <= 7:
                        time_stats['this_week'] += 1
                    elif time_diff.days <= 30:
                        time_stats['this_month'] += 1
                    else:
                        time_stats['older'] += 1
                except:
                    time_stats['older'] += 1
            else:
                time_stats['older'] += 1
        
        return time_stats
    
    def _empty_analysis(self):
        """返回空分析结果"""
        return {
            'overall_sentiment': {
                'score': 0,
                'label': 'neutral',
                'description': '暂无数据'
            },
            'source_analysis': {},
            'keyword_analysis': [],
            'time_distribution': {
                'today': 0,
                'yesterday': 0,
                'this_week': 0,
                'this_month': 0,
                'older': 0
            },
            'statistics': {
                'total_news': 0,
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0
            },
            'analysis_time': datetime.now().isoformat()
        }

# 测试代码
if __name__ == "__main__":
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
    
    result = analyzer.analyze_sentiment(test_news)
    print("情感分析结果:")
    print(f"整体情感: {result['overall_sentiment']['label']} ({result['overall_sentiment']['score']})")
    print(f"描述: {result['overall_sentiment']['description']}")
    print(f"关键词: {[kw['word'] for kw in result['keyword_analysis'][:5]]}") 