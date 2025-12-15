import requests
from bs4 import BeautifulSoup
import json
import re
import time

def crawl_yonex_rackets():
    """Crawl tất cả sản phẩm vợt Yonex từ 9 trang web"""
    products = []
    base_url = "https://shopvnb.com/vot-cau-long-yonex.html"
    
    # Crawl từ page 2 đến 10
    for page in range(2, 11):
        url = f"{base_url}?page={page}"
        print(f"Crawling page {page}: {url}")
        
        try:
            # Set user agent để tránh bị block
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            resp = requests.get(url, headers=headers, timeout=10)
            resp.encoding = 'utf-8'
            soup = BeautifulSoup(resp.text, "html.parser")
            
            # Tìm tất cả sản phẩm trong trang
            product_items = soup.find_all("div", class_="product-item")
            
            if not product_items:
                print(f"  Không tìm thấy sản phẩm trên trang {page}")
                continue
            
            for item in product_items:
                try:
                    # Trích xuất tên sản phẩm
                    name_tag = item.find("h2", class_="product-name")
                    if not name_tag:
                        name_tag = item.find("a", class_="product-name")
                    
                    if not name_tag:
                        continue
                    
                    ten_vot = name_tag.get_text(strip=True)
                    
                    # Trích xuất giá bán
                    price_tag = item.find("span", class_="product-price")
                    gia_ban = 0
                    
                    if price_tag:
                        price_text = price_tag.get_text(strip=True)
                        # Loại bỏ ký tự không phải số và chuyển đổi
                        price_match = re.search(r'[\d.]+', price_text.replace('.', '').replace(',', ''))
                        if price_match:
                            try:
                                gia_ban = int(price_match.group())
                            except:
                                gia_ban = 0
                    
                    # Trích xuất mô tả kỹ thuật
                    desc_tag = item.find("div", class_="product-description")
                    if not desc_tag:
                        desc_tag = item.find("p", class_="product-description")
                    
                    mo_ta_kt = ""
                    if desc_tag:
                        mo_ta_kt = desc_tag.get_text(strip=True)[:200]  # Lấy 200 ký tự đầu
                    
                    # Phân loại phong cách chơi dựa vào tên và mô tả
                    full_text = (ten_vot + " " + mo_ta_kt).lower()
                    phong_cach_choi = classify_playing_style(full_text)
                    
                    # Tạo sản phẩm
                    product = {
                        "TEN_VOT": ten_vot,
                        "GIA_BAN": gia_ban,
                        "MO_TA_KT": mo_ta_kt,
                        "PHONG_CACH_CHOI": phong_cach_choi
                    }
                    
                    products.append(product)
                    print(f"  ✓ {ten_vot} - {gia_ban:,} VND")
                    
                except Exception as e:
                    print(f"  Lỗi xử lý sản phẩm: {e}")
                    continue
        
        except Exception as e:
            print(f"Lỗi crawl trang {page}: {e}")
            continue
        
        # Delay để tránh bị block
        time.sleep(1)
    
    return products


def classify_playing_style(text):
    """Phân loại phong cách chơi dựa vào từ khóa"""
    text = text.lower()
    
    # Kiểm tra từ khóa để phân loại
    if any(word in text for word in ['tấn công', 'attack', 'agressive', 'astrox']):
        return "Tấn công"
    elif any(word in text for word in ['phản tạt', 'counter', 'nanoflare']):
        return "Phản tạt"
    elif any(word in text for word in ['tốc độ', 'speed', 'quick']):
        return "Tốc độ"
    elif any(word in text for word in ['kiểm soát', 'control']):
        return "Kiểm soát"
    elif any(word in text for word in ['công thủ', 'allround', 'versatile']):
        return "Công thủ"
    elif any(word in text for word in ['thủ', 'defense']):
        return "Thủ"
    else:
        return "Đa năng"


def crawl_news(store):
    """Hàm crawl sản phẩm vợt Yonex và lưu vào database"""
    products = crawl_yonex_rackets()
    
    if products:
        print(f"\n✓ Tổng cộng crawl được {len(products)} sản phẩm")
        
        # Lưu sản phẩm vào database
        for idx, product in enumerate(products, 1):
            # Tạo mã sản phẩm dạng VOT0001, VOT0002, ...
            ma_vot = f"VOT{idx:04d}"
            
            # Thêm thông tin hãng sản xuất
            product_with_id = {
                "MA_VOT": ma_vot,
                **product,
                "hang_san_xuat": {
                    "MA_HANG": "H001",
                    "TEN_HANG": "Yonex"
                },
                "ton_kho": {
                    "SO_LUONG_TON": 10,
                    "NGUONG_CANH_BAO": 2,
                    "GIA_VON": int(product["GIA_BAN"] * 0.8) if product["GIA_BAN"] > 0 else 0
                },
                "danh_gia": []
            }
            
            store.create(product_with_id)
        
        # Lưu JSON file với MA_VOT
        products_with_ids = []
        for idx, product in enumerate(products, 1):
            ma_vot = f"VOT{idx:04d}"
            products_with_ids.append({
                "MA_VOT": ma_vot,
                **product
            })
        
        with open('caulong/data/sanpham_yonex.JSON', 'w', encoding='utf-8') as f:
            json.dump(products_with_ids, f, ensure_ascii=False, indent=2)
        
        print(f"✓ Đã lưu danh sách sản phẩm vào sanpham_yonex.JSON (với MA_VOT từ VOT0001 đến VOT{len(products):04d})")
        
        return products_with_ids
    else:
        print("Không tìm được sản phẩm nào")
        return []

