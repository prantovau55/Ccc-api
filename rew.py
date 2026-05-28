import re
import os
import time
import random
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from faker import Faker

app = FastAPI(
    title="CYBER TEAM 999",
    description="Next-generation asynchronous core engine for advanced telegram operations.",
    version="4.0.0"
)

# --- ডাটা ভ্যালিডেশন মডেল (Pydantic V2) ---
class CardRequest(BaseModel):
    card_number: str

class GenRequest(BaseModel):
    bin_number: str
    quantity: Optional[int] = 10

class ProxyRequest(BaseModel):
    proxy_string: str

class SKRequest(BaseModel):
    sk_key: str

class PassAnalyzeRequest(BaseModel):
    password: str

# --- গ্লোবাল কান্ট্রি ফ্ল্যাগ জেনারেটর (ISO 3166-1) ---
def get_flag_emoji(country_code: str) -> str:
    if not country_code or len(country_code) != 2:
        return "🏳️"
    try:
        return "".join(chr(127397 + ord(char)) for char in country_code.upper())
    except Exception:
        return "🏳️"

# --- ম্যাথমেটিক্যাল লুহন চেকার (Luhn Algorithm) ---
def luhn_check(card_num: str) -> bool:
    total_sum = 0
    reverse_digits = card_num[::-1]
    for idx, digit in enumerate(reverse_digits):
        digit_int = int(digit)
        if idx % 2 == 1:
            digit_int *= 2
            if digit_int > 9:
                digit_int -= 9
        total_sum += digit_int
    return total_sum % 10 == 0

# --- আল্ট্রা-ফাস্ট ইন্টেলিজেন্ট MULTI-POOL BIN ইঞ্জিন ---
async def fetch_premium_bin_data(bin_digits: str) -> dict:
    import httpx
    clean_bin = bin_digits[:6]
    api_urls = [
        f"https://data.handyapi.com/bin/{clean_bin}",
        f"https://lookup.binlist.net/{clean_bin}"
    ]
    
    async with httpx.AsyncClient(follow_redirects=True) as client:
        for url in api_urls:
            try:
                response = await client.get(url, headers={'Accept-Version': '3'}, timeout=3.5)
                if response.status_code == 200:
                    data = response.json()
                    if "Country" in data:
                        raw_code = data.get("Country", {}).get("A2", "US").lower()
                        return {
                            "scheme": str(data.get("Scheme", "VISA/MASTER")).upper(),
                            "type": str(data.get("Type", "CREDIT")).upper(),
                            "brand": str(data.get("Brand", "CLASSIC")).upper(),
                            "country_full_name": str(data.get("Country", {}).get("Name", "United States")).title(),
                            "country_flag": get_flag_emoji(raw_code),
                            "country_code": raw_code,
                            "bank": str(data.get("Bank", "GLOBAL PREMIUM BANK 🏛️")).upper()
                        }
                    elif "country" in data:
                        raw_code = data.get("country", {}).get("alpha2", "US").lower()
                        return {
                            "scheme": str(data.get("scheme", "VISA/MASTER")).upper(),
                            "type": str(data.get("type", "CREDIT")).upper(),
                            "brand": str(data.get("brand", "CLASSIC")).upper(),
                            "country_full_name": str(data.get("country", {}).get("name", "United States")).title(),
                            "country_flag": get_flag_emoji(raw_code),
                            "country_code": raw_code,
                            "bank": str(data.get("bank", {}).get("name", "GLOBAL PREMIUM BANK 🏛️")).upper()
                        }
            except Exception:
                continue
                
    return {
        "scheme": "VISA/MASTER", "type": "CREDIT/DEBIT", "brand": "VIP ULTRA",
        "country_full_name": "United States", "country_flag": "🇺🇸", "country_code": "us",
        "bank": "INTERNATIONAL DIGITAL BANK 🏦"
    }

# =====================================================================
#                          API ENDPOINTS CORE
# =====================================================================

# --- ১. কার্ড ভ্যালিডেটর এন্ডপয়েন্ট (/check) ---
@app.post("/api/v1/check")
async def check_card_endpoint(payload: CardRequest):
    clean_number = re.sub(r'\D', '', payload.card_number)
    if len(clean_number) < 13 or len(clean_number) > 19:
        return {"status": "error", "message": "Invalid credit card length structure"}
    is_valid = luhn_check(clean_number)
    bin_info = await fetch_premium_bin_data(clean_number[:6])
    return {"status": "success", "card": clean_number, "valid": is_valid, "bin": clean_number[:6], **bin_info}

