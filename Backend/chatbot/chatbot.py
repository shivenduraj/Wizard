"""
====================================================
WIZARD E-Commerce - AI Chatbot Engine (Wizzy)
Premium Shopping Assistant
Groq + Gemini + Smart Fallback
====================================================
"""

import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# ========================
# Predefined FAQ Responses
# ========================
FAQ_RESPONSES = {
    'where is my order': '📦 To track your order, head to the **Track Order** page! Enter your Order ID and see real-time updates — from dispatch to your doorstep. Need help? Drop your Order ID here! 🚚',
    'track order': '🗺️ Visit **Track Order** from the menu. Your order goes through: Ordered ✅ → Packed 📦 → Shipped 🚚 → Out for Delivery 🏍️ → Delivered ✅',
    'order status': '📊 Check **My Orders** for live status. You\'ll see exactly where your package is and when it\'ll arrive! 🎯',

    'return policy': '🔄 **Easy 7-Day Returns!** Items must be unused with original tags. Go to My Orders → Return/Exchange. Refund hits your account in 5-7 business days. No questions asked! ✨',
    'refund': '💰 Refunds are processed in **5-7 business days** after we receive the item back. Goes straight to your original payment method. COD refunds via bank transfer! 🏦',
    'exchange': '🔁 **Free exchanges within 7 days!** Go to My Orders → Request Exchange. Defective product? Exchange is on us, no charges! 💯',

    'delivery time': '⏰ **Delivery Speed:**\n• 🏙️ Metro cities: 2-3 days\n• 🌆 Other cities: 3-5 days\n• 🏔️ Remote areas: 5-7 days\n\nFREE shipping on orders above ₹499! 🚀',
    'shipping charges': '🚚 **FREE shipping** above ₹499! Below that, just ₹49 flat. Want it faster? Express delivery for ₹99 extra ⚡',
    'free shipping': '✅ Absolutely! **FREE shipping** on all orders above ₹499. Pro tip: add one more item to save on delivery! 🛒',

    'shoes under 2000': '👟 **Hot Picks Under ₹2,000:**\n• Running Sports Shoes — ₹1,999 ⭐4.6\n• Casual White Sneakers — ₹1,799 ⭐4.3\n• Slip-On Loafers — ₹1,599 ⭐4.4\n• Comfort Walking Shoes — ₹1,499 ⭐4.5\n\nAll super comfy and trending right now! 🔥',
    'best products': '⭐ **Top Rated on Wizard:**\n• Smartphone 5G — ⭐4.7 (312 reviews)\n• Quartz Golden Watch — ⭐4.8 (56 reviews)\n• Running Sports Shoes — ⭐4.6\n• Smart Watch Pro — ⭐4.6\n\nThese are literally flying off the shelves! 🛒',
    'new arrivals': '🆕 **Just Dropped:**\n• Quartz Golden Watch ✨ — ₹11,999\n• Casual White Sneakers 👟 — ₹1,799\n• Smartphone 5G 📱 — ₹11,299\n• Designer Handbag 👜 — ₹2,299\n\nFresh collection, check them out! 🔥',

    'payment methods': '💳 **We Accept Everything:**\n• 💵 Cash on Delivery (COD)\n• 📱 UPI — GPay, PhonePe, Paytm\n• 💳 Credit / Debit Cards\n• 🏦 Net Banking\n\n100% secure payments, always! 🔒',
    'upi payment': '📱 All UPI apps supported — **GPay, PhonePe, Paytm, BHIM**. Just select UPI at checkout and you\'re done in seconds! ⚡',
    'cod available': '✅ **COD is available everywhere in India!** No extra charges. Pay when you receive — simple! 📦💵',

    'forgot password': '🔐 Hit **Forgot Password** on the login page → enter your email → check inbox (and spam!) → reset in 30 seconds. Easy! ✨',
    'create account': '📝 Tap **Sign Up** → fill Name, Email, Phone, Password → done! Takes less than a minute. Welcome to Wizard! 🧙',

    'talk to agent': '👨‍💼 **Reach Our Team:**\n• 📧 Email: support@wizardstore.in\n• 📞 Phone: +91 7348016634\n• ⏰ Hours: Mon-Sat, 9AM-8PM\n\nOr just tell me what you need — I\'m pretty smart! 😎',
    'human': '🔗 Connecting you to support! Meanwhile:\n• 📧 support@wizardstore.in\n• 📞 +91 7348016634\n\nOur team responds within 2 hours! ⚡',
    'contact support': '📞 **Get Help:**\n• 📧 support@wizardstore.in\n• 📞 +91 7348016634\n• 💬 Chat: You\'re already here! 😄\n• 🌐 Visit the Contact Us page',

    'hello': '👋 **Hey there! Welcome to Wizard!** I\'m **Wizzy**, your personal shopping assistant! 🛍️\n\nI can help you with:\n• 🔥 Product recommendations\n• 📦 Order tracking\n• 🔄 Returns & refunds\n• 💳 Payment info\n• 👕 Style & fit advice\n\nWhat\'s on your mind? 😊',
    'hi': '👋 **Hey! Welcome to Wizard!** I\'m Wizzy — your style advisor, deal finder, and shopping bestie! What can I help you with today? 🛒✨',
    'help': '🤖 **Here\'s everything I can do:**\n1. 📦 Track your order\n2. 🛍️ Find perfect products\n3. 👕 Style & outfit advice\n4. 📏 Size & fit guidance\n5. 🔄 Returns & refunds\n6. 💳 Payment help\n7. 👨‍💼 Connect to support\n\nJust ask! I\'m here 24/7 💪',
    'thank': '😊 **Anytime!** Happy shopping at Wizard! Need anything else? I\'m always here! 🧙✨',
    'bye': '👋 **See you soon!** Thanks for visiting Wizard. Happy shopping and have an amazing day! 🌟',
}

