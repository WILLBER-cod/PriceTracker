from fastapi import FastAPI, HTTPException
import httpx
from bs4 import BeautifulSoup
import redis
import logging
import re

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("parsing_service.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Price Parser API")
redis_client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)

def extract_price_from_text(text):
    """Извлекает цену из текста используя регулярные выражения"""
    patterns = [
        r'[\$€£]?(\d+[.,]\d{2})[\$€£]?', 
        r'price["\']?\s*[:=]\s*["\']?(\d+[.,]\d{2})', 
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            price_str = matches[0].replace(',', '.')
            try:
                return float(price_str)
            except ValueError:
                continue
    return None

@app.post("/parse")
async def parse_price(data: dict):
    url = data.get("url")
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")

    logger.info(f"Parsing URL: {url}")

    cached_price = redis_client.get(f"price_cache:{url}")
    if cached_price:
        cached_name = redis_client.get(f"name_cache:{url}") or ""
        logger.info(f"Returning cached data for {url}")
        return {
            "price": float(cached_price),
            "name": cached_name,
            "cached": True
        }

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")

    redis_client.setex(f"html:{url}", 3600, response.text)

    soup = BeautifulSoup(response.text, 'html.parser')
    
    price = None
    name = ""
    
    price_selectors = [
        'meta[property="product:price"]',
        'meta[name="price"]',
        'meta[itemprop="price"]',
        'meta[name="twitter:data1"]',
    ]
    
    for selector in price_selectors:
        price_meta = soup.select_one(selector)
        if price_meta and price_meta.get('content'):
            try:
                price = float(price_meta['content'].replace(',', '.'))
                break
            except ValueError:
                continue

    if not price:
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            try:
                script_text = script.string
                if script_text and '"price"' in script_text:
                    price_match = re.search(r'"price"\s*:\s*"([^"]+)"', script_text)
                    if price_match:
                        price_str = price_match.group(1).replace(',', '.')
                        price = float(price_str)
                        break
            except:
                continue

    if not price:
        price = extract_price_from_text(response.text)

    name_selectors = [
        'meta[property="og:title"]',
        'meta[name="twitter:title"]',
        'h1',
        '.product-title',
        '[class*="title"]',
    ]
    
    for selector in name_selectors:
        name_element = soup.select_one(selector)
        if name_element and name_element.get('content'):
            name = name_element['content']
            break
        elif name_element and name_element.text:
            name = name_element.text.strip()
            break

    if price:
        redis_client.setex(f"price_cache:{url}", 1800, price)
        if name:
            redis_client.setex(f"name_cache:{url}", 1800, name)
        
        logger.info(f"Successfully parsed {url}: price={price}, name={name}")
        return {
            "price": price,
            "name": name,
            "cached": False
        }
    else:
        logger.error(f"Could not find price on {url}")
        raise HTTPException(status_code=404, detail="Price not found on the page")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Price Parser API"}