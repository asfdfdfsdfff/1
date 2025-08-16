import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import requests
from bs4 import BeautifulSoup
import threading
import re
from urllib.parse import urljoin, urlparse
import os

class WebScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("웹 스크래퍼 - 사이트 내용 추출")
        self.root.geometry("900x700")
        
        # 폰트 설정
        self.default_font = ("맑은 고딕", 9)
        self.title_font = ("맑은 고딕", 10, "bold")
        self.content_font = ("맑은 고딕", 9)
        
        self.setup_ui()
        
    def setup_ui(self):
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # URL 입력 섹션
        url_frame = ttk.LabelFrame(main_frame, text="URL 입력", padding="10")
        url_frame.pack(fill=tk.X, pady=(0, 10))
        
        url_input_frame = ttk.Frame(url_frame)
        url_input_frame.pack(fill=tk.X)
        
        ttk.Label(url_input_frame, text="웹사이트 URL:", font=self.default_font).pack(anchor=tk.W, pady=(0, 5))
        
        entry_frame = ttk.Frame(url_input_frame)
        entry_frame.pack(fill=tk.X)
        
        self.url_entry = ttk.Entry(entry_frame, font=self.default_font)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.url_entry.bind('<Return>', lambda e: self.start_scraping())
        
        self.scrape_btn = ttk.Button(entry_frame, text="스크래핑 시작", command=self.start_scraping)
        self.scrape_btn.pack(side=tk.RIGHT)
        
        # 진행 상태 섹션
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress_var = tk.StringVar(value="대기 중...")
        self.progress_label = ttk.Label(progress_frame, textvariable=self.progress_var, font=self.default_font)
        self.progress_label.pack(anchor=tk.W)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        
        # 결과 표시 섹션
        result_frame = ttk.LabelFrame(main_frame, text="스크래핑 결과", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 제목 표시
        title_frame = ttk.Frame(result_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(title_frame, text="제목:", font=self.default_font).pack(anchor=tk.W)
        self.title_var = tk.StringVar()
        title_label = ttk.Label(title_frame, textvariable=self.title_var, font=self.title_font, 
                               foreground="blue", wraplength=800)
        title_label.pack(anchor=tk.W, fill=tk.X, pady=(2, 0))
        
        # 본문 내용 표시
        content_frame = ttk.Frame(result_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(content_frame, text="본문 내용:", font=self.default_font).pack(anchor=tk.W)
        
        self.result_text = scrolledtext.ScrolledText(
            content_frame, 
            wrap=tk.WORD, 
            font=self.content_font,
            height=20,
            relief=tk.SOLID,
            borderwidth=1
        )
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # 버튼 섹션
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="결과 저장", command=self.save_result).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="내용 지우기", command=self.clear_result).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="URL 복사", command=self.copy_url).pack(side=tk.LEFT)
        
        # 예시 URL 설정
        self.url_entry.insert(0, "https://xpap.tistory.com/553")
        
    def start_scraping(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("경고", "URL을 입력해주세요.")
            return
            
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, url)
        
        self.scrape_btn.config(state='disabled')
        self.progress_bar.start()
        self.progress_var.set("스크래핑 중...")
        
        thread = threading.Thread(target=self.scrape_website, args=(url,))
        thread.daemon = True
        thread.start()
    
    def scrape_website(self, url):
        try:
            self.root.after(0, lambda: self.progress_var.set("웹페이지 연결 중..."))
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'ko-KR,ko;q=0.8,en-US;q=0.5,en;q=0.3',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            # 인코딩 설정
            if response.encoding == 'ISO-8859-1':
                response.encoding = response.apparent_encoding
            elif not response.encoding:
                response.encoding = 'utf-8'
            
            self.root.after(0, lambda: self.progress_var.set("내용 분석 중..."))
            
            soup = BeautifulSoup(response.content, 'html.parser', from_encoding=response.encoding)
            
            # 제목 추출
            title = self.extract_title(soup)
            
            # 본문 내용 추출
            content = self.extract_content(soup)
            
            # UI 업데이트
            self.root.after(0, lambda: self.update_result(title, content, url))
            
        except requests.RequestException as e:
            error_msg = f"웹페이지 연결 오류: {str(e)}"
            self.root.after(0, lambda: self.show_error(error_msg))
        except Exception as e:
            error_msg = f"스크래핑 오류: {str(e)}"
            self.root.after(0, lambda: self.show_error(error_msg))
        finally:
            self.root.after(0, self.scraping_finished)
    
    def extract_title(self, soup):
        title_selectors = [
            'title',
            'h1',
            '.post-title',
            '.entry-title', 
            '.article-title',
            '[class*="title"]'
        ]
        
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem and title_elem.get_text().strip():
                return title_elem.get_text().strip()
        
        return "제목을 찾을 수 없습니다"
    
    def extract_content(self, soup):
        # 불필요한 요소 제거
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            element.decompose()
        
        # 본문 내용을 찾을 선택자들
        content_selectors = [
            '.post-content',
            '.entry-content',
            '.article-content',
            '.content',
            'article',
            'main',
            '[class*="post"]',
            '[class*="content"]'
        ]
        
        content_text = ""
        
        # 선택자로 본문 찾기
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                content_text = self.clean_text(content_elem.get_text())
                if len(content_text) > 100:  # 충분한 내용이 있으면 사용
                    break
        
        # 선택자로 찾지 못했으면 전체 body에서 추출
        if len(content_text) < 100:
            body = soup.find('body')
            if body:
                content_text = self.clean_text(body.get_text())
        
        # 그래도 내용이 없으면 전체 페이지에서 추출
        if len(content_text) < 50:
            content_text = self.clean_text(soup.get_text())
        
        return content_text if content_text else "내용을 추출할 수 없습니다."
    
    def clean_text(self, text):
        if not text:
            return ""
        
        # 텍스트 정규화
        text = text.strip()
        
        # 연속된 공백을 하나로 정리
        text = re.sub(r'[ \t]+', ' ', text)
        
        # 연속된 줄바꿈을 두 개로 제한
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        # 줄의 시작과 끝 공백 제거
        lines = text.split('\n')
        lines = [line.strip() for line in lines]
        
        # 빈 줄 제거 후 다시 조합
        cleaned_lines = []
        for line in lines:
            if line or (cleaned_lines and cleaned_lines[-1]):  # 빈 줄은 연속되지 않게
                cleaned_lines.append(line)
        
        text = '\n'.join(cleaned_lines)
        
        # 문장 부호 후 공백 정리
        text = re.sub(r'([.!?])\s+', r'\1 ', text)
        
        return text.strip()
    
    def update_result(self, title, content, url):
        # 제목 설정
        display_title = title if title and title != "제목을 찾을 수 없습니다" else "제목 없음"
        self.title_var.set(display_title)
        
        # 결과 텍스트 영역 초기화
        self.result_text.delete(1.0, tk.END)
        
        # 결과 포맷팅
        result = f"📌 URL: {url}\n\n"
        result += f"📝 원문 내용:\n"
        result += "=" * 60 + "\n\n"
        
        # 내용이 너무 길면 요약 정보 추가
        if len(content) > 10000:
            result += f"⚠️ 전체 텍스트 길이: {len(content):,}자\n\n"
        
        result += content
        
        # 텍스트 삽입
        self.result_text.insert(1.0, result)
        
        # 스크롤을 맨 위로
        self.result_text.see(1.0)
        
        self.progress_var.set(f"✅ 스크래핑 완료! (총 {len(content):,}자 추출)")
    
    def show_error(self, error_msg):
        self.progress_var.set("오류 발생")
        messagebox.showerror("오류", error_msg)
        
    def scraping_finished(self):
        self.progress_bar.stop()
        self.scrape_btn.config(state='normal')
    
    def save_result(self):
        content = self.result_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("경고", "저장할 내용이 없습니다.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")],
            title="결과 저장"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("완료", f"파일이 저장되었습니다:\n{filename}")
            except Exception as e:
                messagebox.showerror("오류", f"파일 저장 중 오류가 발생했습니다:\n{str(e)}")
    
    def clear_result(self):
        self.result_text.delete(1.0, tk.END)
        self.title_var.set("")
        self.progress_var.set("대기 중...")
    
    def copy_url(self):
        url = self.url_entry.get()
        if url:
            self.root.clipboard_clear()
            self.root.clipboard_append(url)
            messagebox.showinfo("완료", "URL이 클립보드에 복사되었습니다.")

def scrape_url(url):
    """프로그래밍 방식으로 URL을 스크래핑하는 함수"""
    import requests
    from bs4 import BeautifulSoup
    import re
    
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
                content_text = clean_text_simple(content_elem.get_text())
                if len(content_text) > 100:
                    break
        
        if len(content_text) < 100:
            body = soup.find('body')
            if body:
                content_text = clean_text_simple(body.get_text())
        
        if len(content_text) < 50:
            content_text = clean_text_simple(soup.get_text())
        
        return title, content_text
        
    except Exception as e:
        return f"오류: {str(e)}", ""

def clean_text_simple(text):
    """간단한 텍스트 정리 함수"""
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

def main():
    root = tk.Tk()
    app = WebScraperApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()