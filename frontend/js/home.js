/**
 * ==============================================================================
 * Campus Thrift Marketplace - Master Homepage Controller
 * Loads real-time product listings and academic categories dynamically from MySQL.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  loadLiveCategories();
  loadLiveProducts();
  setupHeroSearch();
});

const DEFAULT_CATEGORY_ICONS = {
  1: "📚", 2: "⚡", 3: "🥼", 4: "📐", 5: "🪑", 6: "🚲", 7: "📁", 8: "🏸", 9: "💡", 10: "🎒", 11: "📦"
};

async function loadLiveCategories() {
  const container = document.getElementById('categories-grid');
  if (!container) return;

  const categories = await ProductAPI.getCategories();

  if (categories && categories.length > 0) {
    container.innerHTML = categories.slice(0, 12).map(cat => `
      <a href="pages/browse.html?category_id=${cat.category_id}" class="category-card">
        <div class="category-icon">${DEFAULT_CATEGORY_ICONS[cat.category_id] || "📦"}</div>
        <h4>${cat.category_name}</h4>
        <span>${cat.description || "Active category"}</span>
      </a>
    `).join('');

    // Also populate the hero search category dropdown
    const heroSelect = document.getElementById('hero-search-category');
    if (heroSelect) {
      heroSelect.innerHTML = '<option value="">All Categories</option>' +
        categories.map(cat => `<option value="${cat.category_id}">${cat.category_name}</option>`).join('');
    }
  } else {
    // Default fallback if categories not returned
    container.innerHTML = `
      <a href="pages/browse.html?category_id=1" class="category-card">
        <div class="category-icon">📚</div>
        <h4>Textbooks & Study Guides</h4>
        <span>48 items</span>
      </a>
      <a href="pages/browse.html?category_id=2" class="category-card">
        <div class="category-icon">⚡</div>
        <h4>Calculators & Electronics</h4>
        <span>32 items</span>
      </a>
      <a href="pages/browse.html?category_id=3" class="category-card">
        <div class="category-icon">🥼</div>
        <h4>Lab Coats & Aprons</h4>
        <span>19 items</span>
      </a>
      <a href="pages/browse.html?category_id=4" class="category-card">
        <div class="category-icon">📐</div>
        <h4>Engineering Graphics</h4>
        <span>24 items</span>
      </a>
    `;
  }
}

async function loadLiveProducts(categoryFilter = null) {
  const grid = document.getElementById('featured-products-grid');
  if (!grid) return;

  grid.innerHTML = `
    <div style="grid-column: 1 / -1; text-align: center; padding: 40px;">
      <p class="text-muted">Loading live campus listings from MySQL database...</p>
    </div>
  `;

  const params = {};
  if (categoryFilter) params.category_id = categoryFilter;

  const products = await ProductAPI.getProducts(params);

  if (products && products.length > 0) {
    renderProductCards(products);
  } else {
    // If database returned empty or offline
    grid.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 40px;">
        <h3>No active listings found</h3>
        <p class="text-muted">Be the first student to post an item on campus!</p>
        <a href="pages/sell.html" class="btn btn-primary" style="margin-top: 14px;">+ List an Item</a>
      </div>
    `;
  }
}

function renderProductCards(products) {
  const grid = document.getElementById('featured-products-grid');
  const wishlist = JSON.parse(localStorage.getItem('campus_wishlist') || '[]');

  grid.innerHTML = products.map(p => {
    const isSaved = wishlist.includes(p.product_id);
    const badgeClass = p.status === 'available' ? 'badge-available' : (p.status === 'reserved' ? 'badge-reserved' : 'badge-sold');
    const imageSrc = p.primary_image_url || 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=600&auto=format&fit=crop&q=80';

    return `
      <div class="product-card">
        <div class="card-media">
          <img src="${imageSrc}" alt="${p.title}" loading="lazy">
          <div class="card-badges">
            <span class="badge ${badgeClass}">${p.status}</span>
            <span class="badge badge-condition">${(p.item_condition || '').replace('_', ' ')}</span>
          </div>
          <button class="wishlist-btn ${isSaved ? 'active' : ''}" 
                  onclick="toggleWishlistItem(this, ${p.product_id})" 
                  title="Save to Wishlist">
            ♥
          </button>
        </div>
        <div class="card-body">
          <div class="card-category">${p.category_name || 'Campus Item'}</div>
          <a href="pages/product-detail.html?id=${p.product_id}" class="card-title">${p.title}</a>
          <div class="card-seller">
            <div class="seller-avatar">${(p.seller_name || 'S').charAt(0)}</div>
            <span>${p.seller_name || 'Student'} (${p.seller_dept || 'Dept'})</span>
          </div>
          <div class="card-price-row">
            <div class="card-price">${formatCurrency(p.price)}</div>
            <div class="flex gap-2">
              <a href="pages/product-detail.html?id=${p.product_id}" class="btn btn-outline btn-sm">View</a>
              <button onclick="toggleCartItem(${p.product_id})" class="btn btn-primary btn-sm">Add to Cart</button>
            </div>
          </div>
        </div>
      </div>
    `;
  }).join('');
}

function filterFeaturedTab(btn, categoryId) {
  document.querySelectorAll('.filter-tab-btn').forEach(b => {
    b.classList.remove('active', 'btn-primary');
    b.classList.add('btn-outline');
  });
  
  btn.classList.add('active', 'btn-primary');
  btn.classList.remove('btn-outline');
  
  loadLiveProducts(categoryId === 'all' ? null : categoryId);
}

function setupHeroSearch() {
  const form = document.getElementById('hero-search-form');
  if (!form) return;

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const query = document.getElementById('hero-search-query').value.trim();
    const categoryId = document.getElementById('hero-search-category').value;
    
    let url = 'pages/browse.html?';
    if (query) url += `q=${encodeURIComponent(query)}&`;
    if (categoryId) url += `category_id=${categoryId}`;
    
    window.location.href = url;
  });
}
