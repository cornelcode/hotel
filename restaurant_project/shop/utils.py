from decimal import Decimal
from django.conf import settings
from .models import Meal

CART_SESSION_ID = 'cart'

def _get_cart(session):
    return session.setdefault(CART_SESSION_ID, {})

def add_to_cart(session, meal_id, qty=1):
    cart = _get_cart(session)
    meal = Meal.objects.get(id=meal_id)
    item = cart.get(str(meal_id), {'quantity':0, 'price': str(meal.price)})
    item['quantity'] = item['quantity'] + int(qty)
    cart[str(meal_id)] = item
    session.modified = True

def remove_from_cart(session, meal_id):
    cart = _get_cart(session)
    if str(meal_id) in cart:
        del cart[str(meal_id)]
        session.modified = True

def update_cart(session, meal_id, qty):
    cart = _get_cart(session)
    if str(meal_id) in cart:
        cart[str(meal_id)]['quantity'] = int(qty)
        session.modified = True

def cart_items(session):
    cart = _get_cart(session)
    items = []
    total = Decimal('0.00')
    for meal_id, data in cart.items():
        meal = Meal.objects.get(id=int(meal_id))
        quantity = data['quantity']
        price = Decimal(data['price'])
        line_total = price * quantity
        total += line_total
        items.append({
            'meal': meal,
            'quantity': quantity,
            'price': price,
            'line_total': line_total,
        })
    return items, total

def clear_cart(session):
    if CART_SESSION_ID in session:
        del session[CART_SESSION_ID]
        session.modified = True
