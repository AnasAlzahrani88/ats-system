import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

# إعدادات الصفحة الأساسية
st.set_page_config(
    page_title="ATS System - نظام ATS",
    page_icon="💼",
    layout="centered"
)

# نصوص الواجهة للغتين العربية والإنجليزية
translations = {
    "ar": {
        "title": "نظام تتبع المتقدمين المبسط (ATS)",
        "subtitle": "قارن السير الذاتية مع متطلبات الوظيفة مباشرة",
        "lang_label": "اختر لغة الواجهة / Select Language",
        "jd_label": "أدخل الوصف الوظيفي (Job Description):",
        "jd_placeholder": "اكتب أو الصق متطلبات الوظيفة والمهارات المطلوبة هنا...",
        "upload_label": "قم بتحميل السيرة الذاتية (صيغة PDF فقط):",
        "button_analyze": "تحليل ومطابقة",
        "error_no_file": "الرجاء تحميل ملف السيرة الذاتية بصيغة PDF أولاً.",
        "error_no_jd": "الرجاء إدخال الوصف الوظيفي أولاً.",
        "results_title": "نتائج التحليل والمطابقة",
        "match_score": "نسبة المطابقة التقريبية:",
        "common_words": "الكلمات المفتاحية المشتركة الأكثر تكراراً:",
        "extracted_text_label": "النص المستخرج من ملف الـ PDF (للمراجعة):",
        "direction": "rtl"
    },
    "en": {
        "title": "Simplified Applicant Tracking System (ATS)",
        "subtitle": "Compare resumes with job requirements directly",
        "lang_label": "Select Language / اختر لغة الواجهة",
        "jd_label": "Enter Job Description:",
        "jd_placeholder": "Type or paste the job requirements and skills here...",
        "upload_label": "Upload Resume (PDF format only):",
        "button_analyze": "Analyze and Match",
        "error_no_file": "Please upload a resume in PDF format first.",
        "error_no_jd": "Please enter the job description first.",
        "results_title": "Analysis and Matching Results",
        "match_score": "Approximate Match Score:",
        "common_words": "Most Frequent Common Keywords:",
        "extracted_text_label": "Extracted Text from PDF (For Review):",
        "direction": "ltr"
    }
}

# اختيار لغة الواجهة
lang_choice = st.sidebar.selectbox("Language / اللغة", ["العربية", "English"])
lang = "ar" if lang_choice == "العربية" else "en"
t = translations[lang]

# تطبيق اتجاه النص (RTL للعربية و LTR للإنجليزية)
if t["direction"] == "rtl":
    st.markdown(
        """
        <style>
        .main, input, textarea, p, h1, h2, h3, div {
            direction: RTL;
            text-align: right;
        }
        .stButton>button {
            float: right;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
else:
    st.markdown(
        """
        <style>
        .main, input, textarea, p, h1, h2, h3, div {
            direction: LTR;
            text-align: left;
        }
        .stButton>button {
            float: left;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# واجهة المستخدم
st.title(t["title"])
st.subheader(t["subtitle"])

# حقل إدخال الوصف الوظيفي
job_description = st.text_area(t["jd_label"], placeholder=t["jd_placeholder"], height=200)

# حقل تحميل الملف (يقبل صيغة PDF فقط)
uploaded_file = st.file_uploader(t["upload_label"], type=["pdf"])

# دالة استخراج النص من ملف PDF
def extract_text_from_pdf(file):
    try:
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        return None

# دالة حساب المطابقة وتحليل الكلمات المفتاحية
def analyze_matching(jd, resume_text):
    # استخدام Vectorizer يدعم النصوص العربية والإنجليزية (باستخدام Unicode regex)
    vectorizer = TfidfVectorizer(token_pattern=r'(?u)\b\w+\b')
    tfidf_matrix = vectorizer.fit_transform([jd, resume_text])
    
    # حساب جيب التمام للزاوية بين المتجهات (Cosine Similarity)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
    score = round(similarity[0][0] * 100, 2)
    
    # البحث عن الكلمات المشتركة (تصفية الكلمات التي طولها أكثر من حرفين للتركيز على الكلمات المفيدة)
    words_jd = set(re.findall(r'(?u)\b\w{3,}\b', jd.lower()))
    words_resume = set(re.findall(r'(?u)\b\w{3,}\b', resume_text.lower()))
    common_words = list(words_jd.intersection(words_resume))[:15] # استخراج أفضل 15 كلمة مشتركة
    
    return score, common_words

# معالجة البيانات عند الضغط على الزر
if st.button(t["button_analyze"]):
    if not job_description:
        st.error(t["error_no_jd"])
    elif not uploaded_file:
        st.error(t["error_no_file"])
    else:
        with st.spinner("جاري معالجة الملف وتحليله..." if lang == "ar" else "Analyzing file..."):
            # 1. استخراج النص من السيرة الذاتية
            resume_text = extract_text_from_pdf(uploaded_file)
            
            if resume_text and len(resume_text.strip()) > 0:
                # 2. إجراء التحليل والمطابقة
                score, common_keywords = analyze_matching(job_description, resume_text)
                
                # 3. عرض النتائج
                st.write("---")
                st.header(t["results_title"])
                
                # عرض النتيجة بالنسبة المئوية
                st.metric(label=t["match_score"], value=f"{score}%")
                
                # عرض الكلمات المفتاحية المشتركة
                st.subheader(t["common_words"])
                if common_keywords:
                    st.write(", ".join(common_keywords))
                else:
                    st.write("لا توجد كلمات مشتركة واضحة." if lang == "ar" else "No clear common keywords found.")
                
                # عرض اختياري للنص المستخرج للتأكد من القراءة الصحيحة
                with st.expander(t["extracted_text_label"]):
                    st.text_area("", value=resume_text, height=200, disabled=True)
            else:
                st.error("لم نتمكن من قراءة النص من ملف PDF. يرجى التأكد من أن الملف ليس عبارة عن صورة ممسوحة ضوئيًا (Scanned PDF)." 
                         if lang == "ar" else 
                         "Could not extract text from the PDF. Please make sure it is not a scanned image PDF.")