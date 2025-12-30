import os
import json
import sys
import tkinter as tk
from tkinter import filedialog
from PIL import Image
import google.generativeai as genai
import requests

# تنظیم encoding برای نمایش صحیح فارسی در کنسول Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        # برای نسخه‌های قدیمی‌تر Python
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "strict")
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, "strict")

# --- تنظیمات API ---
# کلید خود را اینجا جایگزین کنید
genai.configure(api_key="AIzaSyCBur_XNhVOVV5WQA1hTDZ375IP3rRYNw4")
SEARCH_API_BASE_URL = "http://185.181.181.101:8000"

def get_image_path():
    """
    پنجره انتخاب عکس را باز می‌کند.
    """
    print("--- Opening file selection window... ---")
    
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    file_path = filedialog.askopenfilename(
        title="Select Clothing Image",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp")]
    )
    
    if not file_path:
        print("❌ No file selected.")
        file_path = input("Please enter file path manually: >> ").strip().replace('"', '').replace("'", "")
    
    return file_path

def analyze_image_with_gemini(image_path):
    print(f"--- Analyzing image: {os.path.basename(image_path)} ---")
    
    # استفاده از مدل Gemini Pro Vision برای تحلیل تصویر
    model = genai.GenerativeModel("gemini-2.5-flash")

    try:
        img = Image.open(image_path)
    except Exception as e:
        return {"error": f"Could not open image: {e}"}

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

    try:
        response = model.generate_content([prompt, img])
        
        # پاکسازی متن خروجی (حذف ```json و فاصله‌های اضافی)
        clean_text = response.text.replace("```json", "").replace("```", "").strip()
        
        return json.loads(clean_text)

    except Exception as e:
        print(f"\n❌ Error Details: {e}")
        return {"error": "Failed to analyze image."}

def translate_to_persian(text, model=None):
    """
    ترجمه متن انگلیسی به فارسی با استفاده از Gemini.
    """
    if model is None:
        model = genai.GenerativeModel("gemini-pro")
    
    prompt = f"Translate the following English text to Persian (Farsi). Return only the translation, no explanations:\n\n{text}"
    
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"⚠️ Translation error: {e}")
        return text  # در صورت خطا، متن اصلی برگردانده می‌شود

def translate_analysis_to_persian(analysis_result):
    """
    ترجمه کل نتیجه تحلیل به فارسی.
    """
    translated = {}
    
    if "error" in analysis_result:
        return analysis_result
    
    model = genai.GenerativeModel("gemini-pro")
    
    # ترجمه analysis
    if "analysis" in analysis_result:
        translated["analysis"] = {}
        translated["analysis"]["category"] = translate_to_persian(analysis_result["analysis"].get("category", ""), model)
        translated["analysis"]["color_pattern"] = translate_to_persian(analysis_result["analysis"].get("color_pattern", ""), model)
        translated["analysis"]["style"] = translate_to_persian(analysis_result["analysis"].get("style", ""), model)
    
    # نگه داشتن search_query به انگلیسی برای API
    if "main_item_search_query" in analysis_result:
        translated["main_item_search_query"] = analysis_result["main_item_search_query"]
        translated["main_item_search_query_fa"] = translate_to_persian(analysis_result["main_item_search_query"], model)
    
    # ترجمه recommendations
    if "recommendations" in analysis_result:
        translated["recommendations"] = []
        for rec in analysis_result["recommendations"]:
            translated_rec = {
                "category": translate_to_persian(rec.get("category", ""), model),
                "search_query": rec.get("search_query", ""),  # به انگلیسی نگه داریم برای API
                "search_query_fa": translate_to_persian(rec.get("search_query", ""), model)
            }
            translated["recommendations"].append(translated_rec)
    
    return translated

def search_products(query, limit=10):
    """
    جستجوی محصولات در API با استفاده از query.
    
    Args:
        query: متن جستجو (به انگلیسی)
        limit: تعداد نتایج (اختیاری)
    
    Returns:
        dict: نتایج جستجو شامل لیست محصولات
    """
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
        return {"error": f"Search failed: {str(e)}"}

def format_product_link(product_id):
    """
    ساخت لینک محصول بر اساس product_id.
    لینک استاندارد باسلام به شکل زیر است:
    https://basalam.com/p/{product_id}
    """
    return f"https://basalam.com/p/{product_id}"

