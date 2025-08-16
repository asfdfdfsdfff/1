# Web Scraper & SEO Content Generator

이 프로젝트는 웹 스크래핑과 SEO 최적화된 콘텐츠 생성을 위한 도구들을 포함합니다.

## 파일 구조

### 핵심 도구
- `web_scraper.py` - GUI 기반 웹 스크래퍼 (Tkinter UI)
- `requirements.txt` - 필요한 Python 패키지 목록

### 스크래핑 도구
- `direct_scrape.py` - 직접 스크래핑 스크립트
- `scrape_and_create.py` - 스크래핑 및 콘텐츠 생성 도구

### 생성된 콘텐츠
- `scraped_data.txt` - 스크래핑된 원본 데이터
- `tistory_markdown_1.md` - 법원등기 보이스피싱 대처법 (마크다운)
- `tistory_markdown_2.md` - 명의도용 방지 서비스 가이드 (마크다운)

## 사용법

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. 웹 스크래퍼 실행
```bash
python web_scraper.py
```

### 3. 직접 스크래핑
```bash
python direct_scrape.py
```

## 기능

- **웹 스크래핑**: 웹사이트에서 제목과 본문 내용 추출
- **GUI 인터페이스**: 사용자 친화적인 Tkinter 기반 UI
- **SEO 최적화**: 구글 SEO에 맞는 마크다운 형식 콘텐츠 생성
- **다양한 형식 지원**: HTML, 마크다운, 플레인 텍스트

## 주요 특징

- 한글 인코딩 문제 해결
- 다양한 웹사이트 구조 지원
- 자동 텍스트 정리 및 포맷팅
- 티스토리 블로그 호환 마크다운 생성