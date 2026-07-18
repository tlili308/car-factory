/**
 * Car Factory - Main JS
 * Page-specific logic, car catalog, search, filters
 */

// ── CARS CATALOG ──
const CatalogPage = {
  page: 1,
  // Le catalogue /voitures/ est la vitrine de VENTE : on n'affiche
  // que les véhicules marqués "en vente" (is_for_sale=true).
  filters: { is_for_sale: 'true' },
  loading: false,

  init() {
    this.bindFilters();
    this.bindSearch();
    this.loadCars();
    this.bindPriceRange();
  },

  bindSearch() {
    const searchInput = document.getElementById('carSearch');
    if (!searchInput) return;
    let timer;
    searchInput.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        this.filters.search = searchInput.value;
        this.page = 1;
        this.loadCars();
      }, 400);
    });
  },

  bindFilters() {
    document.querySelectorAll('[data-filter]').forEach(el => {
      el.addEventListener('change', () => {
        const key = el.dataset.filter;
        if (el.type === 'checkbox') {
          if (key === 'is_for_rent') {
            // "Location uniquement" : bascule entre le catalogue de VENTE et la LOCATION
            if (el.checked) { delete this.filters.is_for_sale; this.filters.is_for_rent = 'true'; }
            else { delete this.filters.is_for_rent; this.filters.is_for_sale = 'true'; }
          } else if (el.checked) {
            this.filters[key] = el.value || 'true';
          } else {
            delete this.filters[key];
          }
        } else if (el.value) {
          this.filters[key] = el.value;
        } else {
          delete this.filters[key];
        }
        this.page = 1;
        this.loadCars();
      });
    });
    document.querySelectorAll('[data-sort]').forEach(el => {
      el.addEventListener('click', (e) => {
        e.preventDefault();
        this.filters.ordering = el.dataset.sort;
        document.querySelectorAll('[data-sort]').forEach(s => s.classList.remove('active'));
        el.classList.add('active');
        this.loadCars();
      });
    });
  },

  bindPriceRange() {
    const minEl = document.getElementById('priceMin');
    const maxEl = document.getElementById('priceMax');
    if (!minEl || !maxEl) return;
    const update = () => {
      this.filters.price_min = minEl.value || undefined;
      this.filters.price_max = maxEl.value || undefined;
      const display = document.getElementById('priceDisplay');
      if (display) display.textContent = `${Number(minEl.value || 0).toLocaleString()}TND – ${Number(maxEl.value || 999999).toLocaleString()}TND`;
      this.page = 1;
      this.loadCars();
    };
    let timer;
    [minEl, maxEl].forEach(el => el.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(update, 500); }));
  },

  async loadCars() {
    if (this.loading) return;
    this.loading = true;
    const grid = document.getElementById('carGrid');
    const skeleton = document.getElementById('carSkeleton');
    if (skeleton) skeleton.classList.remove('d-none');
    if (grid) grid.style.opacity = '0.5';

    try {
      const params = { ...this.filters, page: this.page, page_size: 12 };
      const data = await API.get('/cars/', params);
      this.renderCars(data);
    } catch {
      Toast.error('Erreur lors du chargement des voitures.');
    } finally {
      this.loading = false;
      if (skeleton) skeleton.classList.add('d-none');
      if (grid) grid.style.opacity = '1';
    }
  },

  renderCars(data) {
    const grid = document.getElementById('carGrid');
    const countEl = document.getElementById('carsCount');
    if (!grid) return;
    if (countEl) countEl.textContent = data.count;

    if (!data.results?.length) {
      grid.innerHTML = `
        <div class="col-12 text-center py-5">
          <i class="bi bi-car-front display-1 text-muted"></i>
          <p class="text-muted mt-3">Aucune voiture ne correspond à vos critères.</p>
          <button class="btn btn-outline-primary" onclick="CatalogPage.resetFilters()">Réinitialiser les filtres</button>
        </div>`;
      return;
    }

    grid.innerHTML = data.results.map(car => this.carCardHTML(car)).join('');
    this.renderPagination(data);
    // Re-bind favorite buttons
    grid.querySelectorAll('[data-fav-car]').forEach(btn => {
      btn.addEventListener('click', () => Favorites.toggle(btn.dataset.favCar, btn));
    });
  },

  carCardHTML(car) {
    const img = car.main_image?.image || '/static/images/car-placeholder.jpg';
    const stars = '★'.repeat(Math.round(car.average_rating || 0)) + '☆'.repeat(5 - Math.round(car.average_rating || 0));
    const fuelIcons = { gasoline: 'fuel-pump', diesel: 'fuel-pump', electric: 'lightning-charge', hybrid: 'recycle', lpg: 'droplet' };
    const fuelIcon = fuelIcons[car.fuel_type] || 'fuel-pump';
    const isFav = car.is_favorited;

    return `
      <div class="col-xl-4 col-md-6">
        <div class="car-card">
          <div class="car-card-img">
            <img src="${img}" alt="${car.brand_name} ${car.model_name}" loading="lazy" onerror="this.src='/static/images/car-placeholder.jpg'">
            <div class="car-card-badge">
              ${car.is_featured ? '<span class="cf-badge cf-badge-featured"><i class="bi bi-star-fill me-1"></i>Vedette</span>' : ''}
              ${car.is_for_rent ? '<span class="cf-badge cf-badge-rent"><i class="bi bi-key me-1"></i>Location</span>' : ''}
            </div>
            <button class="car-card-fav ${isFav ? 'active' : ''}" data-fav-car="${car.id}" title="${isFav ? 'Retirer des favoris' : 'Ajouter aux favoris'}">
              <i class="bi ${isFav ? 'bi-heart-fill text-danger' : 'bi-heart'}"></i>
            </button>
          </div>
          <div class="car-card-body">
            <div class="car-brand">${car.brand_name}</div>
            <h3 class="car-name">${car.model_name} ${car.year}</h3>
            <div class="car-specs">
              <span class="car-spec"><i class="bi bi-${fuelIcon}"></i>${this.fuelLabel(car.fuel_type)}</span>
              <span class="car-spec"><i class="bi bi-gear"></i>${car.transmission === 'automatic' ? 'Auto' : 'Manuelle'}</span>
              <span class="car-spec"><i class="bi bi-speedometer2"></i>${(car.mileage || 0).toLocaleString()} km</span>
              ${car.power_hp ? `<span class="car-spec"><i class="bi bi-lightning"></i>${car.power_hp} CV</span>` : ''}
            </div>
            <div class="d-flex justify-content-between align-items-end">
              <div>
                <div class="car-price">
                  ${Number(car.price).toLocaleString('fr-TN')} TND
                  <span class="car-price-label">TTC</span>
                </div>
                ${car.is_for_rent && car.rental_price_per_day ? `<div class="car-rental-price"><i class="bi bi-calendar3 me-1"></i>${Number(car.rental_price_per_day).toLocaleString()}TND/jour</div>` : ''}
                <div class="star-rating mt-1">${stars} <small class="text-muted">(${car.average_rating?.toFixed(1) || '–'})</small></div>
              </div>
              <a href="/voitures/${car.slug}/" class="btn btn-warning btn-sm px-3">
                Voir <i class="bi bi-arrow-right ms-1"></i>
              </a>
            </div>
          </div>
        </div>
      </div>`;
  },

  fuelLabel(type) {
    const map = { gasoline: 'Essence', diesel: 'Diesel', electric: 'Électrique', hybrid: 'Hybride', lpg: 'GPL', hydrogen: 'H2' };
    return map[type] || type;
  },

  renderPagination(data) {
    const pag = document.getElementById('carPagination');
    if (!pag) return;
    const totalPages = Math.ceil(data.count / 12);
    if (totalPages <= 1) { pag.innerHTML = ''; return; }
    let html = '<nav><ul class="pagination justify-content-center">';
    html += `<li class="page-item ${this.page === 1 ? 'disabled' : ''}">
      <button class="page-link" onclick="CatalogPage.goPage(${this.page - 1})"><i class="bi bi-chevron-left"></i></button></li>`;
    for (let p = Math.max(1, this.page - 2); p <= Math.min(totalPages, this.page + 2); p++) {
      html += `<li class="page-item ${p === this.page ? 'active' : ''}">
        <button class="page-link" onclick="CatalogPage.goPage(${p})">${p}</button></li>`;
    }
    html += `<li class="page-item ${this.page === totalPages ? 'disabled' : ''}">
      <button class="page-link" onclick="CatalogPage.goPage(${this.page + 1})"><i class="bi bi-chevron-right"></i></button></li>`;
    html += '</ul></nav>';
    pag.innerHTML = html;
  },

  goPage(p) {
    this.page = p;
    this.loadCars();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  },

  resetFilters() {
    // On conserve le filtre "en vente" qui définit ce catalogue
    this.filters = { is_for_sale: 'true' };
    this.page = 1;
    document.querySelectorAll('[data-filter]').forEach(el => {
      if (el.type === 'checkbox') el.checked = false; else el.value = '';
    });
    this.loadCars();
  }
};

