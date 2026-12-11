/**
 * ==============================================================================
 * Campus Thrift Marketplace - Master Client-Side API Helper & Integration Service
 * Connects all frontend components directly to the Flask REST backend endpoints.
 * Provides error handling, loading states, and transparent database synchronization.
 * ==============================================================================
 */

// Dynamically determine the backend URL
const API_BASE_URL = (window.location.port === '5000' || window.location.pathname.startsWith('/api'))
  ? '/api'
  : 'http://127.0.0.1:5000/api';

// Toast Notification Utility
function showToast(message, type = 'info') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Centralized College Configuration
const COLLEGE_CONFIG = {
  name: 'REVA University',
  domain: 'reva.edu.in',
  emailSuffix: '@reva.edu.in'
};

// Validates whether an email belongs to the official college domain
function isValidCollegeEmail(email) {
  if (!email || typeof email !== 'string') return false;
  const clean = email.trim().toLowerCase();
  return clean.endsWith(`@${COLLEGE_CONFIG.domain}`) && clean.length > (`@${COLLEGE_CONFIG.domain}`).length;
}

// Universal API request dispatcher
async function apiRequest(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const isFormData = options.body instanceof FormData;
  const defaultHeaders = {
    'Accept': 'application/json'
  };
  if (!isFormData) {
    defaultHeaders['Content-Type'] = 'application/json';
  }

  const config = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers
    },
    credentials: 'include' // Transmits session cookies
  };

  if (isFormData && config.headers['Content-Type']) {
    delete config.headers['Content-Type'];
  }

  try {
    const response = await fetch(url, config);
    const data = await response.json();
    return { ok: response.ok, status: response.status, data };
  } catch (error) {
    console.warn(`[DBMS API] Endpoint '${endpoint}' request failed:`, error);
    return { ok: false, error: 'Could not connect to Flask API server. Ensure python backend/app.py is running.' };
  }
}

// Format Currency
function formatCurrency(amount) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0
  }).format(amount);
}

// =============================================================================
// API DOMAIN MODULES
// =============================================================================

const AuthAPI = {
  async getConfig() {
    return await apiRequest('/auth/config');
  },

  async register(studentData) {
    return await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(studentData)
    });
  },

  async verifyEmail(token) {
    return await apiRequest('/auth/verify-email', {
      method: 'POST',
      body: JSON.stringify({ token })
    });
  },

  async login(email, password) {
    return await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
  },

  async logout() {
    return await apiRequest('/auth/logout', { method: 'POST' });
  },

  async getMe() {
    return await apiRequest('/auth/me');
  }
};

const ProductAPI = {
  async getCategories() {
    const res = await apiRequest('/products/categories');
    if (res.ok && res.data.success) return res.data.categories;
    return [];
  },

  async getProducts(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await apiRequest(`/products${query ? '?' + query : ''}`);
    if (res.ok && res.data.success) return res.data.products;
    return null;
  },

  async getProduct(productId) {
    const res = await apiRequest(`/products/${productId}`);
    if (res.ok && res.data.success) return res.data.product;
    return null;
  },

  async getMyListings() {
    const res = await apiRequest('/products/my-listings');
    if (res.ok && res.data.success) return res.data.products;
    return [];
  },

  async createProduct(payload) {
    const isFormData = (typeof FormData !== 'undefined') && (payload instanceof FormData);
    return await apiRequest('/products', {
      method: 'POST',
      body: isFormData ? payload : JSON.stringify(payload)
    });
  },

  async updateProduct(productId, payload) {
    const isFormData = (typeof FormData !== 'undefined') && (payload instanceof FormData);
    return await apiRequest(`/products/${productId}`, {
      method: 'PUT',
      body: isFormData ? payload : JSON.stringify(payload)
    });
  },

  async deleteProduct(productId) {
    return await apiRequest(`/products/${productId}`, { method: 'DELETE' });
  }
};

const CartAPI = {
  async getCart() {
    return await apiRequest('/cart');
  },

  async addToCart(productId) {
    return await apiRequest(`/cart/${productId}`, { method: 'POST' });
  },

  async removeFromCart(productId) {
    return await apiRequest(`/cart/${productId}`, { method: 'DELETE' });
  },

  async clearCart() {
    return await apiRequest('/cart/clear', { method: 'DELETE' });
  }
};

