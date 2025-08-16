import requests
from bs4 import BeautifulSoup
import re

def scrape_website(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.8,en-US;q=0.5,en;q=0.3',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        if response.encoding == 'ISO-8859-1':
            response.encoding = response.apparent_encoding
        elif not response.encoding:
            response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.content, 'html.parser', from_encoding=response.encoding)
        
        # 불필요한 요소 제거
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            element.decompose()
        
        # 제목 추출
        title_selectors = ['title', 'h1', '.post-title', '.entry-title', '.article-title', '[class*="title"]']
        title = "제목을 찾을 수 없습니다"
        
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem and title_elem.get_text().strip():
                title = title_elem.get_text().strip()
                break
        
        # 본문 내용 추출
        content_selectors = [
            '.post-content', '.entry-content', '.article-content', 
            '.content', 'article', 'main', '[class*="post"]', '[class*="content"]'
        ]
        
        content_text = ""
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                content_text = clean_text(content_elem.get_text())
                if len(content_text) > 100:
                    break
        
        if len(content_text) < 100:
            body = soup.find('body')
            if body:
                content_text = clean_text(body.get_text())
        
        return title, content_text
        
    except Exception as e:
        print(f"스크래핑 오류: {e}")
        return None, None

def clean_text(text):
    if not text:
        return ""
    
    text = text.strip()
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    
    lines = text.split('\n')
    lines = [line.strip() for line in lines]
    
    cleaned_lines = []
    for line in lines:
        if line or (cleaned_lines and cleaned_lines[-1]):
            cleaned_lines.append(line)
    
    text = '\n'.join(cleaned_lines)
    text = re.sub(r'([.!?])\s+', r'\1 ', text)
    
    return text.strip()

if __name__ == "__main__":
    url = "https://xpap.tistory.com/924"
    title, content = scrape_website(url)
    
    if title and content:
        print("=== 제목 ===")
        print(title)
        print("\n=== 내용 ===")
        print(content[:1000] + "..." if len(content) > 1000 else content)
    else:
        print("스크래핑 실패")