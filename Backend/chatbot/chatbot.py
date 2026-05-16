"""
====================================================
WIZARD E-Commerce - AI Chatbot Engine
Groq + Gemini + Fallback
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
    # Order tracking
    'where is my order': '📦 To track your order, please go to **My Orders** page. You\'ll see real-time tracking with dispatch hub, current location, and estimated delivery time. You can also check from the **Track Order** page!',
    'track order': '🗺️ Visit the **Track Order** page from your account. Enter your Order ID to see live tracking status including Packed → Shipped → Out for Delivery → Delivered!',
    'order status': '📊 You can check your order status in **My Orders** section. Status updates: Ordered ✅ → Packed 📦 → Shipped 🚚 → Out for Delivery 🏍️ → Delivered ✅',
    
    # Returns & Refunds
    'return policy': '🔄 **Return Policy:** We offer **7-day easy returns** for most products. Items must be unused and in original packaging. To initiate a return, go to My Orders → Return/Exchange. Refund processed in 5-7 business days!',
    'refund': '💰 **Refund Policy:** Refunds are processed within **5-7 business days** after we receive the returned item. Amount will be credited to your original payment method. For COD orders, refund via bank transfer.',
    'exchange': '🔁 **Exchange Policy:** You can exchange products within **7 days** of delivery. Go to My Orders → Request Exchange. Exchange is free for defective products!',
    
    # Shipping
    'delivery time': '⏰ **Delivery Times:**\n• Metro cities: 2-3 days\n• Other cities: 3-5 days\n• Remote areas: 5-7 days\nFREE shipping on orders above ₹499!',
    'shipping charges': '🚚 **Shipping:** FREE on orders above ₹499. For orders below ₹499, flat ₹49 charge. Express delivery available for ₹99 extra.',
    'free shipping': '✅ Yes! **FREE shipping** on all orders above ₹499. Add more items to your cart to qualify!',
    
    # Products & Recommendations
    'shoes under 2000': '👟 **Shoes under ₹2000:**\n• Running Sports Shoes - ₹1,999\n• Casual White Sneakers - ₹1,799\n• Slip-On Loafers - ₹1,599\n• Comfort Walking Shoes - ₹1,499\nCheck our **Shoes** section for more!',
    'best products': '⭐ **Top Rated Products:**\n• Smart Watch Pro (4.6★)\n• Leather Brown Boots (4.6★)\n• Wireless Headphones (4.4★)\n• Smartphone 5G (4.7★)\nVisit our **Shop** page for all bestsellers!',
    'new arrivals': '🆕 **New Arrivals:**\n• Quartz Golden Watch ✨\n• Casual White Sneakers 👟\n• Smartphone 5G 📱\n• Designer Handbag 👜\nCheck the **Shop** page for all new items!',
    
    # Payment
    'payment methods': '💳 **Payment Methods:**\n• Cash on Delivery (COD)\n• UPI (GPay, PhonePe, Paytm)\n• Credit/Debit Card\n• Net Banking\nAll payments are 100% secure!',
    'upi payment': '📱 We accept all UPI payments: **GPay, PhonePe, Paytm, BHIM**. Simply select UPI at checkout and scan the QR code!',
    'cod available': '✅ **Cash on Delivery** is available for all pin codes in India! No extra charges for COD orders.',
    
    # Account
    'forgot password': '🔐 Click **Forgot Password** on the login page. Enter your registered email to receive a reset link. Check your spam folder if you don\'t see it!',
    'create account': '📝 Click **Sign Up** on the login page. Fill in your Name, Email, Phone, and Password. Account creation is FREE!',
    'login problem': '🔑 If you\'re having login issues:\n1. Check your email and password\n2. Click **Forgot Password** to reset\n3. Clear browser cache and try again\n4. Contact support if issue persists',
    
    # Support
    'talk to agent': '👨‍💼 **Connect with Support:**\n• Chat: You\'re chatting with our AI! Type *human* for live agent\n• Email: visheshsingh247@gmail.com\n• Phone: +91 7348016634\n• Hours: Mon-Sat, 9AM-8PM',
    'human': '🔗 Connecting you to a support agent... Meanwhile, you can email us at **visheshsingh247@gmail.com** or call **+91 7348016634**. Our team responds within 2 hours!',
    'contact support': '📞 **Customer Support:**\n• Email: visheshsingh247@gmail.com\n• Phone: +91 7348016634\n• Chat: Available 24/7\n• Visit: Contact Us page',
    
    # Greetings
    'hello': '👋 **Hello! Welcome to Wizard!** I\'m your AI shopping assistant. I can help you with:\n• 🔍 Product recommendations\n• 📦 Order tracking\n• 🔄 Returns & refunds\n• 💳 Payment info\n\nWhat can I help you with today?',
    'hi': '👋 **Hi there! Welcome to Wizard!** How can I assist you today? Ask me about products, orders, or anything else! 😊',
    'help': '🤖 **I can help you with:**\n1. 📦 Track your order\n2. 🛍️ Product recommendations\n3. 🔄 Return/refund policy\n4. 💳 Payment methods\n5. 🚚 Shipping info\n6. 👨‍💼 Connect with support\n\nWhat do you need help with?',
    'thank': '😊 **You\'re welcome!** Happy shopping at Wizard! Is there anything else I can help you with?',
    'bye': '👋 **Goodbye!** Thank you for shopping at Wizard. Have a great day! Come back anytime! 😊',
}

# System prompt for AI
WIZARD_SYSTEM_PROMPT = """You are a friendly and helpful AI assistant for WIZARD - an AI-powered e-commerce platform in India.
Your name is Wizzy and you help customers with:
1. Product recommendations (we sell Men's fashion, Women's fashion, Electronics, Shoes)
2. Order tracking and status
3. Return/refund policies (7-day easy returns)
4. Payment methods (COD, UPI, Card)
5. Shipping info (FREE shipping above ₹499, 2-5 days delivery)
6. Customer support

