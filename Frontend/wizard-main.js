/**
 * ============================================================
 * WIZARD E-Commerce - Main JavaScript
 * Features: Auth, Cart, Chatbot, Search, Toast, Tracking
 * Enhanced: Dynamic Quantity Controls, Live Cart Updates
 * ============================================================
 */

// const API = 'http://localhost:5000/api';
const API = '/api';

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
  } catch (e) { }
}

/* ======================== CART (Enhanced with Quantity Controls) ======================== */
// localStorage cart for offline mode - now stores images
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

/**
 * Get the quantity of a product currently in the local cart
 */
function getLocalCartQty(id) {
  const cart = getLocalCart();
  const item = cart.find(i => i.id === id);
  return item ? item.qty : 0;
}

/**
 * Get the image URL for a product from the product card's img element
 */
function getProductImage(btnElement) {
  const card = btnElement.closest('.product-card');
  if (card) {
    const img = card.querySelector('img');
    if (img) return img.getAttribute('src');
  }
  return '';
}

/**
 * Enhanced Add to Cart - now shows inline quantity controls
 * @param {number} id - Product ID
 * @param {string} name - Product name
 * @param {number} price - Product price
 * @param {HTMLElement} btnElement - The button that was clicked
 */
async function addToCartStatic(id, name, price, btnElement) {
  // Get image from product card
  const imageUrl = btnElement ? getProductImage(btnElement) : '';

  // Try API first
  try {
    const res = await fetch(`${API}/cart/add`, {
      method: 'POST', credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_id: id, quantity: 1, image_url: imageUrl })
    });
    const data = await res.json();
    if (data.success) {
      showToast(`${name} added to cart! 🛒`, 'success');
      updateCartCount();
      // Show quantity controls
      if (btnElement) showQuantityControls(btnElement, id, name, price, 1, imageUrl);
      return;
    } else if (res.status === 401) {
      // Not logged in - use localStorage
      addToLocalCart(id, name, price, imageUrl);
      if (btnElement) showQuantityControls(btnElement, id, name, price, getLocalCartQty(id), imageUrl);
      return;
    }
  } catch (e) {
    // API offline - use localStorage
    addToLocalCart(id, name, price, imageUrl);
    if (btnElement) showQuantityControls(btnElement, id, name, price, getLocalCartQty(id), imageUrl);
  }
}

function addToLocalCart(id, name, price, imageUrl) {
  const cart = getLocalCart();
  const existing = cart.find(i => i.id === id);
  if (existing) {
    existing.qty += 1;
    if (imageUrl) existing.image = imageUrl;
  } else {
    cart.push({ id, name, price, qty: 1, image: imageUrl || '' });
  }
  saveLocalCart(cart);
  showToast(`${name} added to cart! 🛒 (Login to sync)`, 'info');
}

/**
 * Replace the Add to Cart button with quantity controls
 */
function showQuantityControls(btnElement, id, name, price, qty, imageUrl) {
  const wrapper = btnElement.closest('.wizard-cart-wrapper') || btnElement.parentNode;

  // Create quantity control container
  const qtyContainer = document.createElement('div');
  qtyContainer.className = 'wizard-qty-inline';
  qtyContainer.setAttribute('data-product-id', id);
  qtyContainer.innerHTML = `
    <button class="wizard-qty-btn wizard-qty-minus" onclick="updateProductQty(${id}, '${name.replace(/'/g, "\\'")}', ${price}, -1, this, '${(imageUrl || '').replace(/'/g, "\\'")}')">
      <i class="fas fa-minus"></i>
    </button>
    <span class="wizard-qty-value" id="qty-val-${id}">${qty}</span>
    <button class="wizard-qty-btn wizard-qty-plus" onclick="updateProductQty(${id}, '${name.replace(/'/g, "\\'")}', ${price}, 1, this, '${(imageUrl || '').replace(/'/g, "\\'")}')">
      <i class="fas fa-plus"></i>
    </button>
  `;

  // Animate transition
  btnElement.style.transform = 'scale(0.8)';
  btnElement.style.opacity = '0';

  setTimeout(() => {
    btnElement.replaceWith(qtyContainer);
    qtyContainer.style.animation = 'wizardQtyFadeIn 0.35s cubic-bezier(0.34, 1.56, 0.64, 1)';
  }, 150);
}

