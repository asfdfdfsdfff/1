# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import re

def scrape_content():
    url = "https://xpap.tistory.com/924"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 제목 추출
        title = soup.find('title')
        if title:
            title_text = title.get_text().strip()
        else:
            title_text = "제목 없음"
        
        # 본문 추출
        content_area = soup.find('div', class_='entry-content') or soup.find('article') or soup.find('main')
        if content_area:
            # 불필요한 태그 제거
            for tag in content_area.find_all(['script', 'style', 'nav', 'header', 'footer']):
                tag.decompose()
            content_text = content_area.get_text()
        else:
            content_text = soup.get_text()
        
        # 텍스트 정리
        content_text = re.sub(r'\s+', ' ', content_text).strip()
        
        return title_text, content_text
        
    except Exception as e:
        return f"오류: {e}", ""

# 실행
title, content = scrape_content()

# UTF-8로 파일 저장
with open("scraped_data.txt", "w", encoding="utf-8") as f:
    f.write(f"제목: {title}\n\n")
    f.write(f"내용: {content}")

print("스크래핑 완료!")