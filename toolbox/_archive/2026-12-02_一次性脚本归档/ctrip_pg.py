import pdfplumber
src = r"D:\产业发展部\外部相关资料\酒店经营雷达图 (携程详细版)-20261104.pdf"
with pdfplumber.open(src) as pdf:
    print("PAGES", len(pdf.pages))
