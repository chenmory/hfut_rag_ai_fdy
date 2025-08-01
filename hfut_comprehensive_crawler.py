import requests
from bs4 import BeautifulSoup
import os
import time
import re
from urllib.parse import urljoin, urlparse
import logging
import json
import mimetypes

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HfutComprehensiveCrawler:
    def __init__(self, output_dir="hfut_comprehensive_content"):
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
        
        # 目标网站列表
        self.target_urls = [
            "https://xxgk.hfut.edu.cn/4677/list.htm",  # 学生申诉办法
            "https://xxgk.hfut.edu.cn/4676/list.htm",  # 学生奖励处罚办法
            "https://xxgk.hfut.edu.cn/4675/list.htm",  # 学生奖学金、助学金、学费减免、助学贷款、勤工俭学的申请与管理规定
            "https://xxgk.hfut.edu.cn/4674/list.htm"   # 学籍管理办法
        ]
        
        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            logger.info(f"创建输出目录: {output_dir}")
        
        # 创建附件目录
        self.attachments_dir = os.path.join(output_dir, "attachments")
        if not os.path.exists(self.attachments_dir):
            os.makedirs(self.attachments_dir)
            logger.info(f"创建附件目录: {self.attachments_dir}")
        
        # 创建元数据文件
        self.metadata_file = os.path.join(output_dir, "crawl_metadata.json")
        self.metadata = {
            "crawl_time": time.strftime('%Y-%m-%d %H:%M:%S'),
            "target_urls": self.target_urls,
            "articles": [],
            "attachments": []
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
    
    def extract_article_links(self, html_content, base_url):
        """提取文章链接（排除点击排行榜）"""
        soup = BeautifulSoup(html_content, 'html.parser')
        links = []
        
        # 查找所有链接
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            text = link.get_text(strip=True)
            
            if href and text and len(text) > 2:
                full_url = urljoin(base_url, href)
                
                # 只处理同域名的链接，排除点击排行榜
                if (urlparse(full_url).netloc == urlparse(base_url).netloc and 
                    'page.htm' in href and 
                    not any(keyword in text.lower() for keyword in ['排行榜', '点击', '热门'])):
                    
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
    
    def extract_article_content(self, html_content, url):
        """提取文章内容"""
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
    
    def extract_attachments(self, html_content, base_url):
        """提取文章中的附件链接"""
        soup = BeautifulSoup(html_content, 'html.parser')
        attachments = []
        
        # 查找附件链接（常见的附件格式）
        attachment_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.zip', '.rar']
        
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            text = link.get_text(strip=True)
            
            if href:
                # 检查是否是附件
                is_attachment = False
                file_extension = ""
                
                # 检查文件扩展名
                for ext in attachment_extensions:
                    if ext in href.lower():
                        is_attachment = True
                        file_extension = ext
                        break
                
                # 检查链接文本是否包含附件相关词汇
                attachment_keywords = ['附件', '下载', '文件', '文档', '表格', 'ppt', 'pdf', 'word', 'excel']
                if any(keyword in text.lower() for keyword in attachment_keywords):
                    is_attachment = True
                
                if is_attachment:
                    full_url = urljoin(base_url, href)
                    
                    # 生成文件名
                    if text and len(text.strip()) > 0:
                        filename = text.strip()
                    else:
                        # 从URL中提取文件名
                        filename = os.path.basename(urlparse(href).path)
                        if not filename or '.' not in filename:
                            filename = f"attachment_{len(attachments) + 1}{file_extension}"
                    
                    attachments.append({
                        'url': full_url,
                        'filename': filename,
                        'original_href': href
                    })
        
        return attachments
    
    def download_attachment(self, attachment, article_title):
        """下载附件"""
        try:
            response = self.session.get(attachment['url'], timeout=30, stream=True)
            response.raise_for_status()
            
            # 清理文件名
            clean_filename = self.clean_filename(attachment['filename'])
            
            # 创建文章专属目录
            article_dir = os.path.join(self.attachments_dir, self.clean_filename(article_title))
            if not os.path.exists(article_dir):
                os.makedirs(article_dir)
            
            # 保存文件
            filepath = os.path.join(article_dir, clean_filename)
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # 添加到元数据
            self.metadata["attachments"].append({
                "filename": clean_filename,
                "original_filename": attachment['filename'],
                "url": attachment['url'],
                "article_title": article_title,
                "filepath": filepath,
                "size": os.path.getsize(filepath)
            })
            
            logger.info(f"下载附件: {clean_filename}")
            return True
            
        except Exception as e:
            logger.error(f"下载附件失败 {attachment['url']}: {e}")
            return False
    
    def save_article(self, content_data, filename):
        """保存文章内容到文件"""
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"标题: {content_data['title']}\n")
                f.write(f"URL: {content_data['url']}\n")
                f.write(f"爬取时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                f.write(content_data['content'])
            
            # 添加到元数据
            self.metadata["articles"].append({
                "filename": filename,
                "title": content_data['title'],
                "url": content_data['url'],
                "size": os.path.getsize(filepath)
            })
            
            logger.info(f"保存文章: {filepath}")
            return True
        except Exception as e:
            logger.error(f"保存文章失败 {filepath}: {e}")
            return False
    
    def save_metadata(self):
        """保存元数据"""
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
            logger.info(f"保存元数据: {self.metadata_file}")
        except Exception as e:
            logger.error(f"保存元数据失败: {e}")
    
    def crawl_single_page(self, url, page_name):
        """爬取单个页面的文章"""
        logger.info(f"开始爬取页面: {page_name} ({url})")
        
        # 获取页面内容
        page_content = self.get_page_content(url)
        if not page_content:
            logger.error(f"无法获取页面内容: {url}")
            return 0
        
        # 提取文章链接
        article_links = self.extract_article_links(page_content, url)
        logger.info(f"找到 {len(article_links)} 篇文章")
        
        # 爬取每篇文章
        article_count = 0
        for i, link in enumerate(article_links):
            logger.info(f"爬取第 {i+1} 篇文章: {link['title']}")
            
            # 获取文章内容
            article_content = self.get_page_content(link['url'])
            if not article_content:
                continue
            
            # 提取文章内容
            content_data = self.extract_article_content(article_content, link['url'])
            
            # 生成文件名
            filename = self.clean_filename(f"{page_name}_{link['title']}.txt")
            
            # 保存文章
            if self.save_article(content_data, filename):
                article_count += 1
            
            # 提取并下载附件
            attachments = self.extract_attachments(article_content, link['url'])
            if attachments:
                logger.info(f"找到 {len(attachments)} 个附件")
                for attachment in attachments:
                    self.download_attachment(attachment, link['title'])
            
            # 添加延迟
            time.sleep(1.5)
        
        return article_count
    
    def crawl_all(self):
        """爬取所有目标页面"""
        logger.info("开始综合爬取合肥工业大学网站")
        
        page_names = [
            "学生申诉办法",
            "学生奖励处罚办法", 
            "学生奖学金助学金管理",
            "学籍管理办法"
        ]
        
        total_articles = 0
        
        for i, url in enumerate(self.target_urls):
            article_count = self.crawl_single_page(url, page_names[i])
            total_articles += article_count
            logger.info(f"页面 {page_names[i]} 完成，爬取 {article_count} 篇文章")
        
        # 保存元数据
        self.save_metadata()
        
        logger.info(f"爬取完成，共爬取 {total_articles} 篇文章")
        logger.info(f"所有文件保存到: {self.output_dir}")
        logger.info(f"附件保存到: {self.attachments_dir}")

def main():
    # 创建爬虫实例
    crawler = HfutComprehensiveCrawler()
    
    # 开始爬取
    crawler.crawl_all()

if __name__ == "__main__":
    main() 