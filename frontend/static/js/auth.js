/**
 * Car Factory - Authentication Module
 * Handles JWT tokens, login/logout, user state
 */

const CF_API = '/api/v1';

const Auth = {
  getToken() { return localStorage.getItem('cf_access_token'); },
  getRefresh() { return localStorage.getItem('cf_refresh_token'); },
  getUser() {
    try { return JSON.parse(localStorage.getItem('cf_user') || 'null'); } catch { return null; }
  },
  isAuthenticated() { return !!this.getToken(); },
  isAdmin() { const u = this.getUser(); return u && u.role === 'admin'; },
  isEmployee() { const u = this.getUser(); return u && (u.role === 'employee' || u.role === 'admin'); },

  save(tokens, user) {
    localStorage.setItem('cf_access_token', tokens.access);
    localStorage.setItem('cf_refresh_token', tokens.refresh);
    localStorage.setItem('cf_user', JSON.stringify(user));
  },

  clear() {
    localStorage.removeItem('cf_access_token');
    localStorage.removeItem('cf_refresh_token');
    localStorage.removeItem('cf_user');
  },

  async refreshToken() {
    const refresh = this.getRefresh();
    if (!refresh) return false;
    try {
      const res = await fetch(`${CF_API}/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh })
      });
      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('cf_access_token', data.access);
        return true;
      }
    } catch {}
    return false;
  },

  async logout() {
    const refresh = this.getRefresh();
    try {
      await API.post('/auth/logout/', { refresh });
    } catch {}
    this.clear();
    window.location.href = '/connexion/';
  },

  updateNavbar() {
    const user = this.getUser();
    const authButtons = document.getElementById('authButtons');
    const userMenu = document.getElementById('userMenu');
    const navNotifications = document.getElementById('navNotifications');
    const adminLink = document.getElementById('adminLink');
    const employeeLink = document.getElementById('employeeLink');
    const adminFab = document.getElementById('adminFab');

    // L'UI client (panier, favoris, achat...) est masquée pour le personnel.
    // La classe sur <body> couvre aussi le contenu chargé dynamiquement (cartes, etc.) via CSS.
    const isStaff = !!user && (user.role === 'admin' || user.role === 'employee');
    document.body.classList.toggle('cf-staff-mode', isStaff);
    document.querySelectorAll('.cf-client-only').forEach(el => el.classList.toggle('d-none', isStaff));

    if (user) {
      if (authButtons) authButtons.classList.add('d-none');
      if (userMenu) {
        userMenu.classList.remove('d-none');
        const nameEl = document.getElementById('userDisplayName');
        if (nameEl) nameEl.textContent = user.first_name || user.username || 'Mon compte';
      }
      if (navNotifications) navNotifications.classList.remove('d-none');
      // Lien "Espace Employé" pour les employés (et les admins qui veulent l'atelier)
      if (employeeLink && (user.role === 'employee' || user.role === 'admin')) {
        employeeLink.classList.remove('d-none');
      }
      if (this.isAdmin()) {
        if (adminLink) adminLink.classList.remove('d-none');
        // Show FAB only on public pages (not inside the dashboard itself)
        if (adminFab && !window.location.pathname.startsWith('/dashboard')) {
          adminFab.classList.remove('d-none');
        }
      }
    } else {
      if (authButtons) authButtons.classList.remove('d-none');
      if (userMenu) userMenu.classList.add('d-none');
      if (navNotifications) navNotifications.classList.add('d-none');
      if (adminFab) adminFab.classList.add('d-none');
    }
  }
};

/** Centralized API helper with auto token refresh */
const API = {
  async request(method, url, data = null, isFormData = false) {
    const fullUrl = url.startsWith('http') ? url : `${CF_API}${url}`;
    const headers = {};
    const token = Auth.getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;

    if (!isFormData) headers['Content-Type'] = 'application/json';

    // CSRF for state-mutating requests
    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method.toUpperCase())) {
      const csrfMeta = document.querySelector('meta[name="csrf-token"]');
      if (csrfMeta) headers['X-CSRFToken'] = csrfMeta.content;
    }

    const config = { method, headers };
    if (data) config.body = isFormData ? data : JSON.stringify(data);

    let res = await fetch(fullUrl, config);

    // Auto-refresh on 401
    if (res.status === 401 && Auth.getRefresh()) {
      const refreshed = await Auth.refreshToken();
      if (refreshed) {
        headers['Authorization'] = `Bearer ${Auth.getToken()}`;
        res = await fetch(fullUrl, { ...config, headers });
      } else {
        Auth.clear();
        window.location.href = '/connexion/';
        return;
      }
    }

    if (res.status === 204) return null;
    const json = await res.json().catch(() => ({}));
    if (!res.ok) throw { status: res.status, data: json };
    return json;
  },

  get(url, params = {}) {
    // Ignore les paramètres vides (sinon URLSearchParams envoie "key=undefined")
    const clean = {};
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null && v !== '') clean[k] = v;
    }
    const qs = new URLSearchParams(clean).toString();
    return this.request('GET', qs ? `${url}?${qs}` : url);
  },
  post(url, data) { return this.request('POST', url, data); },
  put(url, data) { return this.request('PUT', url, data); },
  patch(url, data) { return this.request('PATCH', url, data); },
  delete(url) { return this.request('DELETE', url); },
  upload(url, formData) { return this.request('POST', url, formData, true); },
  uploadPatch(url, formData) { return this.request('PATCH', url, formData, true); },
};

/** Toast notification system */
const Toast = {
  show(message, type = 'success', duration = 4000) {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    const id = `toast-${Date.now()}`;
    const icons = { success: 'check-circle-fill', danger: 'x-circle-fill', warning: 'exclamation-triangle-fill', info: 'info-circle-fill' };
    const toast = document.createElement('div');
    toast.id = id;
    toast.className = `toast show align-items-center text-white bg-${type} border-0 mb-2`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
      <div class="d-flex">
        <div class="toast-body d-flex align-items-center gap-2">
          <i class="bi bi-${icons[type] || 'info-circle-fill'}"></i>
          ${message}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="document.getElementById('${id}').remove()"></button>
      </div>`;
    container.appendChild(toast);
    setTimeout(() => { const el = document.getElementById(id); if (el) el.remove(); }, duration);
  },
  success(msg) { this.show(msg, 'success'); },
  error(msg) { this.show(msg, 'danger'); },
  warning(msg) { this.show(msg, 'warning'); },
  info(msg) { this.show(msg, 'info'); },
};

/** Cart management */
const Cart = {
  async addItem(itemType, itemId, quantity = 1) {
    if (!Auth.isAuthenticated()) {
      window.location.href = '/connexion/?next=' + window.location.pathname;
      return;
    }
    try {
      await API.post('/orders/cart/', { item_type: itemType, item_id: itemId, quantity });
      Toast.success('Article ajouté au panier !');
      this.updateCount();
    } catch (e) {
      Toast.error('Erreur lors de l\'ajout au panier.');
    }
  },

  async updateCount() {
    if (!Auth.isAuthenticated()) return;
    try {
      const cart = await API.get('/orders/cart/');
      const count = cart.items_count || 0;
      document.querySelectorAll('.cart-count').forEach(el => {
        el.textContent = count;
        if (count > 0) el.classList.remove('d-none');
        else el.classList.add('d-none');
      });
    } catch {}
  }
};

/** Favorites */
const Favorites = {
  async toggle(carId, btn) {
    if (!Auth.isAuthenticated()) {
      window.location.href = '/connexion/';
      return;
    }
    try {
      const res = await API.post(`/cars/${carId}/favorite/`);
      btn.classList.toggle('active', res.favorited);
      const icon = btn.querySelector('i');
      if (icon) {
        icon.className = res.favorited ? 'bi bi-heart-fill text-danger' : 'bi bi-heart';
      }
      Toast.success(res.message);
    } catch {
      Toast.error('Erreur.');
    }
  }
};

/** Notifications (WebSocket) */
const Notifications = {
  ws: null,
  connect() {
    if (!Auth.isAuthenticated()) return;
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    this.ws = new WebSocket(`${protocol}://${window.location.host}/ws/notifications/`);
    this.ws.onmessage = (e) => {
      const data = JSON.parse(e.data);
      if (data.type === 'unread_count') this.updateBadge(data.count);
      if (data.type === 'notification') {
        this.updateBadge(data.count);
        Toast.info(`<strong>${data.title}</strong><br>${data.message}`);
        this.loadNotifications();
      }
    };
    this.ws.onclose = () => { setTimeout(() => this.connect(), 3000); };
  },

  updateBadge(count) {
    document.querySelectorAll('.notif-count').forEach(el => {
      el.textContent = count;
      if (count > 0) el.classList.remove('d-none');
      else el.classList.add('d-none');
    });
  },

  async loadNotifications() {
    if (!Auth.isAuthenticated()) return;
    try {
      const data = await API.get('/notifications/', { unread: 'true' });
      const list = document.getElementById('notifList');
      if (!list) return;
      if (!data.results?.length) {
        list.innerHTML = '<p class="text-center text-muted p-3 small">Aucune notification</p>';
        return;
      }
      list.innerHTML = data.results.slice(0, 5).map(n => `
        <div class="notif-item ${n.is_read ? '' : 'unread'}" onclick="Notifications.markRead(${n.id}, this, '${n.link}')">
          <div class="notif-title">${n.title}</div>
          <div class="notif-msg">${n.message}</div>
          <div class="notif-time text-muted small">${new Date(n.created_at).toLocaleString('fr-TN')}</div>
        </div>
      `).join('');
    } catch {}
  },

  async markRead(id, el, link) {
    try { await API.post(`/notifications/${id}/read/`); } catch {}
    if (el) el.classList.remove('unread');
    if (link) window.location.href = link;
  },

  async markAllRead() {
    try {
      await API.post('/notifications/mark-read/');
      this.updateBadge(0);
      document.querySelectorAll('.notif-item').forEach(el => el.classList.remove('unread'));
      Toast.success('Toutes les notifications sont lues.');
    } catch {}
  }
};

// ── INIT ──
document.addEventListener('DOMContentLoaded', () => {
  Auth.updateNavbar();
  Cart.updateCount();

  // Logout button
  const logoutBtn = document.getElementById('logoutBtn');
  if (logoutBtn) logoutBtn.addEventListener('click', (e) => { e.preventDefault(); Auth.logout(); });

  // Navbar scroll effect
  const navbar = document.getElementById('mainNavbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 50);
    });
  }

  // Mark all read
  document.querySelectorAll('.mark-all-read').forEach(btn => {
    btn.addEventListener('click', (e) => { e.preventDefault(); Notifications.markAllRead(); });
  });

  // Notifications
  if (Auth.isAuthenticated()) {
    Notifications.connect();
    Notifications.loadNotifications();
  }

  // Favor buttons
  document.querySelectorAll('[data-fav-car]').forEach(btn => {
    btn.addEventListener('click', () => Favorites.toggle(btn.dataset.favCar, btn));
  });

  // Hide page loader
  const loader = document.querySelector('.page-loader');
  if (loader) setTimeout(() => loader.classList.add('hidden'), 300);
});
