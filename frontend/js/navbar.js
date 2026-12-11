/**
 * ==============================================================================
 * Campus Thrift Marketplace - Master Navbar Controller
 * Integrates dynamic session state, live badge counters, and mobile navigation.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  initNavbar();
  syncUserState();
});

function initNavbar() {
  const mobileToggle = document.querySelector('.mobile-toggle');
  const navLinks = document.querySelector('.nav-links');

  if (mobileToggle && navLinks) {
    mobileToggle.addEventListener('click', () => {
      navLinks.classList.toggle('active');
    });
  }
}

async function syncUserState() {
  const navActions = document.querySelector('.nav-actions');
  if (!navActions) return;

  // Check backend session
  const res = await AuthAPI.getMe();

  if (res.ok && res.data.success && res.data.user) {
    const user = res.data.user;
    localStorage.setItem('campus_user', JSON.stringify(user));

    // Render user profile & logout button
    const authButtons = navActions.querySelectorAll('a[href*="login.html"], a[href*="register.html"]');
    authButtons.forEach(btn => btn.remove());

    const userPill = document.createElement('div');
    userPill.className = 'flex items-center gap-2';
    userPill.innerHTML = `
      <a href="/pages/dashboard.html" class="btn btn-outline btn-sm">
        👤 ${user.full_name || user.email.split('@')[0]}
      </a>
      ${user.role_name === 'admin' ? '<a href="/pages/admin.html" class="badge" style="background:#fee2e2;color:#dc2626;">Admin</a>' : ''}
      <button onclick="handleLogout()" class="btn btn-outline btn-sm" title="Log Out">Logout</button>
    `;
    navActions.insertBefore(userPill, navActions.querySelector('.mobile-toggle'));

    // Sync live badge counters from MySQL
    syncBadges();
  } else {
    // Guest view: sync from localStorage if available
    updateLocalBadges();
  }
}

async function syncBadges() {
  // 1. Notifications count
  const notifRes = await NotificationAPI.getNotifications();
  if (notifRes.ok && notifRes.data.success) {
    const unread = notifRes.data.unread_count || 0;
    const notifBadge = document.querySelector('a[href*="notifications.html"] .badge-count');
    if (notifBadge) {
      notifBadge.textContent = unread;
      notifBadge.style.display = unread > 0 ? 'flex' : 'none';
    }
  }

  // 2. Cart count
  const cartRes = await CartAPI.getCart();
  if (cartRes.ok && cartRes.data.success) {
    const count = cartRes.data.count || 0;
    const cartBadge = document.getElementById('nav-cart-badge');
    if (cartBadge) {
      cartBadge.textContent = count;
      cartBadge.style.display = count > 0 ? 'flex' : 'none';
    }
  }

  // 3. Wishlist count
  const wishRes = await WishlistAPI.getWishlist();
  if (wishRes.ok && wishRes.data.success) {
    const count = wishRes.data.count || 0;
    const wishBadge = document.getElementById('nav-wishlist-badge');
    if (wishBadge) {
      wishBadge.textContent = count;
      wishBadge.style.display = count > 0 ? 'flex' : 'none';
    }
  }
}

function updateLocalBadges() {
  const cart = JSON.parse(localStorage.getItem('campus_cart') || '[]');
  const cartBadge = document.getElementById('nav-cart-badge');
  if (cartBadge) {
    cartBadge.textContent = cart.length;
    cartBadge.style.display = cart.length > 0 ? 'flex' : 'none';
  }

  const wishlist = JSON.parse(localStorage.getItem('campus_wishlist') || '[]');
  const wishBadge = document.getElementById('nav-wishlist-badge');
  if (wishBadge) {
    wishBadge.textContent = wishlist.length;
    wishBadge.style.display = wishlist.length > 0 ? 'flex' : 'none';
  }
}

async function handleLogout() {
  showToast('Logging out...', 'info');
  await AuthAPI.logout();
  localStorage.removeItem('campus_user');
  setTimeout(() => {
    window.location.href = '/index.html';
  }, 800);
}

// Global Cart & Wishlist Toggle Helpers
async function toggleCartItem(productId) {
  const res = await CartAPI.addToCart(productId);
  if (res.ok && res.data.success) {
    showToast(res.data.message || 'Product added to cart!', 'success');
  } else if (res.data && res.data.error) {
    showToast(res.data.error, 'info');
  } else {
    // Local fallback
    let cart = JSON.parse(localStorage.getItem('campus_cart') || '[]');
    if (!cart.includes(productId)) cart.push(productId);
    localStorage.setItem('campus_cart', JSON.stringify(cart));
    showToast('Product added to your cart!', 'success');
  }
  syncBadges();
}

async function toggleWishlistItem(btn, productId) {
  const res = await WishlistAPI.addToWishlist(productId);
  if (res.ok && res.data.success) {
    btn.classList.add('active');
    showToast('Saved to your wishlist!', 'success');
  } else {
    let wishlist = JSON.parse(localStorage.getItem('campus_wishlist') || '[]');
    if (!wishlist.includes(productId)) {
      wishlist.push(productId);
      btn.classList.add('active');
      showToast('Saved to your wishlist!', 'success');
    } else {
      wishlist = wishlist.filter(x => x !== productId);
      btn.classList.remove('active');
      showToast('Removed from wishlist.', 'info');
    }
    localStorage.setItem('campus_wishlist', JSON.stringify(wishlist));
  }
  syncBadges();
}
