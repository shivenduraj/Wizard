/**
 * ============================================================
 * WIZARD E-Commerce - Main JavaScript
 * Features: Auth, Cart, Chatbot, Search, Toast, Tracking
 * ============================================================
 */

const API = 'http://localhost:5000/api';

/* ======================== TOAST NOTIFICATIONS ======================== */
function showToast(msg, type = 'success', duration = 3500) {
  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const container = document.getElementById('toast-container');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${icons[type]}</span><span>${msg}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideOutRight 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

/* ======================== NAVBAR ======================== */
// Sticky navbar effect
window.addEventListener('scroll', () => {
  const nav = document.getElementById('navbar');
  if (nav) nav.classList.toggle('scrolled', window.scrollY > 50);
});

// Hamburger menu
const hamburger = document.getElementById('hamburger');
const mobileMenu = document.getElementById('mobile-menu');
if (hamburger && mobileMenu) {
  hamburger.addEventListener('click', () => {
    mobileMenu.classList.toggle('open');
  });
  document.addEventListener('click', (e) => {
    if (!hamburger.contains(e.target) && !mobileMenu.contains(e.target))
      mobileMenu.classList.remove('open');
  });
}

/* ======================== AUTH ======================== */
async function checkAuthStatus() {
  try {
    const res = await fetch(`${API}/auth/check`, { credentials: 'include' });
    const data = await res.json();
    const authLink = document.getElementById('auth-link');
    const authLabel = document.getElementById('auth-label');
    const cartBadge = document.getElementById('cart-badge');
    if (data.logged_in) {
      if (authLabel) authLabel.textContent = data.user.name.split(' ')[0];
      if (authLink) authLink.href = 'profile.html';
      updateCartCount();
    } else {
      if (authLabel) authLabel.textContent = 'Login';
      if (authLink) authLink.href = 'login.html';
    }
  } catch (e) { /* offline mode */ }
}

async function updateCartCount() {
  try {
    const res = await fetch(`${API}/cart/count`, { credentials: 'include' });
    const data = await res.json();
    const badge = document.getElementById('cart-badge');
    if (badge) {
      if (data.count > 0) {
        badge.textContent = data.count;
        badge.style.display = 'flex';
      } else {
        badge.style.display = 'none';
      }
    }
  } catch (e) {}
}

/* ======================== CART (Static fallback) ======================== */
// localStorage cart for offline mode
function getLocalCart() {
  return JSON.parse(localStorage.getItem('wizard_cart') || '[]');
}
function saveLocalCart(cart) {
  localStorage.setItem('wizard_cart', JSON.stringify(cart));
  updateLocalCartBadge();
}
function updateLocalCartBadge() {
  const cart = getLocalCart();
  const count = cart.reduce((sum, i) => sum + i.qty, 0);
  const badge = document.getElementById('cart-badge');
  if (badge) {
    badge.textContent = count;
    badge.style.display = count > 0 ? 'flex' : 'none';
  }
}

async function addToCartStatic(id, name, price) {
  // Try API first
  try {
    const res = await fetch(`${API}/cart/add`, {
      method: 'POST', credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_id: id, quantity: 1 })
    });
    const data = await res.json();
    if (data.success) {
      showToast(`${name} added to cart! 🛒`, 'success');
      updateCartCount();
      return;
    } else if (res.status === 401) {
      // Not logged in - use localStorage
      addToLocalCart(id, name, price);
      return;
    }
  } catch (e) {
    // API offline - use localStorage
    addToLocalCart(id, name, price);
  }
}

function addToLocalCart(id, name, price) {
  const cart = getLocalCart();
  const existing = cart.find(i => i.id === id);
  if (existing) { existing.qty += 1; }
  else { cart.push({ id, name, price, qty: 1 }); }
  saveLocalCart(cart);
  showToast(`${name} added to cart! 🛒 (Login to sync)`, 'info');
}

function addToWishlist(id) {
  showToast('Added to wishlist! ❤️', 'success');
}

/* ======================== SEARCH ======================== */
let searchTimeout;
const searchInput = document.getElementById('search-input');
const searchResults = document.getElementById('search-results');

if (searchInput && searchResults) {
  searchInput.addEventListener('input', (e) => {
    clearTimeout(searchTimeout);
    const q = e.target.value.trim();
    if (q.length < 2) { searchResults.classList.remove('show'); return; }
    searchTimeout = setTimeout(() => performSearch(q), 300);
  });
  document.addEventListener('click', (e) => {
    if (!searchInput.contains(e.target) && !searchResults.contains(e.target))
      searchResults.classList.remove('show');
  });
  searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
      const q = searchInput.value.trim();
      if (q) window.location.href = `shop.html?search=${encodeURIComponent(q)}`;
    }
  });
}

