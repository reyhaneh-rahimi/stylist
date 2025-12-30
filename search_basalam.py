import requests
import json

API_BASE = "http://185.181.181.101:8000"

# Query های فارسی برای جستجو
queries = {
    "لباس اصلی": "پیراهن ماکسی پوشیده ساتن خاکستری سربی با جلوی ضربدری آستین کلوش و تزئینات مرواریدی",
    "کفش": "کفش پاشنه بلند نقره‌ای با بند مچ پا",
    "اکسسوری": "کیف کلاچ مجلسی مرواریدی طلایی یا عاج",
    "جواهرات": "گوشواره مروارید ساده یا گوشواره الماس کوچک"
}

print("🔍 در حال جستجو در باسلام...\n")
print("=" * 80)

all_products = []

for category, query in queries.items():
    print(f"\n📦 {category}: {query}")
    print("-" * 80)
    
    try:
        response = requests.get(
            f"{API_BASE}/search",
            params={"q": query},
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if "results" in data and len(data["results"]) > 0:
                products = data["results"][:5]  # 5 محصول اول
                print(f"✅ {len(products)} محصول پیدا شد:\n")
                
                for i, product in enumerate(products, 1):
                    product_id = product.get("metadata", {}).get("product_id", product.get("id", ""))
                    title = product.get("metadata", {}).get("title_rewrite", product.get("name", "بدون عنوان"))
                    
                    # ساخت لینک باسلام
                    link = f"https://basalam.com/product/{product_id}"
                    
                    print(f"   {i}. {title}")
                    print(f"      🔗 {link}\n")
                    
                    all_products.append({
                        "category": category,
                        "title": title,
                        "link": link,
                        "product_id": product_id
                    })
            else:
                print("⚠️ محصولی پیدا نشد")
        else:
            print(f"❌ خطا در API: {response.status_code}")
    
    except Exception as e:
        print(f"❌ خطا: {e}")

# خلاصه لینک‌ها
print("\n" + "=" * 80)
print("📋 خلاصه تمام لینک‌های محصولات باسلام")
print("=" * 80 + "\n")

for product in all_products:
    print(f"🔹 [{product['category']}] {product['title']}")
    print(f"   {product['link']}\n")

# ذخیره در فایل
with open("basalam_products.json", "w", encoding="utf-8") as f:
    json.dump(all_products, f, ensure_ascii=False, indent=2)

print(f"💾 نتایج در فایل 'basalam_products.json' ذخیره شد.")
