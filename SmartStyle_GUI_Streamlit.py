import os
import json
import streamlit as st
from PIL import Image
import google.generativeai as genai
import requests

# --- تنظیمات صفحه ---
st.set_page_config(
    page_title="SmartStyle - مشاور استایل هوشمند",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- تنظیمات API ---
genai.configure(api_key="AIzaSyCXVd2DF2gnmSwltlBpATe1ULb5uROlHZ4")
SEARCH_API_BASE_URL = "http://185.181.181.101:8000"

# --- استایل CSS سفارشی ---
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #4a90e2 0%, #50c878 100%);
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        font-size: 2.5rem;
        margin: 0;
    }
    .product-card {
        border: 2px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        background: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    .analysis-box {
        background: #f0f8ff;
        border-left: 5px solid #4a90e2;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
    .recommendation-box {
        background: #f0fff4;
        border-left: 5px solid #50c878;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
    .stButton button {
        width: 100%;
        background: linear-gradient(90deg, #4a90e2 0%, #50c878 100%);
        color: white;
        font-weight: bold;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        border: none;
    }
    .stButton button:hover {
        opacity: 0.8;
    }
</style>
""", unsafe_allow_html=True)

# --- توابع کمکی ---

@st.cache_data
def analyze_with_gemini(image):
    """تحلیل تصویر با Gemini"""
    try:
        model = genai.GenerativeModel("gemini-flash-latest")
        
        prompt = """
        Role: You are an expert Fashion Stylist.
        Task: Analyze the image and provide styling recommendations.
        
        Output JSON format ONLY (No markdown, just raw JSON):
        {
          "analysis": { 
            "category": "String (e.g., Manto, Shirt)", 
            "color_pattern": "String", 
            "style": "String" 
          },
          "main_item_search_query": "String (English description for shopping)",
          "recommendations": [
            { "category": "String", "search_query": "String" },
            { "category": "String", "search_query": "String" },
            { "category": "String", "search_query": "String" }
          ]
        }
        """
        
        response = model.generate_content([prompt, image])
        clean_text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_text)
        
    except Exception as e:
        return {"error": str(e)}

def translate_to_persian(text):
    """ترجمه به فارسی"""
    try:
        model = genai.GenerativeModel("gemini-flash-latest")
        prompt = f"Translate to Persian (Farsi), only translation: {text}"
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return text

def translate_analysis(result):
    """ترجمه کامل نتایج"""
    translated = {}
    
    if "error" in result:
        return result
    
    if "analysis" in result:
        translated["analysis"] = {}
        for key, value in result["analysis"].items():
            translated["analysis"][key] = translate_to_persian(value)
    
    if "main_item_search_query" in result:
        translated["main_item_search_query"] = result["main_item_search_query"]
        translated["main_item_search_query_fa"] = translate_to_persian(result["main_item_search_query"])
    
    if "recommendations" in result:
        translated["recommendations"] = []
        for rec in result["recommendations"]:
            t_rec = {
                "category": translate_to_persian(rec.get("category", "")),
                "search_query": rec.get("search_query", ""),
                "search_query_fa": translate_to_persian(rec.get("search_query", ""))
            }
            translated["recommendations"].append(t_rec)
    
    return translated

def search_products(query, limit=10):
    """جستجوی محصولات"""
    try:
        response = requests.get(
            f"{SEARCH_API_BASE_URL}/search",
            params={"q": query},
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API error: {response.status_code}"}
    
    except Exception as e:
        return {"error": str(e)}

def format_product_link(product_id):
    """ساخت لینک محصول"""
    return f"https://basalam.com/p/{product_id}"

# --- رابط کاربری اصلی ---

# هدر
st.markdown("""
<div class="main-header">
    <h1>🎨 SmartStyle - مشاور استایل هوشمند</h1>
    <p style="color: white; font-size: 1.2rem;">تحلیل هوشمند تصویر لباس و پیشنهاد استایل با هوش مصنوعی</p>
</div>
""", unsafe_allow_html=True)

# سایدبار
with st.sidebar:
    st.header("📋 راهنما")
    st.markdown("""
    ### چگونه استفاده کنیم؟
    1. 📸 عکس لباس خود را آپلود کنید
    2. ⏳ منتظر تحلیل هوش مصنوعی بمانید
    3. 📊 نتایج تحلیل را مشاهده کنید
    4. 🛍️ محصولات پیشنهادی را ببینید
    5. 🔗 با کلیک روی دکمه‌ها، محصولات را در باسلام باز کنید
    
    ---
    
    ### ویژگی‌ها
    ✅ تحلیل هوشمند با Gemini AI  
    ✅ پیشنهادات استایل شخصی‌سازی شده  
    ✅ جستجوی محصولات در باسلام  
    ✅ نمایش زیبا و کاربردی  
    
    ---
    
    ### توسعه دهنده
    💻 SmartStyle AI System  
    🌐 Powered by Google Gemini
    """)

# بخش آپلود عکس
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📷 آپلود تصویر")
    uploaded_file = st.file_uploader(
        "عکس لباس خود را انتخاب کنید",
        type=["jpg", "jpeg", "png", "webp"],
        help="فرمت‌های پشتیبانی شده: JPG, PNG, WEBP"
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="تصویر آپلود شده", use_container_width=True)
        
        # دکمه تحلیل
        if st.button("🔍 تحلیل تصویر و دریافت پیشنهادات", key="analyze_button"):
            with st.spinner("⏳ در حال تحلیل تصویر..."):
                # تحلیل
                result = analyze_with_gemini(image)
                
                if "error" in result:
                    st.error(f"❌ خطا: {result['error']}")
                else:
                    # ترجمه
                    with st.spinner("🔄 در حال ترجمه به فارسی..."):
                        translated = translate_analysis(result)
                    
                    # ذخیره در session state
                    st.session_state.result = result
                    st.session_state.translated = translated
                    st.success("✅ تحلیل با موفقیت انجام شد!")
                    st.rerun()

with col2:
    st.subheader("📊 نتایج تحلیل")
    
    if "translated" in st.session_state:
        translated = st.session_state.translated
        
        # نمایش تحلیل اصلی
        if "analysis" in translated:
            st.markdown(f"""
            <div class="analysis-box">
                <h3>🎯 تحلیل لباس</h3>
                <p><strong>🏷️ دسته‌بندی:</strong> {translated['analysis'].get('category', 'N/A')}</p>
                <p><strong>🎨 رنگ و طرح:</strong> {translated['analysis'].get('color_pattern', 'N/A')}</p>
                <p><strong>✨ سبک:</strong> {translated['analysis'].get('style', 'N/A')}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # محصول اصلی
        if "main_item_search_query" in translated:
            st.markdown("---")
            st.subheader("🛍️ محصولات مشابه")
            
            query = translated["main_item_search_query"]
            query_fa = translated.get("main_item_search_query_fa", query)
            
            st.info(f"🔍 جستجو برای: **{query_fa}**")
            
            with st.spinner("در حال جستجوی محصولات..."):
                products_result = search_products(query, limit=5)
            
            if "results" in products_result:
                products = products_result["results"][:5]
                
                for i, product in enumerate(products, 1):
                    product_id = product.get("metadata", {}).get("product_id", product.get("id"))
                    title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                    image_url = product.get("image_url", product.get("photo", {}).get("MEDIUM", ""))
                    link = format_product_link(product_id)
                    
                    with st.expander(f"🔹 {i}. {title}"):
                        if image_url:
                            try:
                                st.image(image_url, width=300)
                            except:
                                pass
                        
                        st.markdown(f"[🔗 مشاهده در باسلام]({link})")
        
        # پیشنهادات
        if "recommendations" in translated:
            st.markdown("---")
            st.subheader("💡 پیشنهادات استایل")
            
            for idx, rec in enumerate(translated["recommendations"], 1):
                category_fa = rec.get("category", "N/A")
                query = rec.get("search_query", "")
                query_fa = rec.get("search_query_fa", query)
                
                st.markdown(f"""
                <div class="recommendation-box">
                    <h4>{idx}. {category_fa}</h4>
                    <p>🔍 جستجو: {query_fa}</p>
                </div>
                """, unsafe_allow_html=True)
                
                with st.spinner(f"در حال جستجو برای {category_fa}..."):
                    products_result = search_products(query, limit=3)
                
                if "results" in products_result:
                    products = products_result["results"][:3]
                    
                    cols = st.columns(3)
                    for i, (col, product) in enumerate(zip(cols, products)):
                        with col:
                            product_id = product.get("metadata", {}).get("product_id", product.get("id"))
                            title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                            image_url = product.get("image_url", product.get("photo", {}).get("MEDIUM", ""))
                            link = format_product_link(product_id)
                            
                            st.markdown(f"<div class='product-card'>", unsafe_allow_html=True)
                            
                            if image_url:
                                try:
                                    st.image(image_url, use_container_width=True)
                                except:
                                    pass
                            
                            st.markdown(f"**{title[:50]}...**" if len(title) > 50 else f"**{title}**")
                            st.markdown(f"[🔗 مشاهده محصول]({link})")
                            st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
    
    else:
        st.info("🎯 لطفاً ابتدا یک تصویر آپلود کرده و دکمه تحلیل را بزنید.")

# فوتر
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; padding: 2rem;'>
    <p>💻 SmartStyle - مشاور استایل هوشمند</p>
    <p>🤖 Powered by Google Gemini AI & Basalam API</p>
</div>
""", unsafe_allow_html=True)

