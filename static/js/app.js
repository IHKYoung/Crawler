// 全局变量
let currentKeyword = '';
let currentResults = null;
let searchHistory = [];

// DOM元素
const keywordInput = document.getElementById('keywordInput');
const searchBtn = document.getElementById('searchBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingOverlay = document.getElementById('loadingOverlay');

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadSearchHistory();
});

// 初始化事件监听器
function initializeEventListeners() {
    // 搜索按钮点击事件
    searchBtn.addEventListener('click', handleSearch);
    
    // 回车键搜索
    keywordInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleSearch();
        }
    });
    
    // 新闻过滤按钮
    document.getElementById('allNewsBtn').addEventListener('click', () => filterNews('all'));
    document.getElementById('positiveNewsBtn').addEventListener('click', () => filterNews('positive'));
    document.getElementById('neutralNewsBtn').addEventListener('click', () => filterNews('neutral'));
    document.getElementById('negativeNewsBtn').addEventListener('click', () => filterNews('negative'));
    
    // 新闻源管理
    document.getElementById('sourceManageBtn').addEventListener('click', loadSourceSettings);
    document.getElementById('saveSourceSettings').addEventListener('click', saveSourceSettings);
}

// 处理搜索
async function handleSearch() {
    const keyword = keywordInput.value.trim();
    
    if (!keyword) {
        showAlert('请输入搜索关键词', 'warning');
        return;
    }
    
    currentKeyword = keyword;
    showLoading(true);
    
    try {
        // 发送搜索请求
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ keyword: keyword })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            await pollResults(keyword);
        } else {
            showAlert(data.error || '搜索失败', 'danger');
            hideLoading();
        }
        
    } catch (error) {
        console.error('搜索错误:', error);
        showAlert('网络错误，请稍后重试', 'danger');
        hideLoading();
    }
}

// 轮询获取结果
async function pollResults(keyword) {
    let attempts = 0;
    const maxAttempts = 60; // 最多等待5分钟
    
    const poll = async () => {
        try {
            const response = await fetch(`/api/status/${encodeURIComponent(keyword)}`);
            const status = await response.json();
            
            if (status.has_data) {
                // 获取完整结果
                const resultsResponse = await fetch(`/api/results/${encodeURIComponent(keyword)}`);
                const results = await resultsResponse.json();
                
                if (resultsResponse.ok) {
                    currentResults = results;
                    displayResults(results);
                    hideLoading();
                    addToHistory(keyword, results.news_count);
                    return;
                }
            }
            
            attempts++;
            if (attempts >= maxAttempts) {
                showAlert('搜索超时，请稍后重试', 'warning');
                hideLoading();
                return;
            }
            
            // 继续轮询
            setTimeout(poll, 5000);
            
        } catch (error) {
            console.error('轮询错误:', error);
            showAlert('获取结果失败', 'danger');
            hideLoading();
        }
    };
    
    poll();
}