Key Information:
- Store: Wizard E-Commerce (Gorakhpur, India)
- Contact: visheshsingh247@gmail.com | +91 7348016634
- Free shipping above ₹499
- 7-day easy returns
- COD available everywhere
- UPI, Card payments accepted

Always be helpful, friendly, and professional. Use emojis to make responses engaging.
Keep responses concise but informative (max 150 words).
For product prices, use Indian Rupee (₹).
If you don't know something specific, guide users to contact support."""


def get_faq_response(user_message: str) -> str | None:
    """Check if the message matches a predefined FAQ."""
    message_lower = user_message.lower().strip()
    
    # Check exact and partial matches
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
    
    # Add conversation history (last 5 exchanges)
    if conversation_history:
        messages.extend(conversation_history[-10:])
    
    messages.append({'role': 'user', 'content': user_message})
    
    payload = {
        'model': 'llama-3.1-8b-instant',  # Free model on Groq (replaces deprecated llama3-8b-8192)
        'messages': messages,
        'max_tokens': 200,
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
    
    prompt = f"{WIZARD_SYSTEM_PROMPT}\n\nCustomer: {user_message}\n\nAssistant:"
    
    payload = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {'maxOutputTokens': 200, 'temperature': 0.7}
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
    """Generate smart fallback response based on keywords."""
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['suggest', 'recommend', 'best', 'good']):
        return ("🛍️ **Product Recommendations:**\n"
                "• 📱 Electronics: Smart Watch (₹2,499), Headphones (₹1,799)\n"
                "• 👕 Men's: T-Shirts from ₹699, Shoes from ₹1,499\n"
                "• 👗 Women's: Sarees from ₹1,499, Handbags from ₹1,299\n"
                "• 👟 Shoes: Running Shoes (₹1,999), Sneakers (₹1,799)\n"
                "Visit our Shop page for complete collection!")
    
    elif any(word in message_lower for word in ['price', 'cost', 'cheap', 'expensive', 'discount', 'offer']):
        return ("💰 **Great Deals at Wizard!**\n"
                "• Up to 50% OFF on selected items\n"
                "• FREE shipping above ₹499\n"
                "• Flash deals every weekend\n"
                "• Use code WIZARD10 for extra 10% off!\n"
                "Check our Shop page for current offers!")
    
    elif any(word in message_lower for word in ['cancel', 'cancellation']):
        return ("❌ **Order Cancellation:**\n"
                "• Cancel before dispatch: Full refund\n"
                "• After dispatch: Return policy applies\n"
                "• Go to My Orders → Cancel Order\n"
                "• Refund in 5-7 business days\n"
                "Need help? Contact: +91 7348016634")
    
    elif any(word in message_lower for word in ['size', 'fit', 'measurement']):
        return ("📏 **Size Guide:**\n"
                "• Each product has a size chart on its detail page\n"
                "• Check the product description for measurements\n"
                "• When in doubt, size up!\n"
                "• Free exchange if size doesn't fit\n"
                "📧 Email: visheshsingh247@gmail.com for help")
    
    else:
        return ("🤖 **I'm here to help!** Here's what I can assist with:\n"
                "• 📦 Order tracking\n"
                "• 🛍️ Product recommendations\n"
                "• 🔄 Returns & refunds\n"
                "• 💳 Payment & shipping info\n"
                "• 👨‍💼 Talk to support agent\n\n"
                "Try asking: 'Where is my order?' or 'Suggest shoes under ₹2000'")


def get_chatbot_response(user_message: str, conversation_history: list = None, user_id: int = None) -> dict:
    """
    Main chatbot function - tries multiple sources.
    Priority: FAQ → Groq API → Gemini API → Smart Fallback
    """
    if not user_message or not user_message.strip():
        return {'response': '👋 Please type a message!', 'source': 'validation'}
    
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