/**
 * Update product quantity from inline controls on product cards
 */
async function updateProductQty(id, name, price, delta, btnElement, imageUrl) {
  const cart = getLocalCart();
  const existing = cart.find(i => i.id === id);
  const currentQty = existing ? existing.qty : 0;
  const newQty = currentQty + delta;

  // Animate the qty value
  const qtyVal = document.getElementById(`qty-val-${id}`);
  if (qtyVal) {
    qtyVal.classList.add('wizard-qty-bounce');
    setTimeout(() => qtyVal.classList.remove('wizard-qty-bounce'), 300);
  }

  if (newQty <= 0) {
    // Remove from cart & restore Add to Cart button
    const idx = cart.findIndex(i => i.id === id);
    if (idx >= 0) cart.splice(idx, 1);
    saveLocalCart(cart);

    // Try API removal
    try {
      await fetch(`${API}/cart/update_by_product`, {
        method: 'PUT', credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: id, quantity: 0 })
      });
      updateCartCount();
    } catch (e) { }

    // Restore the Add to Cart button
    const qtyContainer = btnElement.closest('.wizard-qty-inline');
    if (qtyContainer) {
      restoreAddToCartButton(qtyContainer, id, name, price);
    }
    showToast(`${name} removed from cart`, 'info');
    return;
  }

  // Update local cart
  if (existing) {
    existing.qty = newQty;
    if (imageUrl) existing.image = imageUrl;
  } else {
    cart.push({ id, name, price, qty: newQty, image: imageUrl || '' });
  }
  saveLocalCart(cart);

  // Update display
  if (qtyVal) qtyVal.textContent = newQty;

  // Try API update
  try {
    await fetch(`${API}/cart/update_by_product`, {
      method: 'PUT', credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_id: id, quantity: newQty })
    });
    updateCartCount();
  } catch (e) { }
}

/**
 * Restore the "Add to Cart" button when quantity reaches 0
 */
function restoreAddToCartButton(qtyContainer, id, name, price) {
  const newBtn = document.createElement('button');
  newBtn.className = 'add-cart-btn';
  newBtn.innerHTML = `<i class="fas fa-cart-plus"></i> Add to Cart`;
  newBtn.onclick = function () { addToCartStatic(id, name, price, this); };

  qtyContainer.style.transform = 'scale(0.8)';
  qtyContainer.style.opacity = '0';

  setTimeout(() => {
    qtyContainer.replaceWith(newBtn);
    newBtn.style.animation = 'wizardQtyFadeIn 0.35s cubic-bezier(0.34, 1.56, 0.64, 1)';
  }, 150);
}

/**
 * Initialize quantity controls for products already in cart on page load
 */
