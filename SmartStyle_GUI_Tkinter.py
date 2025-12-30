import os
import json
import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk
from PIL import Image, ImageTk
import google.generativeai as genai
import requests
import webbrowser
from io import BytesIO

# --- تنظیمات API ---
genai.configure(api_key="AIzaSyCXVd2DF2gnmSwltlBpATe1ULb5uROlHZ4")
SEARCH_API_BASE_URL = "http://185.181.181.101:8000"

class SmartStyleGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎨 SmartStyle - مشاور استایل هوشمند")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")
        
        # متغیرها
        self.image_path = None
        self.current_image = None
        self.analysis_result = None
        self.translated_result = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """ساخت رابط کاربری"""
        
        # --- قسمت بالا: عنوان ---
        header_frame = tk.Frame(self.root, bg="#4a90e2", height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        title_label = tk.Label(
            header_frame, 
            text="🎨 SmartStyle - مشاور استایل هوشمند",
            font=("Arial", 20, "bold"),
            bg="#4a90e2",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # --- قسمت وسط: دو ستون ---
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ستون چپ: عکس
        left_frame = tk.Frame(main_frame, bg="white", relief=tk.RAISED, borderwidth=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        tk.Label(
            left_frame, 
            text="📷 تصویر انتخاب شده",
            font=("Arial", 14, "bold"),
            bg="white"
        ).pack(pady=10)
        
        # نمایش عکس
        self.image_label = tk.Label(left_frame, bg="white", text="هنوز عکسی انتخاب نشده", fg="gray")
        self.image_label.pack(pady=20, padx=20, expand=True)
        
        # دکمه انتخاب عکس
        select_btn = tk.Button(
            left_frame,
            text="🖼️  انتخاب عکس",
            font=("Arial", 12, "bold"),
            bg="#4a90e2",
            fg="white",
            command=self.select_image,
            relief=tk.RAISED,
            borderwidth=3,
            padx=20,
            pady=10
        )
        select_btn.pack(pady=10)
        
        # دکمه تحلیل
        self.analyze_btn = tk.Button(
            left_frame,
            text="🔍 تحلیل و دریافت پیشنهادات",
            font=("Arial", 12, "bold"),
            bg="#50c878",
            fg="white",
            command=self.analyze_image,
            relief=tk.RAISED,
            borderwidth=3,
            padx=20,
            pady=10,
            state=tk.DISABLED
        )
        self.analyze_btn.pack(pady=5)
        
        # ستون راست: نتایج
        right_frame = tk.Frame(main_frame, bg="white", relief=tk.RAISED, borderwidth=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        tk.Label(
            right_frame, 
            text="📊 نتایج تحلیل و پیشنهادات",
            font=("Arial", 14, "bold"),
            bg="white"
        ).pack(pady=10)
        
        # ناحیه نمایش نتایج
        self.results_text = scrolledtext.ScrolledText(
            right_frame,
            font=("Arial", 11),
            wrap=tk.WORD,
            bg="#f9f9f9",
            relief=tk.SUNKEN,
            borderwidth=2
        )
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- نوار وضعیت در پایین ---
        self.status_bar = tk.Label(
            self.root,
            text="✨ آماده به کار...",
            font=("Arial", 10),
            bg="#e0e0e0",
            anchor=tk.W,
            relief=tk.SUNKEN
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def select_image(self):
        """انتخاب عکس"""
        file_path = filedialog.askopenfilename(
            title="انتخاب تصویر لباس",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp")]
        )
        
        if file_path:
            self.image_path = file_path
            self.display_image(file_path)
            self.analyze_btn.config(state=tk.NORMAL)
            self.status_bar.config(text=f"✅ عکس انتخاب شد: {os.path.basename(file_path)}")
    
    def display_image(self, image_path):
        """نمایش عکس در رابط"""
        try:
            img = Image.open(image_path)
            img.thumbnail((400, 400))  # تغییر اندازه
            photo = ImageTk.PhotoImage(img)
            
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo  # نگه‌داشتن رفرنس
            
        except Exception as e:
            self.status_bar.config(text=f"❌ خطا در نمایش عکس: {e}")
    
    def analyze_image(self):
        """تحلیل عکس و نمایش نتایج"""
        if not self.image_path:
            return
        
        self.status_bar.config(text="⏳ در حال تحلیل تصویر...")
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "🔄 در حال تحلیل تصویر با هوش مصنوعی...\n\n")
        self.root.update()
        
        # تحلیل
        result = self.analyze_with_gemini()
        
        if "error" in result:
            self.results_text.insert(tk.END, f"❌ خطا: {result['error']}\n")
            self.status_bar.config(text="❌ تحلیل ناموفق بود")
            return
        
        # ترجمه
        self.status_bar.config(text="🔄 در حال ترجمه به فارسی...")
        self.root.update()
        
        translated = self.translate_analysis(result)
        
        # نمایش نتایج
        self.status_bar.config(text="✨ در حال جستجوی محصولات...")
        self.display_results(result, translated)
        
        self.status_bar.config(text="✅ تحلیل کامل شد!")
    
    def analyze_with_gemini(self):
        """تحلیل تصویر با Gemini"""
        try:
            model = genai.GenerativeModel("gemini-flash-latest")
            img = Image.open(self.image_path)
            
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
            
            response = model.generate_content([prompt, img])
            clean_text = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_text)
            
        except Exception as e:
            return {"error": str(e)}
    
    def translate_analysis(self, result):
        """ترجمه نتایج به فارسی"""
        try:
            model = genai.GenerativeModel("gemini-flash-latest")
            translated = {}
            
            if "analysis" in result:
                translated["analysis"] = {}
                for key, value in result["analysis"].items():
                    prompt = f"Translate to Persian (Farsi), only translation: {value}"
                    response = model.generate_content(prompt)
                    translated["analysis"][key] = response.text.strip()
            
            if "main_item_search_query" in result:
                translated["main_item_search_query"] = result["main_item_search_query"]
                prompt = f"Translate to Persian (Farsi), only translation: {result['main_item_search_query']}"
                response = model.generate_content(prompt)
                translated["main_item_search_query_fa"] = response.text.strip()
            
            if "recommendations" in result:
                translated["recommendations"] = []
                for rec in result["recommendations"]:
                    t_rec = {"search_query": rec.get("search_query", "")}
                    
                    for key in ["category", "search_query"]:
                        if key in rec:
                            prompt = f"Translate to Persian (Farsi), only translation: {rec[key]}"
                            response = model.generate_content(prompt)
                            if key == "category":
                                t_rec["category"] = response.text.strip()
                            else:
                                t_rec["search_query_fa"] = response.text.strip()
                    
                    translated["recommendations"].append(t_rec)
            
            return translated
            
        except Exception as e:
            return result
    
    def display_results(self, result, translated):
        """نمایش نتایج در رابط"""
        self.results_text.delete(1.0, tk.END)
        
        # تحلیل اصلی
        self.results_text.insert(tk.END, "="*50 + "\n", "center")
        self.results_text.insert(tk.END, "📊 نتیجه تحلیل تصویر\n", "title")
        self.results_text.insert(tk.END, "="*50 + "\n\n", "center")
        
        if "analysis" in translated:
            analysis = translated["analysis"]
            self.results_text.insert(tk.END, f"🏷️  دسته‌بندی: {analysis.get('category', 'N/A')}\n", "bold")
            self.results_text.insert(tk.END, f"🎨 رنگ و طرح: {analysis.get('color_pattern', 'N/A')}\n", "bold")
            self.results_text.insert(tk.END, f"✨ سبک: {analysis.get('style', 'N/A')}\n\n", "bold")
        
        # محصول اصلی
        if "main_item_search_query" in translated:
            query = translated["main_item_search_query"]
            query_fa = translated.get("main_item_search_query_fa", query)
            
            self.results_text.insert(tk.END, f"🔍 جستجوی محصول اصلی: {query_fa}\n", "subtitle")
            self.results_text.insert(tk.END, "-"*50 + "\n", "center")
            
            products = self.search_products(query, limit=5)
            
            if products and "results" in products:
                self.results_text.insert(tk.END, f"\n📦 محصولات مرتبط ({len(products['results'])} مورد):\n\n", "bold")
                
                for i, product in enumerate(products["results"][:5], 1):
                    product_id = product.get("metadata", {}).get("product_id", product.get("id"))
                    title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                    link = f"https://basalam.com/p/{product_id}"
                    
                    self.results_text.insert(tk.END, f"{i}. {title}\n")
                    self.results_text.insert(tk.END, f"   🔗 ", "bold")
                    
                    # دکمه لینک
                    btn = tk.Button(
                        self.results_text,
                        text="باز کردن در باسلام",
                        command=lambda url=link: webbrowser.open(url),
                        bg="#4a90e2",
                        fg="white",
                        relief=tk.RAISED
                    )
                    self.results_text.window_create(tk.END, window=btn)
                    self.results_text.insert(tk.END, f"\n   {link}\n\n")
        
        # پیشنهادات
        if "recommendations" in translated:
            self.results_text.insert(tk.END, "\n" + "="*50 + "\n", "center")
            self.results_text.insert(tk.END, "💡 پیشنهادات استایل\n", "title")
            self.results_text.insert(tk.END, "="*50 + "\n\n", "center")
            
            for idx, rec in enumerate(translated["recommendations"], 1):
                category_fa = rec.get("category", "N/A")
                query = rec.get("search_query", "")
                query_fa = rec.get("search_query_fa", query)
                
                self.results_text.insert(tk.END, f"\n{idx}. {category_fa}\n", "subtitle")
                self.results_text.insert(tk.END, f"   🔍 جستجو: {query_fa}\n", "normal")
                self.results_text.insert(tk.END, "-"*50 + "\n", "center")
                
                products = self.search_products(query, limit=3)
                
                if products and "results" in products:
                    for i, product in enumerate(products["results"][:3], 1):
                        product_id = product.get("metadata", {}).get("product_id", product.get("id"))
                        title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                        link = f"https://basalam.com/p/{product_id}"
                        
                        self.results_text.insert(tk.END, f"   {i}. {title}\n")
                        self.results_text.insert(tk.END, f"      🔗 ")
                        
                        btn = tk.Button(
                            self.results_text,
                            text="مشاهده",
                            command=lambda url=link: webbrowser.open(url),
                            bg="#50c878",
                            fg="white",
                            relief=tk.RAISED,
                            font=("Arial", 9)
                        )
                        self.results_text.window_create(tk.END, window=btn)
                        self.results_text.insert(tk.END, "\n")
                
                self.results_text.insert(tk.END, "\n")
        
        # تنظیم استایل‌های متن
        self.results_text.tag_configure("title", font=("Arial", 14, "bold"), foreground="#4a90e2")
        self.results_text.tag_configure("subtitle", font=("Arial", 12, "bold"), foreground="#50c878")
        self.results_text.tag_configure("bold", font=("Arial", 11, "bold"))
        self.results_text.tag_configure("center", justify="center")
    
    def search_products(self, query, limit=10):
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

# --- اجرای برنامه ---
if __name__ == "__main__":
    root = tk.Tk()
    app = SmartStyleGUI(root)
    root.mainloop()

