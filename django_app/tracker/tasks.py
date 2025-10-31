from celery import shared_task
import requests
from django.core.mail import send_mail
from django.conf import settings
from .models import Product, PriceHistory, PriceAlert
import logging

logger = logging.getLogger(__name__)

@shared_task
def parse_product_price(product_id):
    try:
        product = Product.objects.get(id=product_id)
        logger.info(f"Parsing price for product: {product.url}")
        
        # Вызов FastAPI сервиса
        response = requests.post(
            "http://localhost:8001/parse", 
            json={"url": product.url},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            new_price = data['price']
            
            # Сохраняем историю цен
            PriceHistory.objects.create(product=product, price=new_price)
            
            # Обновляем название товара
            if not product.name and data.get('name'):
                product.name = data['name']
                product.save(update_fields=['name'])
            
            # Проверяем алерты
            check_price_alerts.delay(product.id, float(new_price))
            
            logger.info(f"Successfully updated price for {product.url}: {new_price}")
            return f"Price updated to {new_price}"
        else:
            error_msg = f"Failed to parse {product.url}: {response.text}"
            logger.error(error_msg)
            return error_msg
            
    except Exception as e:
        error_msg = f"Error parsing product {product_id}: {str(e)}"
        logger.error(error_msg)
        return error_msg

@shared_task
def check_price_alerts(product_id, current_price):
    try:
        product = Product.objects.get(id=product_id)
        active_alerts = PriceAlert.objects.filter(
            product=product, 
            is_active=True,
            target_price__gte=current_price  # Цена упала ниже целевой
        )
        
        for alert in active_alerts:
            send_alert_email.delay(
                alert.user.email,
                product.name or product.url,
                float(current_price),
                float(alert.target_price)
            )
            alert.is_active = False  # Деактивируем после отправки
            alert.save()
            
    except Exception as e:
        logger.error(f"Error checking alerts for product {product_id}: {str(e)}")

@shared_task
def send_alert_email(user_email, product_name, current_price, target_price):
    subject = f"Price Alert: {product_name}"
    message = f"""
    Good news! The price for {product_name} has dropped below your target price.
    
    Current price: ${current_price}
    Your target price: ${target_price}
    
    Happy shopping!
    """
    
    try:
        send_mail(
            subject,
            message,
            'noreply@pricetracker.com',
            [user_email],
            fail_silently=False,
        )
        logger.info(f"Alert email sent to {user_email} for {product_name}")
    except Exception as e:
        logger.error(f"Failed to send email to {user_email}: {str(e)}")

@shared_task
def parse_all_active_products():
    active_products = Product.objects.filter(is_active=True)
    logger.info(f"Starting periodic parse of {active_products.count()} active products")
    
    for product in active_products:
        parse_product_price.delay(product.id)