// ── RENTAL CALENDAR ──
const RentalCalendar = {
  startDate: null,
  endDate: null,
  blocked: [],
  carId: null,
  pricePerDay: 0,

  async init(carId, pricePerDay) {
    this.carId = carId;
    this.pricePerDay = pricePerDay;
    await this.loadBlockedDates();
    this.render();
  },

  async loadBlockedDates() {
    try {
      const data = await API.get(`/rentals/calendar/${this.carId}/`);
      this.blocked = data;
    } catch {}
  },

  isBlocked(date) {
    return this.blocked.some(b => {
      const start = new Date(b.start_date);
      const end = new Date(b.end_date);
      return date >= start && date < end;
    });
  },

  async reserve() {
    if (!this.startDate || !this.endDate) { Toast.warning('Sélectionnez les dates.'); return; }
    if (!Auth.isAuthenticated()) { window.location.href = '/connexion/'; return; }
    try {
      const data = await API.post('/rentals/', {
        car: this.carId,
        start_date: this.startDate.toISOString().split('T')[0],
        end_date: this.endDate.toISOString().split('T')[0],
      });
      Toast.success('Réservation effectuée !');
      window.location.href = `/mes-locations/${data.id}/`;
    } catch (e) {
      Toast.error(e.data?.non_field_errors?.[0] || 'Erreur lors de la réservation.');
    }
  },

  updatePrice() {
    if (!this.startDate || !this.endDate) return;
    const days = Math.ceil((this.endDate - this.startDate) / (1000 * 60 * 60 * 24));
    const total = days * this.pricePerDay;
    const el = document.getElementById('rentalTotal');
    if (el) el.textContent = `${days} jours × ${this.pricePerDay}TND = ${total.toLocaleString()}TND`;
  }
};

