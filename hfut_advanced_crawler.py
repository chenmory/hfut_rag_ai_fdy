import requests
from bs4 import BeautifulSoup
import os
import time
import re
from urllib.parse import urljoin, urlparse
import logging
import json

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HfutAdvancedCrawler:
    def __init__(self, base_url, output_dir="hfut_advanced_content"):
        self.base_url = base_url
        self.output_dir = output_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            logger.info(f"创建输出目录: {output_dir}")
        
        # 创建元数据文件
        self.metadata_file = os.path.join(output_dir, "crawl_metadata.json")
        self.metadata = {
            "base_url": base_url,
            "crawl_time": time.strftime('%Y-%m-%d %H:%M:%S'),
            "files": []
        }
    
    def clean_filename(self, filename):
        """清理文件名，移除非法字符"""
        # 移除或替换非法字符
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # 限制文件名长度
        if len(filename) > 80:
            filename = filename[:80]
        return filename
    
    def get_page_content(self, url):
        """获取页面内容"""
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            response.encoding = 'utf-8'
            return response.text
        except Exception as e:
            logger.error(f"获取页面失败 {url}: {e}")
            return None
    
    def extract_links_from_hfut(self, html_content):
        """专门针对合肥工业大学网站提取链接"""
        soup = BeautifulSoup(html_content, 'html.parser')
        links = []
        
        # 查找表格中的链接（合肥工业大学网站常用表格布局）
        tables = soup.find_all('table')
        for table in tables:
            for link in table.find_all('a', href=True):
                href = link.get('href')
                text = link.get_text(strip=True)
                
                if href and text and len(text) > 2:  # 过滤掉太短的链接文本
                    full_url = urljoin(self.base_url, href)
                    
                    # 只处理同域名的链接
                    if urlparse(full_url).netloc == urlparse(self.base_url).netloc:
                        links.append({
                            'url': full_url,
                            'title': text,
                            'href': href
                        })
        
        # 如果没有找到表格链接，查找所有链接
        if not links:
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                text = link.get_text(strip=True)
                
                if href and text and len(text) > 2:
                    full_url = urljoin(self.base_url, href)
                    
                    if urlparse(full_url).netloc == urlparse(self.base_url).netloc:
                        links.append({
                            'url': full_url,
                            'title': text,
                            'href': href
                        })
        
        # 去重
        unique_links = []
        seen_urls = set()
        for link in links:
            if link['url'] not in seen_urls:
                unique_links.append(link)
                seen_urls.add(link['url'])
        
        return unique_links
    
    def extract_content_from_hfut(self, html_content, url):
        """专门针对合肥工业大学网站提取内容"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 移除脚本和样式
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # 获取标题
        title = soup.find('title')
        title_text = title.get_text(strip=True) if title else "无标题"
        
        # 查找主要内容区域
        content = ""
        
        # 合肥工业大学网站特定的内容选择器
        content_selectors = [
            '.content', '.main-content', '.article-content', 
            '.post-content', '.entry-content', '.text-content',
            '.container', '.wrapper', '.main', 'main', 'article',
            '.wp_articlecontent', '.v_news_content', '.read'
        ]
        
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                content = content_elem.get_text(separator='\n', strip=True)
                break
        
        # 如果没有找到特定容器，尝试查找文章内容
        if not content:
            # 查找可能包含文章内容的div
            article_divs = soup.find_all('div', class_=re.compile(r'content|article|text|read'))
            for div in article_divs:
                if len(div.get_text(strip=True)) > 100:  # 内容长度大于100字符
                    content = div.get_text(separator='\n', strip=True)
                    break
        
        # 如果还是没有找到，获取body内容
        if not content:
            body = soup.find('body')
            if body:
                content = body.get_text(separator='\n', strip=True)
        
        # 清理内容
        content = re.sub(r'\n\s*\n', '\n\n', content)  # 移除多余的空行
        content = re.sub(r'^\s+|\s+$', '', content, flags=re.MULTILINE)  # 移除行首行尾空白
        
        return {
            'title': title_text,
            'content': content,
            'url': url
        }
    
    def save_content(self, content_data, filename):
        """保存内容到文件"""
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"标题: {content_data['title']}\n")
                f.write(f"URL: {content_data['url']}\n")
                f.write(f"爬取时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                f.write(content_data['content'])
            
            # 添加到元数据
            self.metadata["files"].append({
                "filename": filename,
                "title": content_data['title'],
                "url": content_data['url'],
                "size": os.path.getsize(filepath)
            })
            
            logger.info(f"保存文件: {filepath}")
            return True
        except Exception as e:
            logger.error(f"保存文件失败 {filepath}: {e}")
            return False
    
    def save_metadata(self):
        """保存元数据"""
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
            logger.info(f"保存元数据: {self.metadata_file}")
        except Exception as e:
            logger.error(f"保存元数据失败: {e}")
    
    def crawl(self, max_pages=50):
        """开始爬取"""
        logger.info(f"开始爬取网站: {self.base_url}")
        
        # 获取主页内容
        main_content = self.get_page_content(self.base_url)
        if not main_content:
            logger.error("无法获取主页内容")
            return
        
        # 提取链接
        links = self.extract_links_from_hfut(main_content)
        logger.info(f"找到 {len(links)} 个链接")
        
        # 保存主页内容
        main_data = self.extract_content_from_hfut(main_content, self.base_url)
        main_filename = self.clean_filename("主页.txt")
        self.save_content(main_data, main_filename)
        
        # 爬取子页面
        crawled_count = 1
        for i, link in enumerate(links[:max_pages-1]):
            logger.info(f"爬取第 {i+2} 个页面: {link['title']}")
            
            # 获取页面内容
            page_content = self.get_page_content(link['url'])
            if not page_content:
                continue
            
            # 提取内容
            content_data = self.extract_content_from_hfut(page_content, link['url'])
            
            # 生成文件名
            filename = self.clean_filename(f"{link['title']}.txt")
            
            # 保存内容
            if self.save_content(content_data, filename):
                crawled_count += 1
            
            # 添加延迟，避免请求过于频繁
            time.sleep(1.5)
        
        # 保存元数据
        self.save_metadata()
        
        logger.info(f"爬取完成，共保存 {crawled_count} 个文件到 {self.output_dir} 目录")

def main():
    # 目标网站
    target_url = "https://xxgk.hfut.edu.cn/4629/list.htm"
    output_directory = "hfut_advanced_content"
    
    # 创建爬虫实例
    crawler = HfutAdvancedCrawler(target_url, output_directory)
    
    # 开始爬取
    crawler.crawl(max_pages=50)  # 最多爬取50个页面

if __name__ == "__main__":
    main() 