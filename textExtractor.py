import os
import pandas as pd
import pdfplumber
from docx import Document
from bs4 import BeautifulSoup

class TextExtractor:
    @staticmethod
    def from_txt(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def from_pdf(file_path):
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                content = page.extract_text()
                if content:
                    text += content + "\n"
        return text

    @staticmethod
    def from_docx(file_path):
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])

    @staticmethod
    def from_csv(file_path):
        df = pd.read_csv(file_path)
        # Chuyển CSV thành dạng chuỗi văn bản để Model dễ hiểu
        return df.to_string(index=False)

    @staticmethod
    def from_html(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')
            # Loại bỏ các thẻ script và style
            for script_or_style in soup(["script", "style"]):
                script_or_style.decompose()
            return soup.get_text(separator=' ')

    @classmethod
    def extract_all(cls, file_path):
        """Hàm tổng hợp tự nhận diện đuôi file"""
        ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if ext == '.txt':
                return cls.from_txt(file_path)
            elif ext == '.pdf':
                return cls.from_pdf(file_path)
            elif ext == '.docx':
                return cls.from_docx(file_path)
            elif ext == '.csv':
                return cls.from_csv(file_path)
            elif ext in ['.html', '.htm']:
                return cls.from_html(file_path)
            else:
                return f"Định dạng {ext} chưa được hỗ trợ."
        except Exception as e:
            return f"Lỗi khi xử lý file {ext}: {str(e)}"

if __name__ == "__main__":
    # Test thử
    test_dir = "test_files"
    print("--- Kết quả trích xuất văn bản ---")
    print(f"File TXT:\n{TextExtractor.extract_all(os.path.join(test_dir, 'test.txt'))}\n")
    print("--" * 30)
    print(f"File PDF:\n{TextExtractor.extract_all(os.path.join(test_dir, 'test.pdf'))}\n")
    print("--" * 30)
    print(f"File DOCX:\n{TextExtractor.extract_all(os.path.join(test_dir, 'test.docx'))}\n")
    print("--" * 30)
    print(f"File CSV:\n{TextExtractor.extract_all(os.path.join(test_dir, 'test.csv'))}\n")
    print("--" * 30)
    print(f"File HTML:\n{TextExtractor.extract_all(os.path.join(test_dir, 'test.html'))}\n")
    