def display_results_persian(analysis_result, translated_result):
    """
    نمایش نتایج به فارسی شامل تحلیل و لینک محصولات و آپدیت translated_result با نتایج جستجو.
    """
    print("\n" + "="*70)
    print("📊 نتیجه تحلیل تصویر")
    print("="*70)
    
    if "error" in analysis_result:
        print(f"❌ خطا: {analysis_result['error']}")
        return
    
    # نمایش تحلیل اصلی
    if "analysis" in translated_result:
        analysis = translated_result["analysis"]
        print(f"\n🏷️  دسته‌بندی: {analysis.get('category', 'N/A')}")
        print(f"🎨 رنگ و طرح: {analysis.get('color_pattern', 'N/A')}")
        print(f"✨ سبک: {analysis.get('style', 'N/A')}")
    
    # جستجو و نمایش محصول اصلی
    if "main_item_search_query" in translated_result:
        query = translated_result["main_item_search_query"]
        query_fa = translated_result.get("main_item_search_query_fa", query)
        
        print(f"\n🔍 جستجوی محصول اصلی: {query_fa}")
        print("-" * 70)
        
        search_result = search_products(query, limit=5)
        
        if "error" not in search_result and "results" in search_result:
            products = search_result["results"]
            print(f"\n📦 محصولات مرتبط ({len(products)} مورد):\n")
            
            translated_result["main_item_products"] = []
            for i, product in enumerate(products[:5], 1):  # نمایش 5 محصول اول
                product_id = product.get("metadata", {}).get("product_id", product.get("id"))
                title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                image_url = product.get("image_url", product.get("photo", {}).get("MEDIUM", ""))
                product_link = format_product_link(product_id)
                
                print(f"{i}. {title}")
                print(f"   🔗 لینک محصول: {product_link}")
                if image_url:
                    print(f"   🖼️  عکس: {image_url}")
                print()
                
                translated_result["main_item_products"].append({
                    "title": title,
                    "link": product_link,
                    "image_url": image_url
                })
        else:
            print(f"⚠️ خطا در جستجو: {search_result.get('error', 'خطای نامشخص')}")
    
    # جستجو و نمایش محصولات پیشنهادی
    if "recommendations" in translated_result:
        print("\n" + "="*70)
        print("💡 پیشنهادات استایل")
        print("="*70)
        
        for idx, rec in enumerate(translated_result["recommendations"], 1):
            category_fa = rec.get("category", "N/A")
            query = rec.get("search_query", "")
            query_fa = rec.get("search_query_fa", query)
            
            print(f"\n{idx}. {category_fa}")
            print(f"   🔍 جستجو: {query_fa}")
            print("-" * 70)
            
            search_result = search_products(query, limit=3)
            
            rec["products"] = []
            if "error" not in search_result and "results" in search_result:
                products = search_result["results"]
                
                for i, product in enumerate(products[:3], 1):
                    product_id = product.get("metadata", {}).get("product_id", product.get("id"))
                    title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                    product_link = format_product_link(product_id)
                    
                    print(f"   {i}. {title}")
                    print(f"      🔗 {product_link}")
                    
                    rec["products"].append({
                        "title": title,
                        "link": product_link
                    })
            else:
                print(f"   ⚠️ خطا در جستجو")
            print()

# --- اجرای برنامه ---
if __name__ == "__main__":
    try:
        print("🖼️  لطفاً عکس لباس مورد نظر خود را انتخاب کنید...")
        image_path = get_image_path()

        if os.path.exists(image_path):
            # تحلیل تصویر
            print("\n⏳ در حال تحلیل تصویر...")
            result = analyze_image_with_gemini(image_path)
            
            if "error" in result:
                print(f"\n❌ خطا: {result['error']}")
            else:
                # ترجمه به فارسی
                print("🔄 در حال ترجمه نتایج به فارسی...")
                translated_result = translate_analysis_to_persian(result)
                
                # نمایش نتایج به فارسی با لینک محصولات
                display_results_persian(result, translated_result)
                
                # نمایش خلاصه لینک‌های محصولات باسلام
                print("\n" + "🔗 " + "="*30 + " لیست لینک‌های محصولات باسلام " + "="*30)
                if "main_item_products" in translated_result:
                    for p in translated_result["main_item_products"]:
                        print(f"🔹 {p['title']}: {p['link']}")
                
                if "recommendations" in translated_result:
                    for rec in translated_result["recommendations"]:
                        if "products" in rec:
                            for p in rec["products"]:
                                print(f"🔸 {p['title']}: {p['link']}")
                print("="*75 + "\n")
                
                # ذخیره نتایج کامل در فایل JSON
                output_file = "styling_results.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "original": result,
                        "translated": translated_result
                    }, f, indent=2, ensure_ascii=False)
                print(f"\n💾 نتایج کامل در فایل '{output_file}' ذخیره شد.")
        else:
            print("❌ خطا: فایل انتخاب شده وجود ندارد.")
            
    except KeyboardInterrupt:
        print("\n\n⚠️ برنامه توسط کاربر متوقف شد.")
    except Exception as e:
        print(f"\n❌ خطای غیرمنتظره: {e}")
        import traceback
        traceback.print_exc()
