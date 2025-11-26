// Admin Frontend JavaScript

function escapeHtml(s) {
  return String(s || '').replace(/[&<>"']/g, m => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[m]));
}

function showMessage(elementId, message, type = 'success') {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.textContent = message;
  el.classList.add('show', type);
  setTimeout(() => el.classList.remove('show'), 3000);
}

document.addEventListener('DOMContentLoaded', () => {
  // LOGIN PAGE
  const loginForm = document.getElementById('loginForm');
  if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const msg = document.getElementById('msg');
      msg.textContent = '';
      const email = document.getElementById('email').value.trim();
      const password = document.getElementById('password').value;

      try {
        const res = await fetch('/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, password })
        });

        if (!res.ok) {
          const err = await res.json().catch(() => ({ detail: 'Login failed' }));
          msg.textContent = err.detail || 'Login failed';
          msg.style.color = '#ef4444';
          return;
        }

        const data = await res.json();
        localStorage.setItem('d4d_token', data.access_token);
        localStorage.setItem('d4d_role', data.role || '');
        window.location.href = '/admin-frontend/dashboard.html';
      } catch (error) {
        msg.textContent = 'Network error';
        msg.style.color = '#ef4444';
      }
    });
  }

  // DASHBOARD PAGE
  if (window.location.pathname.endsWith('/dashboard.html')) {
    const token = localStorage.getItem('d4d_token');
    if (!token) {
      window.location.href = '/admin-frontend/';
      return;
    }

    // Logout button
    const logoutBtn = document.getElementById('logout');
    if (logoutBtn) {
      logoutBtn.addEventListener('click', () => {
        localStorage.removeItem('d4d_token');
        localStorage.removeItem('d4d_role');
        window.location.href = '/admin-frontend/';
      });
    }

    const companiesList = document.getElementById('companiesList');
    const catList = document.getElementById('catList');
    const companyForm = document.getElementById('companyForm');
    const catForm = document.getElementById('catForm');
    const subForm = document.getElementById('subForm');
    const subSelect = document.getElementById('sub_cat_select');

    async function loadCompanies() {
      try {
        const res = await fetch('/admin/companies', { headers: { Authorization: 'Bearer ' + token } });
        if (!res.ok) throw new Error('Failed');
        const data = await res.json();
        companiesList.innerHTML = '';
        
        if (!data.length) {
          companiesList.innerHTML = '<p style="text-align: center; color: #64748b;">No companies registered</p>';
          return;
        }

        data.forEach(c => {
          const item = document.createElement('div');
          item.className = 'item';
          item.innerHTML = `
            <div class="item-info">
              <div class="item-name">${escapeHtml(c.name)}</div>
              <div class="item-details">${escapeHtml(c.email)} • ${escapeHtml(c.country || 'N/A')}</div>
            </div>
            <div class="item-actions">
              <button class="btn-sm ${c.is_active ? 'btn-sm-danger' : 'btn-sm-primary'}" data-id="${c.id}">
                ${c.is_active ? 'Disable' : 'Enable'}
              </button>
            </div>
          `;
          companiesList.appendChild(item);
        });

        companiesList.querySelectorAll('button').forEach(btn => {
          btn.addEventListener('click', async () => {
            const id = btn.getAttribute('data-id');
            const newStatus = btn.textContent.includes('Enable');
            btn.disabled = true;
            try {
              const res = await fetch(`/admin/companies/${id}/status?is_active=${newStatus}`, {
                method: 'PUT',
                headers: { Authorization: 'Bearer ' + token }
              });
              if (res.ok) {
                loadCompanies();
              } else {
                alert('Failed to change status');
              }
            } finally {
              btn.disabled = false;
            }
          });
        });
      } catch (e) {
        companiesList.innerHTML = '<p style="color: #ef4444;">Error loading companies</p>';
      }
    }

    async function loadCategories() {
      try {
        const res = await fetch('/admin/categories', { headers: { Authorization: 'Bearer ' + token } });
        if (!res.ok) throw new Error('Failed');
        const cats = await res.json();
        catList.innerHTML = '';
        subSelect.innerHTML = '';

        if (!cats.length) {
          catList.innerHTML = '<p style="text-align: center; color: #64748b;">No categories yet</p>';
          return;
        }

        cats.forEach(cat => {
          const item = document.createElement('div');
          item.className = 'item';

          // Build subcategory list (if any)
          let subsHtml = '';
          const subsArr = (cat.subcategories || []);
          if (subsArr.length) {
            subsHtml = '<ul style="margin:8px 0 0 16px; padding:0; list-style: disc;">' +
                       subsArr.map(s => `<li style="margin:4px 0; color:#64748b;">${escapeHtml(s.name)}</li>`).join('') +
                       '</ul>';
          }

          item.innerHTML = `
            <div class="item-info">
              <div class="item-name">${escapeHtml(cat.name)}</div>
              ${subsHtml}
            </div>
          `;
          catList.appendChild(item);

          const opt = document.createElement('option');
          opt.value = cat.id;
          opt.textContent = cat.name;
          subSelect.appendChild(opt);
        });
      } catch (e) {
        catList.innerHTML = '<p style="color: #ef4444;">Error loading categories</p>';
      }
    }

    // Form handlers
    companyForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const msgEl = document.getElementById('company_msg');
      msgEl.classList.remove('show', 'success', 'error');
      
      const payload = {
        name: document.getElementById('c_name').value.trim(),
        email: document.getElementById('c_email').value.trim(),
        password: document.getElementById('c_password').value,
        country: document.getElementById('c_country').value.trim()
      };

      try {
        const res = await fetch('/admin/register-company', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
          body: JSON.stringify(payload)
        });
        
        if (!res.ok) {
          const e = await res.json().catch(() => ({ detail: 'Error' }));
          showMessage('company_msg', e.detail || 'Failed', 'error');
          return;
        }

        showMessage('company_msg', 'Company registered successfully', 'success');
        companyForm.reset();
        loadCompanies();
      } catch (e) {
        showMessage('company_msg', 'Network error', 'error');
      }
    });

    catForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const msgEl = document.getElementById('cat_msg');
      msgEl.classList.remove('show', 'success', 'error');

      try {
        const res = await fetch('/admin/categories', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
          body: JSON.stringify({ name: document.getElementById('cat_name').value.trim() })
        });

        if (!res.ok) {
          const e = await res.json().catch(() => ({ detail: 'Error' }));
          showMessage('cat_msg', e.detail || 'Failed', 'error');
          return;
        }

        showMessage('cat_msg', 'Category added', 'success');
        catForm.reset();
        loadCategories();
      } catch (e) {
        showMessage('cat_msg', 'Network error', 'error');
      }
    });

    subForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const msgEl = document.getElementById('sub_msg');
      msgEl.classList.remove('show', 'success', 'error');

      const catId = subSelect.value;
      try {
        const res = await fetch(`/admin/categories/${catId}/subcategories`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
          body: JSON.stringify({ name: document.getElementById('sub_name').value.trim(), category_id: parseInt(catId) })
        });

        if (!res.ok) {
          const e = await res.json().catch(() => ({ detail: 'Error' }));
          showMessage('sub_msg', e.detail || 'Failed', 'error');
          return;
        }

        showMessage('sub_msg', 'Subcategory added', 'success');
        subForm.reset();
        loadCategories();
      } catch (e) {
        showMessage('sub_msg', 'Network error', 'error');
      }
    });

    // Initial load
    loadCompanies();
    loadCategories();

    // Sidebar menu handlers (Dashboard / Companies / Categories)
    const menuItems = document.querySelectorAll('.sidebar .menu-item');
    menuItems.forEach(mi => {
      const txt = mi.textContent.trim().toLowerCase();
      if (txt.startsWith('📊') || txt.includes('dashboard')) {
        mi.addEventListener('click', () => showView('management'));
      }
      if (txt.startsWith('🏢') || txt.includes('companies')) {
        mi.addEventListener('click', () => renderCompaniesView());
      }
      if (txt.startsWith('📂') || txt.includes('categories')) {
        mi.addEventListener('click', () => showView('management'));
      }
    });

    function showView(name) {
      const management = document.getElementById('managementView');
      const companiesV = document.getElementById('companiesView');
      const detailV = document.getElementById('companyDetailView');
      management.style.display = 'none'; companiesV.style.display = 'none'; detailV.style.display = 'none';
      if (name === 'management') management.style.display = '';
      if (name === 'companies') companiesV.style.display = '';
      if (name === 'detail') detailV.style.display = '';
    }

    async function renderCompaniesView() {
      showView('companies');
      const companiesV = document.getElementById('companiesView');
      companiesV.innerHTML = '<h2>Companies</h2><div id="companiesPageList">Loading...</div><div style="margin-top:12px"><button id="backToDash" class="btn-form">Back to Dashboard</button></div>';
      document.getElementById('backToDash').addEventListener('click', ()=> showView('management'));

      try{
        const res = await fetch('/admin/companies', { headers: { Authorization: 'Bearer ' + token } });
        if(!res.ok) throw new Error('Failed');
        const data = await res.json();
        const list = document.getElementById('companiesPageList');
        list.innerHTML = '';
        if(!data.length) { list.innerHTML = '<p>No companies found</p>'; return; }
        data.forEach(c => {
          const el = document.createElement('div');
          el.className = 'item';
          el.style.cursor = 'pointer';
          el.innerHTML = `<div class="item-info"><div class="item-name">${escapeHtml(c.name)}</div><div class="item-details">${escapeHtml(c.email)} • ${escapeHtml(c.country||'')}</div></div>`;
          el.addEventListener('click', ()=> renderCompanyDetail(c.id, c.name));
          list.appendChild(el);
        });
      }catch(e){ document.getElementById('companiesPageList').innerHTML = '<p style="color:#ef4444">Error loading companies</p>'; }
    }

    async function renderCompanyDetail(companyId, companyName) {
      showView('detail');
      const dv = document.getElementById('companyDetailView');
      dv.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><h2>${escapeHtml(companyName)}</h2><button id="backToCompanies" class="btn-form">Back</button></div><div id="companyOffers">Loading offers...</div>`;
      document.getElementById('backToCompanies').addEventListener('click', ()=> renderCompaniesView());

      try{
        const res = await fetch(`/offers/?company_id=${companyId}`);
        if(!res.ok) throw new Error('Failed');
        const offers = await res.json();
        const wrapper = document.getElementById('companyOffers');
        wrapper.innerHTML = '';
        if(!offers.length) { wrapper.innerHTML = '<p>No offers for this company</p>'; return; }
        offers.forEach(off => {
          const card = document.createElement('div');
          card.className = 'manage-card';
          card.style.marginBottom = '12px';
          card.innerHTML = `
            <div style="display:flex;gap:12px;align-items:center">
              <img src="${escapeHtml(off.main_poster_url||'')}" alt="poster" style="width:120px;height:80px;object-fit:cover;border-radius:8px;border:1px solid #e2e8f0;" />
              <div style="flex:1">
                <div style="font-weight:700">${escapeHtml(off.title)}</div>
                <div style="color:#64748b">${escapeHtml(off.price||'')}</div>
                <div style="color:#94a3b8;font-size:0.9rem">Expiry: ${new Date(off.expiry_date).toLocaleString()}</div>
              </div>
              <div>
                <button class="btn-sm btn-sm-primary" data-id="${off.id}">View Details</button>
              </div>
            </div>
          `;
          wrapper.appendChild(card);
        });

        // wire detail buttons
        wrapper.querySelectorAll('button[data-id]').forEach(b=>{
          b.addEventListener('click', async ()=>{
            const id = b.getAttribute('data-id');
            try{
              const dres = await fetch(`/offers/${id}/details`);
              if(!dres.ok) { alert('Failed to load details'); return; }
              const detail = await dres.json();
              // show modal-like details in the same view
              const modal = document.createElement('div');
              modal.className = 'section';
              modal.innerHTML = `
                <h3>${escapeHtml(detail.title)}</h3>
                <img src="${escapeHtml(detail.main_poster_url||'')}" style="max-width:100%;height:auto;border-radius:8px;border:1px solid #e2e8f0;margin-bottom:12px" />
                <p><strong>Price:</strong> ${escapeHtml(detail.price||'')}</p>
                <p>${escapeHtml(detail.description||'')}</p>
                <h4>Hotspots</h4>
                <div>${detail.hotspots.map(h=>`<div class=\"item\"><div class=\"item-info\"><div class=\"item-name\">${escapeHtml(h.item_name)}</div><div class=\"item-details\">${escapeHtml(h.item_price||'')}</div></div></div>`).join('')}</div>
                <h4 style="margin-top:12px">Images</h4>
                <div style="display:flex;gap:8px;flex-wrap:wrap">${detail.images.map(img=>`<img src=\"${escapeHtml(img.url)}\" style=\"width:120px;height:80px;object-fit:cover;border-radius:6px;border:1px solid #e2e8f0\"/>`).join('')}</div>
              `;
              // insert above or replace existing
              dv.insertBefore(modal, dv.querySelector('#companyOffers'));
              modal.scrollIntoView({behavior:'smooth'});
            }catch(err){ alert('Error loading offer details'); }
          });
        });
      }catch(e){ dv.innerHTML = '<p style="color:#ef4444">Error loading offers</p>'; }
    }
  }
});
