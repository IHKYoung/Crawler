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
                'url': 'https://search.163.com/search',
                'params': {'keyword': '', 'type': 'news'},
                'parser': self._parse_netease_news,
                'enabled': True
            },
            {
                'name': '腾讯新闻',
                'url': 'https://search.qq.com/search',
                'params': {'q': '', 'type': 'news'},
                'parser': self._parse_tencent_news,
                'enabled': True
            }
        ]
    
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
                summary_elem = item.find('div', class_='c-summary')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='c-author')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '百度新闻',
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
                summary_elem = item.find('p', class_='txt-info')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='citeurl')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '搜狗新闻',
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
                summary_elem = item.find('p', class_='res-desc')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='res-linkinfo')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '360新闻',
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
                summary_elem = item.find('p', class_='snippet')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='source')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '必应新闻',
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
                summary_elem = item.find('p', class_='abstract')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='source')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '今日头条',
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
                summary_elem = item.find('p', class_='content')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='source')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '新浪新闻',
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
                summary_elem = item.find('p', class_='summary')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='source')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '网易新闻',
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
                summary_elem = item.find('p', class_='summary')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取来源和时间
                source_elem = item.find('span', class_='source')
                source = source_elem.get_text(strip=True) if source_elem else ''
                
                if title and keyword.lower() in title.lower():
                    news_list.append({
                        'title': title,
                        'summary': summary,
                        'link': link,
                        'source': source,
                        'source_name': '腾讯新闻',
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