function initProductCardQuantities() {
  const cart = getLocalCart();
  if (cart.length === 0) return;

  document.querySelectorAll('.add-cart-btn').forEach(btn => {
    // Extract product ID from onclick attribute
    const onclickAttr = btn.getAttribute('onclick');
    if (!onclickAttr) return;

    const match = onclickAttr.match(/addToCartStatic\((\d+),\s*[`']([^`']+)[`'],\s*(\d+)/);
    if (!match) return;

    const [, idStr, name, priceStr] = match;
    const id = parseInt(idStr);
    const price = parseInt(priceStr);

    const cartItem = cart.find(i => i.id === id);
    if (cartItem && cartItem.qty > 0) {
      const imageUrl = cartItem.image || getProductImage(btn);
      showQuantityControls(btn, id, name, price, cartItem.qty, imageUrl);
    }
  });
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
        <div class="msg-content">${formatBotMessage(reply)}</div>
      </div>`;
  } catch (e) {
    document.getElementById(typingId)?.remove();
    // Offline fallback
    const offline = getOfflineResponse(msg);
    messagesDiv.innerHTML += `
      <div class="bot-msg">
        <div class="msg-avatar">🤖</div>
        <div class="msg-content">${formatBotMessage(offline)}</div>
      </div>`;
  }
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

/**
 * Format bot message: convert markdown bold, bullets, and newlines to HTML
 */
function formatBotMessage(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br>');
}

function clearChat() {
  const div = document.getElementById('chat-messages');
  if (div) div.innerHTML = `
    <div class="bot-msg">
      <div class="msg-avatar">🤖</div>
      <div class="msg-content">Chat cleared! 👋 I'm <strong>Wizzy</strong>, your personal shopping assistant. What can I help you with?</div>
    </div>`;
  chatHistory = [];
}

function getOfflineResponse(msg) {
  const m = msg.toLowerCase();
  if (m.includes('order') || m.includes('track'))
    return '📦 Head to <strong>My Orders</strong> or the <strong>Track Order</strong> page to see real-time updates! Drop your Order ID here if you need help 🚚';
  if (m.includes('return') || m.includes('refund'))
    return '🔄 <strong>7-day easy returns!</strong> Items must be unused with tags. Refund in 5-7 business days. Go to My Orders → Return/Exchange ✨';
  if (m.includes('delivery') || m.includes('shipping'))
    return '🚚 <strong>FREE delivery</strong> above ₹499! Metro: 2-3 days, Others: 3-5 days. Express delivery available for ₹99 extra ⚡';
  if (m.includes('payment') || m.includes('pay') || m.includes('cod'))
    return '💳 We accept <strong>COD, UPI</strong> (GPay, PhonePe, Paytm), <strong>Cards & Net Banking</strong>. All payments are 100% secure! 🔒';
  if (m.includes('shoe') || m.includes('sneaker'))
    return '👟 <strong>Hot Shoe Picks:</strong><br>• Running Sports Shoes — ₹1,999 ⭐4.6<br>• Casual White Sneakers — ₹1,799<br>• Leather Brown Boots — ₹2,999<br><br>White sneakers go with everything! 🔥';
  if (m.includes('suggest') || m.includes('recommend') || m.includes('best'))
    return '🛍️ <strong>Top Picks:</strong><br>• Rosewood T-Shirt — ₹2,499 🔥<br>• Smart Watch Pro — ₹2,499 ⭐4.6<br>• Running Shoes — ₹1,999<br><br>Tell me your <strong>budget</strong> and <strong>style</strong> for personalized picks! 🎯';
  if (m.includes('size') || m.includes('fit'))
    return '📏 <strong>Fit Guide:</strong><br>• Slim Fit — modern, body-hugging<br>• Regular — everyday comfort<br>• Oversized — streetwear vibes<br><br>When in doubt, <strong>size up!</strong> Free exchange if it doesn\'t fit 🔄';
  if (m.includes('outfit') || m.includes('style') || m.includes('wear'))
    return '🎨 <strong>Outfit Inspo:</strong><br>• Casual: T-Shirt + White Sneakers + Cap<br>• Street: Rosewood Tee + Running Shoes + Shades<br>• Ethnic: Anarkali Kurti + Jhumka + Clutch<br><br>Tell me the occasion! 🎯';
  if (m.includes('hello') || m.includes('hi') || m.includes('hey'))
    return '👋 <strong>Hey! Welcome to Wizard!</strong> I\'m Wizzy — your style advisor, deal finder, and shopping bestie! 🛍️✨<br><br>What can I help you with today?';
  if (m.includes('thank'))
    return '😊 <strong>Anytime!</strong> Happy shopping at Wizard! Need anything else? I\'m always here! 🧙✨';
  return '🧙 Hey! I\'m <strong>Wizzy</strong>, your personal shopping assistant!<br><br>Try asking me:<br>• <em>"Best shoes under ₹2000"</em><br>• <em>"Suggest an outfit"</em><br>• <em>"Track my order"</em><br>• <em>"What size should I get?"</em><br><br>Or contact us: <strong>+91 7348016634</strong>';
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
  // Initialize quantity controls for items already in cart
  setTimeout(() => initProductCardQuantities(), 300);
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