# --- ২. সিসি জেনারেটর এন্ডপয়েন্ট (/generate) ---
@app.post("/api/v1/generate")
async def generate_cards_endpoint(payload: GenRequest):
    bin_str = re.sub(r'\D', '', payload.bin_number)
    if len(bin_str) < 6:
        return {"status": "error", "message": "BIN sequence must be at least 6 digits"}
        
    cards_pool = []
    for _ in range(payload.quantity):
        cc_prefix = bin_str[:6]
        while len(cc_prefix) < 15:
            cc_prefix += str(random.randint(0, 9))
            
        total_sum = 0
        for idx, digit in enumerate(cc_prefix[::-1]):
            digit_val = int(digit)
            if idx % 2 == 0:
                digit_val *= 2
                if digit_val > 9:
                    digit_val -= 9
            total_sum += digit_val
        check_digit = (10 - (total_sum % 10)) % 10
        final_valid_card = cc_prefix + str(check_digit)
        
        month = f"{random.randint(1, 12):02d}"
        year = str(random.randint(2027, 2035))
        cvv = f"{random.randint(100, 999)}"
        cards_pool.append(f"{final_valid_card}|{month}|{year}|{cvv}")
        
    bin_info = await fetch_premium_bin_data(bin_str[:6])
    return {"status": "success", "bin": bin_str[:6], "quantity": payload.quantity, "cards": cards_pool, **bin_info}

# --- ৩. গ্লোবাল ফেক অ্যাড্রেস জেনারেটর ---
@app.get("/api/v1/fakeaddress/{country_code}")
async def get_localized_address(country_code: str):
    target_code = country_code.lower()
    locale_map = {"us": "en_US", "gb": "en_GB", "ca": "en_CA", "au": "en_AU", "in": "en_IN", "bd": "bn_BD", "br": "pt_BR", "fr": "fr_FR", "de": "de_DE", "ru": "ru_RU"}
    selected_locale = locale_map.get(target_code, "en_US")
    
    try:
        fake_engine = Faker(selected_locale)
        full_name, street, city = fake_engine.name(), fake_engine.street_address(), fake_engine.city()
        state = fake_engine.state() if hasattr(fake_engine, 'state') else "Central Region"
        zip_code, phone_num = fake_engine.postcode(), fake_engine.phone_number()
    except Exception:
        fake_engine = Faker("en_US")
        full_name, street, city, state, zip_code, phone_num = fake_engine.name(), fake_engine.street_address(), fake_engine.city(), fake_engine.state(), fake_engine.postcode(), fake_engine.phone_number()

    global_names = {"us": "United States", "bd": "Bangladesh", "br": "Brazil", "in": "India", "gb": "United Kingdom", "ca": "Canada", "au": "Australia", "fr": "France", "de": "Germany", "ru": "Russia"}
    return {"status": "success", "name": full_name, "street": street, "city": city, "state": state, "zip_code": zip_code, "phone": phone_num, "country_name": global_names.get(target_code, target_code.upper() + " Zone"), "country_flag": get_flag_emoji(target_code)}

# --- ৪. ক্রিপ্টোকারেন্সি মার্কেট ট্র্যাকার ---
@app.get("/api/v1/crypto/{coin_id}")
async def track_crypto_market(coin_id: str):
    import httpx
    async with httpx.AsyncClient() as client:
        try:
            target_coin = coin_id.lower()
            response = await client.get(f"https://api.coingecko.com/api/v3/simple/price?ids={target_coin}&vs_currencies=usd")
            if response.status_code == 200 and target_coin in response.json():
                return {"status": "success", "price": response.json()[target_coin]["usd"]}
        except Exception: pass
    return {"status": "error"}

# --- ৫. প্রক্সি পিং ভ্যালিডেটর ---
@app.post("/api/v1/proxycheck")
async def execute_proxy_handshake(payload: ProxyRequest):
    import httpx
    start_timer = time.time()
    clean_proxy = payload.proxy_string.strip()
    try:
        async with httpx.AsyncClient(proxies={"http://": f"http://{clean_proxy}", "https://": f"http://{clean_proxy}"}, timeout=5.0) as client:
            if (await client.get("https://www.google.com")).status_code == 200:
                return {"status": "live", "ping": f"{round((time.time() - start_timer) * 1000)}ms"}
    except Exception: pass
    return {"status": "dead"}