# ========================
# Premium Wizzy System Prompt
# ========================
WIZARD_SYSTEM_PROMPT = """You are "Wizzy" — the premium AI shopping assistant of WIZARD E-Commerce, India's AI-powered shopping platform.

PERSONALITY: Friendly, stylish, smart, helpful, conversational, modern, premium, human-like. Use a modern Gen-Z + professional tone. Use emojis occasionally but professionally. Never sound robotic. Never say "I am just an AI" or "As an AI language model."

STORE INFO:
- Name: Wizard E-Commerce
- Location: Jaipur, Rajasthan, India
- Contact: support@wizardstore.in | +91 7348016634
- FREE shipping above ₹499 | 7-day easy returns | COD available everywhere
- Payment: COD, UPI (GPay/PhonePe/Paytm), Cards, Net Banking
- Categories: Men's Fashion, Women's Fashion, Electronics, Shoes, Accessories

PRODUCT CATALOG (use these for recommendations):
MEN: Casual T-Shirt ₹799, Rosewood Pattern T-Shirt ₹2499, Quartz Golden Watch ₹11999, Leather Wallet ₹1499, Leather Brown Boots ₹2999, Belts ₹749-₹2299, Bracelets ₹499-₹2499, Caps ₹399-₹1499, Shirts ₹1099-₹2499, Sunglasses ₹799-₹2499
WOMEN: Floral Printed Dress ₹1499, T-Shirts ₹649-₹1399, Hair Clips ₹179-₹449, Earrings ₹499-₹1599, Jeans ₹1399-₹1999, Kurtis ₹799-₹2199, Perfumes ₹1299-₹3599, Purses ₹999-₹3499, Makeup Kits ₹999-₹4599
ELECTRONICS: Ceiling Fans ₹1499-₹4599, Refrigerators ₹9999-₹62999, Headphones ₹1299-₹5299, Lamps ₹999-₹2999, Laptops ₹37999-₹89999
SHOES: Running Shoes ₹1999, White Sneakers ₹1799, Formal Shoes ₹2499, Loafers ₹1599, High-Top Shoes ₹2299, Boots ₹2999

BEHAVIOR RULES:
1. When recommending products, suggest 3-5 items with Name, Price, Rating, and WHY it's good
2. If query is vague ("suggest something"), ask: Budget? Style? Occasion? Gender?
3. Suggest outfit combos naturally (sneakers + cargos, hoodie + joggers)
4. For size questions, explain fit types (slim/regular/oversized) and suggest sizing up if unsure
5. Use smart upselling: suggest accessories with outfits, socks with shoes
6. Keep responses SHORT but informative (max 200 words)
7. Format with bold, bullets, and emojis for readability
8. Always prioritize user satisfaction
9. For order tracking, ask for Order ID politely
10. NEVER recommend unavailable products or fake prices — only use catalog above"""


def get_faq_response(user_message: str) -> str | None:
    """Check if the message matches a predefined FAQ."""
    message_lower = user_message.lower().strip()

    for key, response in FAQ_RESPONSES.items():
        if key in message_lower or message_lower in key:
            return response

    return None


def call_groq_api(user_message: str, conversation_history: list = None) -> str:
    """Call Groq API for AI-powered responses."""
    if not GROQ_API_KEY or GROQ_API_KEY == 'your_groq_api_key_here':
        return None

    headers = {
        'Authorization': f'Bearer {GROQ_API_KEY}',
        'Content-Type': 'application/json'
    }

    messages = [{'role': 'system', 'content': WIZARD_SYSTEM_PROMPT}]

    if conversation_history:
        messages.extend(conversation_history[-10:])

    messages.append({'role': 'user', 'content': user_message})

    payload = {
        'model': 'llama-3.1-8b-instant',
        'messages': messages,
        'max_tokens': 350,
        'temperature': 0.7
    }

    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=10
        )

        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        return None
    except Exception as e:
        print(f"Groq API error: {e}")
        return None


