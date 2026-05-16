# 🧙 Wizard – AI Powered E-Commerce Platform
**Group:** Aarohan | **B.Tech CSE Minor Project**  
**Team:** Shivendu Raj · Vishesh Singh  
**College:** Gorakhpur, Uttar Pradesh
---
## 🚀 Project Overview
Wizard is a full-stack, AI-powered e-commerce platform featuring:
- 🤖 **AI Chatbot** (Groq/Gemini Free API + Fallback)
- 🗺️ **Live Order Tracking** (Leaflet.js + OpenStreetMap – FREE)
- 🔐 **Secure Authentication** (Password hashing, Sessions)
- 🛒 **Full Shopping Cart** with persistent storage
- 💳 **Multiple Payment Options** (COD, UPI, Card)
- 👨‍💼 **Admin Panel** for complete management
- 📱 **Fully Responsive** mobile-first design
---
## 📁 Project Structure
```
Wizard/
├── Frontend/               # HTML, CSS, JS pages
│   ├── index.html          # Main homepage
│   ├── login.html          # Login + Register
│   ├── shop.html           # All products
│   ├── cart.html           # Shopping cart
│   ├── checkout.html       # Checkout + Payment
│   ├── track.html          # Live order tracking (Leaflet map)
│   ├── orders.html         # Order history
│   ├── admin.html          # Admin panel
│   ├── men.html            # Men's collection
│   ├── women.html          # Women's collection
│   ├── electronics.html    # Electronics
│   ├── contact.html        # Support + FAQ
│   ├── about.html          # About team
│   ├── wizard-enhanced.css # Design system
│   └── wizard-main.js      # Frontend JavaScript
│
└── Backend/                # Flask Python backend
    ├── app.py              # Main Flask application
    ├── requirements.txt    # Python dependencies
    ├── .env                # Environment variables
    ├── database/
    │   ├── db.py           # DB connection + pooling
    │   └── schema.sql      # MySQL tables + sample data
    ├── routes/
    │   ├── auth_routes.py  # Register, Login, Logout
    │   ├── product_routes.py
    │   ├── cart_routes.py
    │   ├── order_routes.py
    │   └── chatbot_routes.py
    ├── chatbot/
    │   └── chatbot.py      # Groq + Gemini + FAQ + Fallback
    └── admin/
        └── admin_routes.py # Admin dashboard APIs
```
---
## ⚙️ Setup Instructions
### Step 1: Install Python Dependencies
```bash
cd Backend
pip install -r requirements.txt
```
### Step 2: Setup MySQL Database
1. Install MySQL on your system
2. Open MySQL Workbench or CLI
3. Run the schema:
```sql
source Backend/database/schema.sql
```
Or import via MySQL Workbench.
### Step 3: Configure Environment Variables
Edit `Backend/.env`:
```env
SECRET_KEY=wizard_secret_key_2024
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=wizard_ecommerce
# FREE AI Chatbot (get at console.groq.com)
GROQ_API_KEY=gsk_your_key_here
# Gmail SMTP (optional – for emails)
MAIL_USERNAME=your@gmail.com
MAIL_PASSWORD=your_app_password
```
### Step 4: Run the Backend
```bash
cd Backend
python app.py
```
Server starts at: **http://localhost:5000**
### Step 5: Open Frontend
Simply open `Frontend/index.html` in your browser, OR let Flask serve it at `http://localhost:5000`
---
## 🤖 AI Chatbot Setup (FREE)
### Option 1: Groq API (Recommended – Fastest)
1. Go to [console.groq.com](https://console.groq.com)
2. Create a free account
3. Generate API key
4. Add to `.env`: `GROQ_API_KEY=gsk_...`
### Option 2: Gemini API (Google – FREE)
1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Get free API key
3. Add to `.env`: `GEMINI_API_KEY=AIza...`
**Without any API key:** The chatbot uses smart predefined FAQ responses covering 30+ common questions!
---
## 🗺️ Order Tracking (FREE Maps)
- Uses **Leaflet.js** + **OpenStreetMap** — completely FREE, no API key needed
- Shows seller → dispatch hub → current hub → destination → customer address
- Animated timeline with live status updates
---
## 📊 Database Tables
| Table | Purpose |
|-------|---------|
| `users` | Registration, login, profiles |
| `products` | Product catalog with categories |
| `cart` | Shopping cart (persistent per user) |
| `orders` | Order management with tracking |
| `order_items` | Items within each order |
| `chatbot_logs` | AI conversation history |
| `support_tickets` | Customer support requests |
---
## 🆓 Free Deployment
### Frontend → Vercel
```bash
npm install -g vercel
cd Frontend
vercel --prod
```
### Backend → Render.com
1. Push code to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Set `Build Command`: `pip install -r requirements.txt`
5. Set `Start Command`: `python app.py`
6. Add environment variables
### Database → Railway (Free MySQL)
1. Go to [railway.app](https://railway.app)
2. New Project → MySQL
3. Copy connection string to `.env`
---
## 🔐 Security Features
- ✅ Password hashing (PBKDF2-SHA256 via Werkzeug)
- ✅ Session-based authentication
- ✅ SQL injection prevention (parameterized queries)
- ✅ CORS protection
- ✅ Input validation on all forms
---
## 💡 Future Scope
- 📧 Email notifications (Flask-Mail + Gmail SMTP)
- 📱 Progressive Web App (PWA)
- 🤖 Advanced AI recommendations
- 💬 Real-time chat with Socket.IO
- 📊 Sales analytics dashboard
- 🌐 Multi-language support
- 📦 Inventory management
---
## 👨‍💻 Team Aarohan
| Member | Role |
|--------|------|
| **Vishesh Singh** | Frontend Lead, UI/UX, AI Chatbot Integration |
| **Shivendu Raj** | Backend Lead, Database, API Development |
---
*Built with ❤️ using Python Flask, MySQL, Vanilla JS, Leaflet.js, and Free AI APIs*