const OrderAPI = {
  async createOrder(productId, agreedPrice = null) {
    return await apiRequest('/orders', {
      method: 'POST',
      body: JSON.stringify({ product_id: productId, agreed_price: agreedPrice })
    });
  },

  async getOrders(role = 'all') {
    return await apiRequest(`/orders?role=${role}`);
  },

  async getOrder(orderId) {
    return await apiRequest(`/orders/${orderId}`);
  },

  async updateStatus(orderId, status) {
    return await apiRequest(`/orders/${orderId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status })
    });
  }
};

const ChatAPI = {
  async getConversations() {
    return await apiRequest('/chat/conversations');
  },

  async startConversation(productId) {
    return await apiRequest('/chat/conversations', {
      method: 'POST',
      body: JSON.stringify({ product_id: productId })
    });
  },

  async getMessages(convId) {
    return await apiRequest(`/chat/conversations/${convId}/messages`);
  },

  async sendMessage(convId, text) {
    return await apiRequest(`/chat/conversations/${convId}/messages`, {
      method: 'POST',
      body: JSON.stringify({ message_text: text })
    });
  }
};

const NegotiationAPI = {
  async makeOffer(productId, offeredPrice) {
    return await apiRequest('/negotiations', {
      method: 'POST',
      body: JSON.stringify({ product_id: productId, offered_price: offeredPrice })
    });
  },

  async getOffers() {
    return await apiRequest('/negotiations');
  },

  async respondOffer(negId, action, counterPrice = null) {
    return await apiRequest(`/negotiations/${negId}/respond`, {
      method: 'PUT',
      body: JSON.stringify({ action, counter_price: counterPrice })
    });
  }
};

const ContactAPI = {
  async requestContact(targetUserId, productId = null) {
    return await apiRequest('/contacts/request', {
      method: 'POST',
      body: JSON.stringify({ target_user_id: targetUserId, product_id: productId })
    });
  },

  async getRequests() {
    return await apiRequest('/contacts/requests');
  },

  async respondRequest(reqId, action) {
    return await apiRequest(`/contacts/requests/${reqId}`, {
      method: 'PUT',
      body: JSON.stringify({ action })
    });
  },

  async getSharedContact(targetUserId) {
    return await apiRequest(`/contacts/shared/${targetUserId}`);
  }
};

const WishlistAPI = {
  async getWishlist() {
    return await apiRequest('/wishlist');
  },

  async addToWishlist(productId) {
    return await apiRequest(`/wishlist/${productId}`, { method: 'POST' });
  },

  async removeFromWishlist(productId) {
    return await apiRequest(`/wishlist/${productId}`, { method: 'DELETE' });
  }
};

const PickupAPI = {
  async getLocations() {
    const res = await apiRequest('/pickups/locations');
    if (res.ok && res.data.success) return res.data.locations;
    return [];
  },

  async schedulePickup(orderId, locationId, scheduledTime, notes = '') {
    return await apiRequest('/pickups/schedule', {
      method: 'POST',
      body: JSON.stringify({
        order_id: orderId,
        location_id: locationId,
        scheduled_time: scheduledTime,
        notes: notes
      })
    });
  },

  async updateSchedule(scheduleId, status, newTime = null) {
    return await apiRequest(`/pickups/schedule/${scheduleId}`, {
      method: 'PUT',
      body: JSON.stringify({ status, scheduled_time: newTime })
    });
  },

  async getOrderPickup(orderId) {
    return await apiRequest(`/pickups/order/${orderId}`);
  }
};

const ReviewAPI = {
  async createReview(orderId, rating, comment = '') {
    return await apiRequest('/reviews', {
      method: 'POST',
      body: JSON.stringify({
        order_id: orderId,
        rating: rating,
        comment: comment
      })
    });
  },

  async getUserReviews(userId) {
    return await apiRequest(`/reviews/user/${userId}`);
  }
};

const NotificationAPI = {
  async getNotifications() {
    return await apiRequest('/notifications');
  },

  async markRead(notifId) {
    return await apiRequest(`/notifications/${notifId}/read`, { method: 'PUT' });
  },

  async markAllRead() {
    return await apiRequest('/notifications/read-all', { method: 'PUT' });
  }
};

const AdminAPI = {
  async getMetrics() {
    return await apiRequest('/admin/metrics');
  },

  async getUsers() {
    return await apiRequest('/admin/users');
  },

  async updateUserStatus(userId, status) {
    return await apiRequest(`/admin/users/${userId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status })
    });
  },

  async getProducts() {
    return await apiRequest('/admin/products');
  },

  async moderateProduct(productId, status) {
    return await apiRequest(`/admin/products/${productId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status })
    });
  },

  async addCategory(name, desc) {
    return await apiRequest('/admin/categories', {
      method: 'POST',
      body: JSON.stringify({ category_name: name, description: desc })
    });
  }
};