// 显示搜索结果
function displayResults(results) {
    // 更新统计信息
    updateStatistics(results);
    
    // 更新情感分析
    updateSentimentAnalysis(results.analysis);
    
    // 更新关键词
    updateKeywords(results.analysis.keyword_analysis);
    
    // 显示新闻列表
    displayNewsList(results.news_data);
    
    // 显示结果区域
    resultsSection.classList.remove('d-none');
    resultsSection.classList.add('fade-in');
    
    // 滚动到结果区域
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// 更新统计信息
function updateStatistics(results) {
    const stats = results.analysis.statistics;
    
    document.getElementById('totalNews').textContent = stats.total_news;
    document.getElementById('positiveNews').textContent = stats.positive_count;
    document.getElementById('neutralNews').textContent = stats.neutral_count;
    document.getElementById('negativeNews').textContent = stats.negative_count;
}

// 更新情感分析
function updateSentimentAnalysis(analysis) {
    const sentiment = analysis.overall_sentiment;
    
    document.getElementById('sentimentLabel').textContent = getSentimentLabel(sentiment.label);
    document.getElementById('sentimentDescription').textContent = sentiment.description;
    document.getElementById('sentimentScore').textContent = sentiment.score;
    
    // 更新进度条
    const progressBar = document.getElementById('sentimentProgress');
    const percentage = Math.abs(sentiment.score) * 100;
    progressBar.style.width = `${Math.min(percentage, 100)}%`;
    
    // 设置进度条颜色
    if (sentiment.label === 'positive') {
        progressBar.className = 'progress-bar bg-success';
    } else if (sentiment.label === 'negative') {
        progressBar.className = 'progress-bar bg-danger';
    } else {
        progressBar.className = 'progress-bar bg-warning';
    }
}

// 更新关键词
function updateKeywords(keywords) {
    const container = document.getElementById('keywordsContainer');
    
    if (keywords.length === 0) {
        container.innerHTML = '<p class="text-muted text-center">暂无关键词数据</p>';
        return;
    }
    
    let html = '';
    keywords.forEach(keyword => {
        html += `<span class="keyword-tag">${keyword.word} (${keyword.count})</span>`;
    });
    
    container.innerHTML = html;
}

// 显示新闻列表
function displayNewsList(newsData) {
    const container = document.getElementById('newsContainer');
    
    if (!newsData || newsData.length === 0) {
        container.innerHTML = '<p class="text-muted text-center">暂无新闻数据</p>';
        return;
    }
    
    let html = '';
    newsData.forEach(news => {
        const sentiment = getNewsSentiment(news);
        const sentimentClass = `sentiment-${sentiment}`;
        const sentimentLabel = getSentimentLabel(sentiment);
        
        // 确保链接有效
        const link = news.link && news.link.trim() ? news.link : '#';
        const hasValidLink = news.link && news.link.trim() && !news.link.startsWith('#');
        
        // 格式化摘要
        const summary = news.summary ? news.summary.trim() : '暂无摘要';
        
        // 格式化时间显示
        const originalTime = news.original_time ? news.original_time.trim() : '';
        const crawlTime = formatTime(news.crawl_time);
        
        html += `
            <div class="news-item" data-sentiment="${sentiment}">
                <div class="d-flex justify-content-between align-items-start mb-2">
                    <div class="news-title flex-grow-1">
                        <a href="${link}" 
                           target="_blank" 
                           class="text-decoration-none ${hasValidLink ? 'text-primary' : 'text-muted'}"
                           ${!hasValidLink ? 'onclick="return false;"' : ''}
                           title="${hasValidLink ? '点击查看原文' : '链接不可用'}">
                            ${news.title}
                            ${hasValidLink ? '<i class="fas fa-external-link-alt ms-1" style="font-size: 0.8em;"></i>' : ''}
                        </a>
                    </div>
                    <span class="sentiment-badge ${sentimentClass} ms-2">${sentimentLabel}</span>
                </div>
                <div class="news-summary mb-2">
                    <i class="fas fa-align-left me-1 text-muted"></i>
                    ${summary}
                </div>
                <div class="news-meta">
                    <span class="news-source">
                        <i class="fas fa-newspaper me-1"></i>
                        ${news.source_name}
                    </span>
                    ${originalTime ? `
                        <span class="news-time">
                            <i class="fas fa-clock me-1"></i>
                            发布时间: ${originalTime}
                        </span>
                    ` : ''}
                    <span class="news-time">
                        <i class="fas fa-download me-1"></i>
                        采集时间: ${crawlTime}
                    </span>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// 过滤新闻
function filterNews(filter) {
    const newsItems = document.querySelectorAll('.news-item');
    
    newsItems.forEach(item => {
        const sentiment = item.dataset.sentiment;
        
        if (filter === 'all' || sentiment === filter) {
            item.style.display = 'block';
        } else {
            item.style.display = 'none';
        }
    });
    
    // 更新按钮状态
    updateFilterButtons(filter);
}

// 更新过滤按钮状态
function updateFilterButtons(activeFilter) {
    const buttons = ['allNewsBtn', 'positiveNewsBtn', 'neutralNewsBtn', 'negativeNewsBtn'];
    
    buttons.forEach(btnId => {
        const btn = document.getElementById(btnId);
        if (btnId.replace('Btn', '') === activeFilter) {
            btn.classList.remove('btn-outline-primary', 'btn-outline-success', 'btn-outline-warning', 'btn-outline-danger');
            btn.classList.add('btn-primary');
        } else {
            btn.classList.remove('btn-primary');
            if (btnId.includes('Positive')) {
                btn.classList.add('btn-outline-success');
            } else if (btnId.includes('Neutral')) {
                btn.classList.add('btn-outline-warning');
            } else if (btnId.includes('Negative')) {
                btn.classList.add('btn-outline-danger');
            } else {
                btn.classList.add('btn-outline-primary');
            }
        }
    });
}

// 获取新闻情感
function getNewsSentiment(news) {
    // 简单的基于关键词的情感判断
    const text = `${news.title} ${news.summary}`.toLowerCase();
    const positiveWords = ['利好', '增长', '突破', '成功', '优秀', '积极'];
    const negativeWords = ['下跌', '下滑', '亏损', '失败', '问题', '风险'];
    
    let positiveCount = 0;
    let negativeCount = 0;
    
    positiveWords.forEach(word => {
        if (text.includes(word)) positiveCount++;
    });
    
    negativeWords.forEach(word => {
        if (text.includes(word)) negativeCount++;
    });
    
    if (positiveCount > negativeCount) return 'positive';
    if (negativeCount > positiveCount) return 'negative';
    return 'neutral';
}

// 获取情感标签
function getSentimentLabel(label) {
    const labels = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    };
    return labels[label] || '中性';
}

// 格式化时间
function formatTime(timeString) {
    if (!timeString) return '';
    
    try {
        const date = new Date(timeString);
        return date.toLocaleString('zh-CN');
    } catch (e) {
        return timeString;
    }
}

// 显示加载动画
function showLoading(show) {
    if (show) {
        loadingOverlay.classList.remove('d-none');
    } else {
        loadingOverlay.classList.add('d-none');
    }
}

// 隐藏加载动画
function hideLoading() {
    showLoading(false);
}

// 显示提示信息
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.querySelector('.container').insertBefore(alertDiv, document.querySelector('.row'));
    
    // 自动消失
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// 加载搜索历史
async function loadSearchHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (response.ok) {
            searchHistory = data.history;
            displaySearchHistory();
        }
    } catch (error) {
        console.error('加载历史记录失败:', error);
    }
}

// 显示搜索历史
function displaySearchHistory() {
    const container = document.getElementById('historyContainer');
    
    if (searchHistory.length === 0) {
        container.innerHTML = '<p class="text-muted text-center">暂无搜索历史</p>';
        return;
    }
    
    let html = '';
    searchHistory.forEach(item => {
        html += `
            <div class="history-item" onclick="loadHistoryItem('${item.keyword}')">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <strong>${item.keyword}</strong>
                        <span class="badge bg-primary ms-2">${item.news_count} 条新闻</span>
                    </div>
                    <small class="text-muted">${formatTime(item.timestamp)}</small>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// 加载历史项目
async function loadHistoryItem(keyword) {
    keywordInput.value = keyword;
    await handleSearch();
}

// 添加到历史记录
function addToHistory(keyword, newsCount) {
    const historyItem = {
        keyword: keyword,
        news_count: newsCount,
        timestamp: new Date().toISOString()
    };
    
    // 避免重复
    const existingIndex = searchHistory.findIndex(item => item.keyword === keyword);
    if (existingIndex !== -1) {
        searchHistory.splice(existingIndex, 1);
    }
    
    searchHistory.unshift(historyItem);
    
    // 限制历史记录数量
    if (searchHistory.length > 10) {
        searchHistory = searchHistory.slice(0, 10);
    }
    
    displaySearchHistory();
}

// 新闻源管理功能
async function loadSourceSettings() {
    try {
        const response = await fetch('/api/sources');
        const data = await response.json();
        
        if (response.ok) {
            displaySourceSettings(data.sources);
        } else {
            showAlert('加载新闻源设置失败', 'danger');
        }
    } catch (error) {
        console.error('加载新闻源设置错误:', error);
        showAlert('网络错误，请稍后重试', 'danger');
    }
}

function displaySourceSettings(sources) {
    const sourceList = document.getElementById('sourceList');
    sourceList.innerHTML = '';
    
    sources.forEach(source => {
        const sourceCard = document.createElement('div');
        sourceCard.className = 'col-md-6 mb-3';
        sourceCard.innerHTML = `
            <div class="card ${source.enabled ? 'border-success' : 'border-secondary'}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center">
                        <div>
                            <h6 class="card-title mb-1">${source.name}</h6>
                            <small class="text-muted">${source.url}</small>
                        </div>
                        <div class="form-check form-switch">
                            <input class="form-check-input" type="checkbox" 
                                   id="source_${source.name}" 
                                   ${source.enabled ? 'checked' : ''}>
                            <label class="form-check-label" for="source_${source.name}">
                                ${source.enabled ? '启用' : '禁用'}
                            </label>
                        </div>
                    </div>
                </div>
            </div>
        `;
        sourceList.appendChild(sourceCard);
    });
}

async function saveSourceSettings() {
    try {
        const sourceList = document.getElementById('sourceList');
        const checkboxes = sourceList.querySelectorAll('input[type="checkbox"]');
        
        for (const checkbox of checkboxes) {
            const sourceName = checkbox.id.replace('source_', '');
            const action = checkbox.checked ? 'enable' : 'disable';
            
            const response = await fetch(`/api/sources/${encodeURIComponent(sourceName)}/${action}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            if (!response.ok) {
                console.error(`设置新闻源失败: ${sourceName}`, data.error);
            }
        }
        
        showAlert('新闻源设置已保存', 'success');
        
        // 关闭模态框
        const modal = bootstrap.Modal.getInstance(document.getElementById('sourceModal'));
        modal.hide();
        
    } catch (error) {
        console.error('保存新闻源设置错误:', error);
        showAlert('保存设置失败，请稍后重试', 'danger');
    }
} 