// ── DASHBOARD CHARTS ──
const DashboardCharts = {
  init() {
    this.loadStats();
  },

  async loadStats() {
    try {
      const [orderStats, carStats, paymentStats] = await Promise.all([
        API.get('/orders/stats/'),
        API.get('/cars/stats/'),
        API.get('/payments/stats/'),
      ]);
      this.renderRevenueChart(paymentStats);
      this.renderCarStatusChart(carStats);
      this.updateStatCards(orderStats, carStats, paymentStats);
    } catch (e) {
      console.warn('Dashboard stats error:', e);
    }
  },

  renderRevenueChart(stats) {
    const ctx = document.getElementById('revenueChart');
    if (!ctx) return;
    new Chart(ctx, {
      type: 'line',
      data: {
        labels: ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc'],
        datasets: [{
          label: 'Chiffre d\'affaires (TND)',
          data: stats.monthly_data || Array(12).fill(0),
          borderColor: '#f5a623',
          backgroundColor: 'rgba(245,166,35,0.1)',
          fill: true, tension: 0.4, pointRadius: 4,
          pointBackgroundColor: '#f5a623',
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { grid: { color: '#f1f5f9' }, ticks: { callback: v => v.toLocaleString() + 'TND' } },
          x: { grid: { display: false } }
        }
      }
    });
  },

  renderCarStatusChart(stats) {
    const ctx = document.getElementById('carStatusChart');
    if (!ctx) return;
    new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: ['Disponible', 'Vendu', 'Location', 'Réservé', 'Maintenance'],
        datasets: [{
          data: [stats.available, stats.sold, stats.rented, stats.reserved, stats.maintenance],
          backgroundColor: ['#22c55e', '#ef4444', '#3b82f6', '#f59e0b', '#8b5cf6'],
          borderWidth: 0,
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { position: 'bottom', labels: { padding: 16, font: { size: 12 } } } },
        cutout: '70%',
      }
    });
  },

  updateStatCards(orders, cars, payments) {
    const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    set('statTotalRevenue', (payments.total_revenue || 0).toLocaleString('fr-TN') + ' TND');
    set('statMonthlyRevenue', (payments.monthly_revenue || 0).toLocaleString('fr-TN') + ' TND');
    set('statTotalOrders', orders.total_orders || 0);
    set('statAvailableCars', cars.available || 0);
    set('statPendingOrders', orders.pending || 0);
  }
};

// ── INIT BY PAGE ──
document.addEventListener('DOMContentLoaded', () => {
  // data-page peut être posé sur <body> OU sur un <div> de contenu :
  // on cherche aux deux endroits (sinon CatalogPage.init() ne se lançait jamais).
  const page = document.body.dataset.page
    || document.querySelector('[data-page]')?.dataset.page;
  if (page === 'catalog') CatalogPage.init();
  if (page === 'dashboard') DashboardCharts.init();
});