async function performSearch(q) {
  try {
    const res = await fetch(`${API}/products/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    if (data.products && data.products.length > 0) {
      searchResults.innerHTML = data.products.map(p => `
        <div class="search-result-item" onclick="window.location='shop.html'">
          <img src="${p.image_url || 'images/placeholder.png'}" onerror="this.src='images/men.jpeg'" alt="${p.name}">
          <div>
            <div style="font-weight:600;font-size:14px">${p.name}</div>
            <div style="color:var(--primary);font-weight:700">₹${Number(p.price).toLocaleString('en-IN')}</div>
          </div>
        </div>`).join('');
      searchResults.classList.add('show');
    } else {
      searchResults.innerHTML = '<div class="search-result-item">No products found</div>';
      searchResults.classList.add('show');
    }
  } catch (e) {
    searchResults.classList.remove('show');
  }
}

/* ======================== AI CHATBOT ======================== */
let chatOpen = false;
let chatHistory = [];

function toggleChat() {
  const box = document.getElementById('chatbox');
  chatOpen = !chatOpen;
  if (chatOpen) { box.classList.add('open'); box.style.display = 'flex'; }
  else { box.classList.remove('open'); box.style.display = 'none'; }
}

function sendQuickMsg(msg) {
  const input = document.getElementById('chat-input');
  if (input) { input.value = msg; sendMessage(); }
}

async function sendMessage() {
  const input = document.getElementById('chat-input');
  const messagesDiv = document.getElementById('chat-messages');
  if (!input || !messagesDiv) return;

  const msg = input.value.trim();
  if (!msg) return;
  input.value = '';

  // Add user message
  messagesDiv.innerHTML += `
    <div class="user-msg">
      <div class="msg-content">${escapeHtml(msg)}</div>
      <div class="msg-avatar">👤</div>
    </div>`;
  messagesDiv.scrollTop = messagesDiv.scrollHeight;

  // Typing indicator
  const typingId = 'typing-' + Date.now();
  messagesDiv.innerHTML += `
    <div class="bot-msg" id="${typingId}">
      <div class="msg-avatar">🤖</div>
      <div class="typing-indicator"><span></span><span></span><span></span></div>
    </div>`;
  messagesDiv.scrollTop = messagesDiv.scrollHeight;

  chatHistory.push({ role: 'user', content: msg });

  try {
    const res = await fetch(`${API}/chatbot/chat`, {
      method: 'POST', credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: msg, history: chatHistory.slice(-10) })
    });
    const data = await res.json();
    const reply = data.response || 'Sorry, I could not process that.';
    chatHistory.push({ role: 'assistant', content: reply });

    document.getElementById(typingId)?.remove();
    messagesDiv.innerHTML += `
      <div class="bot-msg">
        <div class="msg-avatar">🤖</div>
        <div class="msg-content">${reply.replace(/\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')}</div>
      </div>`;
  } catch (e) {
    document.getElementById(typingId)?.remove();
    // Offline fallback
    const offline = getOfflineResponse(msg);
    messagesDiv.innerHTML += `
      <div class="bot-msg">
        <div class="msg-avatar">🤖</div>
        <div class="msg-content">${offline}</div>
      </div>`;
  }
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function clearChat() {
  const div = document.getElementById('chat-messages');
  if (div) div.innerHTML = `
    <div class="bot-msg">
      <div class="msg-avatar">🤖</div>
      <div class="msg-content">Chat cleared! 👋 How can I help you?</div>
    </div>`;
  chatHistory = [];
}

function getOfflineResponse(msg) {
  const m = msg.toLowerCase();
  if (m.includes('order') || m.includes('track')) return '📦 Go to <strong>My Orders</strong> page to track your order status!';
  if (m.includes('return') || m.includes('refund')) return '🔄 7-day easy returns! Refund in 5-7 business days.';
  if (m.includes('delivery') || m.includes('shipping')) return '🚚 FREE delivery above ₹499. Metro: 2-3 days, Others: 3-5 days.';
  if (m.includes('payment') || m.includes('pay')) return '💳 We accept COD, UPI (GPay, PhonePe), Cards & Net Banking!';
  if (m.includes('hello') || m.includes('hi')) return '👋 Hello! Welcome to Wizard! How can I help you today?';
  return '🤖 I\'m having trouble connecting. Please try again or contact us at <strong>+91 7348016634</strong>';
}

function escapeHtml(text) {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

/* ======================== SIMPLE ANIMATIONS ======================== */
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.style.opacity = '1';
      entry.target.style.transform = 'translateY(0)';
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('[data-aos]').forEach(el => {
  el.style.opacity = '0';
  el.style.transform = 'translateY(30px)';
  el.style.transition = `opacity 0.6s ease, transform 0.6s ease`;
  const delay = el.getAttribute('data-delay') || 0;
  el.style.transitionDelay = `${delay}ms`;
  observer.observe(el);
});

/* ======================== FLASH SALE COUNTDOWN ======================== */
function initFlashTimer() {
  const now = new Date();
  const end = new Date(now);
  end.setHours(23, 59, 59, 0);
  function tick() {
    const diff = Math.max(0, end - new Date());
    const h = String(Math.floor(diff / 3600000)).padStart(2, '0');
    const m = String(Math.floor((diff % 3600000) / 60000)).padStart(2, '0');
    const s = String(Math.floor((diff % 60000) / 1000)).padStart(2, '0');
    for (let i = 1; i <= 4; i++) {
      const eh = document.getElementById(`ft-h${i}`);
      const em = document.getElementById(`ft-m${i}`);
      const es = document.getElementById(`ft-s${i}`);
      if (eh) { eh.textContent = h; em.textContent = m; es.textContent = s; }
    }
  }
  tick();
  setInterval(tick, 1000);
}

/* ======================== INIT ======================== */
document.addEventListener('DOMContentLoaded', () => {
  checkAuthStatus();
  updateLocalCartBadge();
  loadFeaturedProducts();
  initFlashTimer();
});

async function loadFeaturedProducts() {
  try {
    const res = await fetch(`${API}/products/featured`);
    const data = await res.json();
    if (data.success && data.products.length > 0) {
      // API is live - could update product cards dynamically
      console.log('✅ API connected - Products loaded from backend');
    }
  } catch (e) {
    console.log('ℹ️ Running in static mode (Backend not connected)');
  }
}