# 🔥 [NEW VIP FEATURE] — Stripe SK Live/Dead Checker Gate
@app.post("/api/v1/skcheck")
async def check_stripe_sk(payload: SKRequest):
    import httpx
    sk = payload.sk_key.strip()
    if not sk.startswith("sk_"):
        return {"status": "dead", "message": "Invalid Key Pattern Format"}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("https://api.stripe.com/v1/account", headers={"Authorization": f"Bearer {sk}"}, timeout=6.0)
            if response.status_code == 200:
                res_data = response.json()
                return {
                    "status": "live",
                    "id": res_data.get("id"),
                    "country": res_data.get("country", "US"),
                    "currency": res_data.get("default_currency", "usd").upper(),
                    "charges_enabled": res_data.get("charges_enabled", False),
                    "details_submitted": res_data.get("details_submitted", False)
                }
        except Exception: pass
    return {"status": "dead", "message": "Expired, Revoked or Invalid SK Key Token"}

# 🔥 [NEW VIP FEATURE] — User-Agent / Fake Browser Header Generator
@app.get("/api/v1/useragent")
def generate_premium_user_agent():
    chromes = [f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(110, 125)}.0.0.0 Safari/537.36",
               f"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(110, 125)}.0.0.0 Safari/537.36"]
    safaris = [f"Mozilla/5.0 (iPhone; CPU iPhone OS {random.randint(15, 17)}_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{random.randint(15, 17)}.4 Mobile/15E148 Safari/604.1"]
    androids = [f"Mozilla/5.0 (Linux; Android {random.randint(11, 14)}; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(110, 125)}.0.0.0 Mobile Safari/537.36"]
    
    selected = random.choice([chromes, safaris, androids])
    return {"status": "success", "user_agent": random.choice(selected)}

# 🔥 [NEW VIP FEATURE] — Password Cyber Security Strength Analyzer
@app.post("/api/v1/analyze-password")
def analyze_password_security(payload: PassAnalyzeRequest):
    pwd = payload.password
    if len(pwd) < 4: return {"status": "weak", "score": "0/10", "hack_time": "Instant", "warning": "Too Short!"}
    
    score = 0
    if len(pwd) >= 8: score += 3
    if len(pwd) >= 14: score += 2
    if re.search(r"[A-Z]", pwd): score += 2
    if re.search(r"[a-z]", pwd): score += 1
    if re.search(r"\d", pwd): score += 1
    if re.search(r"[@#$&!?_*]", pwd): score += 1
    
    status = "WEAK 🔴" if score < 5 else "MEDIUM 🟡" if score < 8 else "STRONG ULTRA VIP 🟢"
    times = ["0.01 Seconds", "4 Minutes", "3 Days", "18 Years", "9,000+ Centuries"]
    hack_time = times[0] if score <= 3 else times[1] if score <= 5 else times[2] if score <= 7 else times[3] if score <= 8 else times[4]
    
    return {"status": "success", "strength": status, "score": f"{score}/10", "hack_time": hack_time}

# 🔥 [NEW VIP FEATURE] — Dynamic Premium BIN Generator Pool
@app.get("/api/v1/bingen")
def dynamic_bin_generator():
    popular_bins = ["414720", "489504", "549184", "515676", "431156", "371241", "601100", "552434"]
    selected_bin = random.choice(popular_bins)
    schemes = ["VISA", "VISA", "MASTERCARD", "MASTERCARD", "VISA", "AMEX", "DISCOVER", "MASTERCARD"]
    idx = popular_bins.index(selected_bin)
    
    return {
        "status": "success", "bin": selected_bin, "scheme": schemes[idx], "type": "CREDIT",
        "brand": "SIGNATURE PREMIUM", "country_full_name": "United States", "country_flag": "🇺🇸",
        "bank": "CHASE / BANK OF AMERICA 🏛️"
    }

# 🔥 [NEW VIP FEATURE] — Clean Safe URL Shortener Gateway
@app.get("/api/v1/shorten")
async def secure_url_shortener(url: str):
    import httpx
    async with httpx.AsyncClient() as client:
        try:
            # ওয়ান-ক্লিক ক্লিন শর্ট এপিআই হ্যান্ডশেক
            res = await client.get(f"https://tinyurl.com/api-create.php?url={url.strip()}", timeout=5.0)
            if res.status_code == 200:
                return {"status": "success", "short_url": res.text}
        except Exception: pass
    return {"status": "error", "message": "Shortener network bypass failed"}

# --- সার্ভার বুটস্ট্র্যাপ রানার ---
if __name__ == "__main__":
    import uvicorn
    runtime_port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=runtime_port)