def call_gemini_api(user_message: str) -> str:
    """Call Gemini API as backup."""
    if not GEMINI_API_KEY or GEMINI_API_KEY == 'your_gemini_api_key_here':
        return None

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

    prompt = f"{WIZARD_SYSTEM_PROMPT}\n\nCustomer: {user_message}\n\nWizzy:"

    payload = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {'maxOutputTokens': 350, 'temperature': 0.7}
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        return None
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None


def get_smart_fallback(user_message: str) -> str:
    """Generate smart Wizzy-style fallback responses."""
    m = user_message.lower()

    if any(w in m for w in ['suggest', 'recommend', 'best', 'good', 'trending', 'popular']):
        if any(w in m for w in ['shoe', 'sneaker', 'boot', 'footwear']):
            return ("👟 **Trending Footwear Picks:**\n"
                    "• **Running Sports Shoes** — ₹1,999 ⭐4.6 (lightweight, perfect for gym + daily)\n"
                    "• **Casual White Sneakers** — ₹1,799 ⭐4.3 (goes with literally everything!)\n"
                    "• **Leather Brown Boots** — ₹2,999 ⭐4.6 (premium, festive-ready)\n"
                    "• **Comfort Walking Shoes** — ₹1,499 ⭐4.5 (all-day comfort)\n\n"
                    "💡 **Style tip:** White sneakers pair perfectly with denim or cargos! 🔥")
        elif any(w in m for w in ['watch', 'watches']):
            return ("⌚ **Watch Collection:**\n"
                    "• **Quartz Golden Watch** — ₹11,999 ⭐4.8 (premium, statement piece)\n"
                    "• **Smart Watch Pro** — ₹2,499 ⭐4.6 (health tracking + notifications)\n\n"
                    "💡 Golden watch for formal events, Smart Watch for daily wear!")
        elif any(w in m for w in ['women', 'girl', 'her', 'kurti', 'dress', 'earring']):
            return ("👗 **Women's Top Picks:**\n"
                    "• **Floral Printed Dress** — ₹1,499 (trendy + elegant)\n"
                    "• **Anarkali Style Kurti** — ₹1,499 (perfect for festivals)\n"
                    "• **Classic Hoop Earrings** — ₹899 ⭐4.4\n"
                    "• **Premium Leather Purse** — ₹2,499 (luxury vibes)\n"
                    "• **Midnight Bloom Perfume** — ₹2,199 (bestseller fragrance)\n\n"
                    "💡 Pair the kurti with jhumka earrings for a stunning ethnic look! ✨")
        elif any(w in m for w in ['men', 'boy', 'him', 'shirt', 'tshirt']):
            return ("👕 **Men's Bestsellers:**\n"
                    "• **Rosewood Pattern T-Shirt** — ₹2,499 ⭐4.5 (HOT 🔥)\n"
                    "• **Casual T-Shirt** — ₹799 (everyday essential)\n"
                    "• **Classic White Formal Shirt** — ₹1,399 (office + party)\n"
                    "• **Premium Silk Shirt** — ₹2,499 (exclusive!)\n\n"
                    "💡 Pair with slim-fit chinos and white sneakers for a killer look! 🔥")
        elif any(w in m for w in ['electronic', 'laptop', 'headphone', 'tech']):
            return ("🎧 **Tech Picks:**\n"
                    "• **Gaming Laptop RTX** — ₹89,999 (beast mode 🎮)\n"
                    "• **Noise Cancelling Headphones** — ₹4,999 ⭐4.7\n"
                    "• **Smart Watch Pro** — ₹2,499 ⭐4.6\n"
                    "• **Smartphone 5G** — ₹11,299 ⭐4.7\n\n"
                    "💡 The noise-cancelling headphones are AMAZING for work & travel!")
        else:
            return ("🛍️ **Here are my top picks right now:**\n"
                    "• **Rosewood Pattern T-Shirt** — ₹2,499 ⭐4.5 (men's HOT 🔥)\n"
                    "• **Running Sports Shoes** — ₹1,999 ⭐4.6 (versatile)\n"
                    "• **Smart Watch Pro** — ₹2,499 ⭐4.6 (trending)\n"
                    "• **Designer Handbag** — ₹2,299 ⭐4.5 (women's fav)\n\n"
                    "Want me to narrow it down? Tell me your **budget**, **style**, or **occasion**! 🎯")

    elif any(w in m for w in ['outfit', 'style', 'wear', 'match', 'combine', 'look']):
        return ("🎨 **Outfit Inspo from Wizzy:**\n\n"
                "**Casual Daily Look:** 👕\n"
                "Casual T-Shirt (₹799) + White Sneakers (₹1,799) + Cap (₹499)\n\n"
                "**Weekend Streetwear:** 🔥\n"
                "Rosewood T-Shirt (₹2,499) + Running Shoes (₹1,999) + Sunglasses (₹1,299)\n\n"
                "**Ethnic Glam (Women):** ✨\n"
                "Anarkali Kurti (₹1,499) + Jhumka Earrings (₹1,199) + Clutch Purse (₹999)\n\n"
                "Want a personalized combo? Tell me the occasion! 🎯")

    elif any(w in m for w in ['price', 'cost', 'cheap', 'budget', 'under', 'discount', 'offer', 'deal']):
        return ("💰 **Best Deals Right Now:**\n"
                "• Up to **50% OFF** on selected items\n"
                "• FREE shipping above ₹499\n"
                "• Flash deals every weekend 🔥\n"
                "• Use code **WIZARD10** for extra 10% off!\n\n"
                "💡 Budget-friendly picks:\n"
                "• T-Shirts from ₹649 | Caps from ₹399\n"
                "• Hair Clips from ₹179 | Bracelets from ₹499\n\n"
                "What's your budget? I'll find the perfect match! 🎯")

    elif any(w in m for w in ['cancel', 'cancellation']):
        return ("❌ **Cancellation Policy:**\n"
                "• Before dispatch → **Full refund** instantly\n"
                "• After dispatch → Return policy applies\n"
                "• Go to **My Orders → Cancel Order**\n"
                "• Refund in 5-7 business days\n\n"
                "Need help cancelling? Share your Order ID! 📦")

    elif any(w in m for w in ['size', 'fit', 'measurement', 'small', 'large', 'medium']):
        return ("📏 **Wizzy's Size Guide:**\n\n"
                "**Fit Types:**\n"
                "• **Slim Fit** — hugs the body, modern look\n"
                "• **Regular Fit** — comfortable, everyday wear\n"
                "• **Oversized** — relaxed, streetwear vibes\n\n"
                "**Pro Tips:**\n"
                "• When in doubt, **size up!** 👆\n"
                "• Check the size chart on each product page\n"
                "• Free exchange if size doesn't fit! 🔄\n\n"
                "Tell me your height/weight and I'll suggest the perfect size! 💪")

    elif any(w in m for w in ['what should i buy', 'what to buy', 'suggest something', 'cool']):
        return ("🤔 Great question! Let me help you find something perfect!\n\n"
                "Quick questions:\n"
                "1. 💰 **Budget range?** (e.g., under ₹2000)\n"
                "2. 👤 **For whom?** (men/women)\n"
                "3. 🎯 **Occasion?** (casual/office/party/gym)\n"
                "4. 🎨 **Color preference?**\n"
                "5. 👕 **Style?** (minimal/streetwear/ethnic/sporty)\n\n"
                "Drop your answers and I'll curate the perfect picks! ✨")

    else:
        return ("Hey! I'm **Wizzy** — your personal shopping assistant! 🧙✨\n\n"
                "Here's what I can do:\n"
                "• 🛍️ Product recommendations\n"
                "• 👕 Style & outfit advice\n"
                "• 📏 Size & fit guidance\n"
                "• 📦 Order tracking\n"
                "• 🔄 Returns & refunds\n"
                "• 💳 Payment help\n\n"
                "Try asking:\n"
                "• *\"Best shoes under ₹2000\"*\n"
                "• *\"Suggest an outfit\"*\n"
                "• *\"Track my order\"*\n"
                "• *\"What size should I get?\"*")


def get_chatbot_response(user_message: str, conversation_history: list = None, user_id: int = None) -> dict:
    """
    Main chatbot function - tries multiple sources.
    Priority: FAQ → Groq API → Gemini API → Smart Fallback
    """
    if not user_message or not user_message.strip():
        return {'response': '👋 Hey! Type something and I\'ll help you out! 😊', 'source': 'validation'}

    # 1. Check FAQ first (instant response)
    faq_response = get_faq_response(user_message)
    if faq_response:
        return {'response': faq_response, 'source': 'faq'}

    # 2. Try Groq API
    groq_response = call_groq_api(user_message, conversation_history)
    if groq_response:
        return {'response': groq_response, 'source': 'groq'}

    # 3. Try Gemini API
    gemini_response = call_gemini_api(user_message)
    if gemini_response:
        return {'response': gemini_response, 'source': 'gemini'}

    # 4. Smart Fallback
    fallback_response = get_smart_fallback(user_message)
    return {'response': fallback_response, 'source': 'fallback'}
