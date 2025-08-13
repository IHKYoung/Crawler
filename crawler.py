import requests
from bs4 import BeautifulSoup
import time
import random
from fake_useragent import UserAgent
import re
from datetime import datetime
import json

class NewsCrawler:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        # 新闻源配置
        self.news_sources = [
            {
                'name': '百度新闻',
                'url': 'https://www.baidu.com/s',
                'params': {'wd': '', 'tn': 'news'},
                'parser': self._parse_baidu_news,
                'enabled': True
            },
            {
                'name': '搜狗新闻',
                'url': 'https://www.sogou.com/web',
                'params': {'query': '', 'ie': 'utf8'},
                'parser': self._parse_sogou_news,
                'enabled': True
            },
            {
                'name': '360新闻',
                'url': 'https://www.so.com/s',
                'params': {'q': '', 'src': 'news'},
                'parser': self._parse_360_news,
                'enabled': True
            },
            {
                'name': '必应新闻',
                'url': 'https://cn.bing.com/news/search',
                'params': {'q': ''},
                'parser': self._parse_bing_news,
                'enabled': True
            },
            {
                'name': '今日头条',
                'url': 'https://www.toutiao.com/search',
                'params': {'keyword': ''},
                'parser': self._parse_toutiao_news,
                'enabled': True
            },
            {
                'name': '新浪新闻',
                'url': 'https://search.sina.com.cn',
                'params': {'q': '', 'c': 'news'},
                'parser': self._parse_sina_news,
                'enabled': True
            },
            {
                'name': '网易新闻',
                'url': 'https://163.com/search',
                'params': {'keyword': '', 'type': 'news'},
                'parser': self._parse_netease_news,
                'enabled': True
            },
            {
                'name': '腾讯新闻',
                'url': 'https://news.qq.com/search',
                'params': {'q': '', 'type': 'news'},
                'parser': self._parse_tencent_news,
                'enabled': True
            }
        ]
    
    def _extract_time(self, text):
        """从文本中提取时间信息"""
        if not text:
            return None
            
        # 清理文本
        text = text.strip()
        
        # 常见的时间格式正则表达式
        time_patterns = [
            r'(\d{4}年\d{1,2}月\d{1,2}日)',  # 2023年12月25日
            r'(\d{4}-\d{1,2}-\d{1,2})',     # 2023-12-25
            r'(\d{1,2}月\d{1,2}日)',        # 12月25日
            r'(\d{1,2}小时前)',              # 2小时前
            r'(\d{1,2}分钟前)',              # 30分钟前
            r'(\d{1,2}天前)',                # 3天前
            r'(\d{1,2}:\d{1,2})',           # 14:30
            r'(\d{4}/\d{1,2}/\d{1,2})',    # 2023/12/25
            r'(\d{4}\.\d{1,2}\.\d{1,2})',  # 2023.12.25
            r'(\d{1,2}-\d{1,2})',           # 12-25
            r'(\d{1,2}/\d{1,2})',           # 12/25
            r'(\d{1,2}:\d{1,2}:\d{1,2})',  # 14:30:25
            r'(\d{4}年\d{1,2}月)',          # 2023年12月
            r'(\d{1,2}月\d{1,2}日\d{1,2}:\d{1,2})',  # 12月25日14:30
            r'(\d{4}-\d{1,2}-\d{1,2}\s+\d{1,2}:\d{1,2})',  # 2023-12-25 14:30
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_summary(self, item, selectors):
        """提取新闻摘要"""
        for selector in selectors:
            elem = item.select_one(selector)
            if elem:
                summary = elem.get_text(strip=True)
                if summary and len(summary) > 10:
                    # 清理摘要文本
                    summary = re.sub(r'\s+', ' ', summary)  # 清理多余空格
                    summary = summary.strip()
                    return summary[:200] + '...' if len(summary) > 200 else summary
        return ''
    
    def _extract_source_and_time(self, item, source_selectors, time_selectors):
        """提取来源和时间信息"""
        source = ''
        original_time = None
        
        # 提取来源
        for selector in source_selectors:
            elem = item.select_one(selector)
            if elem:
                source = elem.get_text(strip=True)
                if source and len(source) > 0:
                    break
        
        # 提取时间 - 尝试多个选择器
        for selector in time_selectors:
            elem = item.select_one(selector)
            if elem:
                time_text = elem.get_text(strip=True)
                original_time = self._extract_time(time_text)
                if original_time:
                    break
        
        # 如果没有找到时间，尝试从整个item中提取
        if not original_time:
            full_text = item.get_text()
            original_time = self._extract_time(full_text)
        
        return source, original_time
    
    def crawl_news(self, keyword, max_results=50):
        """爬取新闻数据"""
        all_news = []
        
        # 只爬取启用的新闻源
        enabled_sources = [source for source in self.news_sources if source.get('enabled', True)]
        
        for source in enabled_sources:
            try:
                print(f"正在从 {source['name']} 爬取关键词: {keyword}")
                news_list = self._crawl_source(source, keyword, max_results // len(enabled_sources))
                all_news.extend(news_list)
                
                # 避免请求过于频繁
                time.sleep(random.uniform(1, 3))
                
            except Exception as e:
                print(f"从 {source['name']} 爬取失败: {str(e)}")
                continue
        
        # 去重和排序
        unique_news = self._deduplicate_news(all_news)
        return unique_news[:max_results]
    
    def get_enabled_sources(self):
        """获取启用的新闻源列表"""
        return [source for source in self.news_sources if source.get('enabled', True)]
    
    def enable_source(self, source_name):
        """启用指定新闻源"""
        for source in self.news_sources:
            if source['name'] == source_name:
                source['enabled'] = True
                print(f"已启用新闻源: {source_name}")
                return True
        print(f"未找到新闻源: {source_name}")
        return False
    
    def disable_source(self, source_name):
        """禁用指定新闻源"""
        for source in self.news_sources:
            if source['name'] == source_name:
                source['enabled'] = False
                print(f"已禁用新闻源: {source_name}")
                return True
        print(f"未找到新闻源: {source_name}")
        return False
    
    def get_source_status(self):
        """获取所有新闻源状态"""
        return [
            {
                'name': source['name'],
                'enabled': source.get('enabled', True),
                'url': source['url']
            }
            for source in self.news_sources
        ]
    
    def _crawl_source(self, source, keyword, max_results):
        """从单个新闻源爬取"""
        params = source['params'].copy()
        params[list(params.keys())[0]] = keyword
        
        try:
            response = self.session.get(
                source['url'], 
                params=params, 
                timeout=10
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            return source['parser'](soup, keyword)
            
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return []
    
    def _parse_baidu_news(self, soup, keyword):
        """解析百度新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='result')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'div.c-summary',
                    'div.c-span-last',
                    'p.c-summary'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.c-author', 'span.c-color-gray'],
                    ['span.c-color-gray', 'span.c-author']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '百度新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_sogou_news(self, soup, keyword):
        """解析搜狗新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='vrwrap')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.txt-info',
                    'p.vr-desc',
                    'div.txt-info'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.citeurl', 'span.s2'],
                    ['span.citeurl', 'span.s2']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '搜狗新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_360_news(self, soup, keyword):
        """解析360新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('li', class_='res-list')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.res-desc',
                    'div.res-desc',
                    'p.res-summary'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.res-linkinfo', 'span.res-source'],
                    ['span.res-linkinfo', 'span.res-time']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '360新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_bing_news(self, soup, keyword):
        """解析必应新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='news-card')
        
        for item in news_items:
            try:
                title_elem = item.find('h2')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.snippet',
                    'div.snippet',
                    'p.description'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.source', 'span.publisher'],
                    ['span.source', 'span.time']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '必应新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_toutiao_news(self, soup, keyword):
        """解析今日头条新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='feed-item')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.abstract',
                    'div.abstract',
                    'p.summary'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.source', 'span.author'],
                    ['span.source', 'span.time']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '今日头条',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_sina_news(self, soup, keyword):
        """解析新浪新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='box-result')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.content',
                    'div.content',
                    'p.summary'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.source', 'span.author'],
                    ['span.source', 'span.time']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '新浪新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_netease_news(self, soup, keyword):
        """解析网易新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='result-item')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.summary',
                    'div.summary',
                    'p.abstract'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.source', 'span.author'],
                    ['span.source', 'span.time']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '网易新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _parse_tencent_news(self, soup, keyword):
        """解析腾讯新闻"""
        news_list = []
        
        # 查找新闻结果
        news_items = soup.find_all('div', class_='result-item')
        
        for item in news_items:
            try:
                title_elem = item.find('h3')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a')['href'] if title_elem.find('a') else ''
                
                # 提取摘要
                summary = self._extract_summary(item, [
                    'p.summary',
                    'div.summary',
                    'p.abstract'
                ])
                
                # 提取来源和时间
                source, original_time = self._extract_source_and_time(
                    item,
                    ['span.source', 'span.author'],
                    ['span.source', 'span.time']
                )
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '腾讯新闻',
                        'original_time': original_time,
                        'crawl_time': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                continue
        
        return news_list
    
    def _deduplicate_news(self, news_list):
        """去重新闻"""
        seen_titles = set()
        unique_news = []
        
        for news in news_list:
            title = news['title'].strip()
            if title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)
        
        return unique_news
    
    def get_news_content(self, url):
        """获取新闻详细内容"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 移除脚本和样式
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 提取文本内容
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text[:1000]  # 限制长度
            
        except Exception as e:
            print(f"获取内容失败: {str(e)}")
            return ""

# 测试代码
if __name__ == "__main__":
    crawler = NewsCrawler()
    results = crawler.crawl_news("人工智能", 10)
    print(f"爬取到 {len(results)} 条新闻")
    for news in results:
        print(f"标题: {news['title']}")
        print(f"来源: {news['source_name']}")
        print("---") 