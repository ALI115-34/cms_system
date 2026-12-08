// Notification Badge Auto-Refresh
function refreshNotifCount() {
  fetch('/notifications/count/')
    .then(r => r.json())
    .then(data => {
      const badges = document.querySelectorAll('#notif-badge, #dashboard-notif-count');
      badges.forEach(badge => {
        if (badge) {
          badge.textContent = data.unread_count;
          if (badge.id === 'notif-badge') {
            badge.style.display = data.unread_count > 0 ? 'inline' : 'none';
          }
        }
      });
    })
    .catch(() => {});  // silent fail
}

// Check for unread notifications every 30 seconds if user is logged in
const notifBadge = document.getElementById('notif-badge');
if (notifBadge) {
  refreshNotifCount();
  setInterval(refreshNotifCount, 30000);
}

// Profile Edit Toggle (Page 9)
const editBtn = document.getElementById('edit-profile-btn');
const viewMode = document.getElementById('profile-view');
const editMode = document.getElementById('profile-edit');
if (editBtn && viewMode && editMode) {
  editBtn.addEventListener('click', () => {
    if (viewMode.style.display !== 'none') {
        viewMode.style.display = 'none';
        editMode.style.display = 'block';
        editBtn.textContent = 'Cancel Edit';
        editBtn.classList.replace('btn-primary', 'btn-outline-secondary');
    } else {
        viewMode.style.display = 'block';
        editMode.style.display = 'none';
        editBtn.textContent = 'Edit Profile';
        editBtn.classList.replace('btn-outline-secondary', 'btn-primary');
    }
  });
}

// Event Form Live Preview (Page 13)
const titleInput = document.getElementById('id_title');
const previewTitle = document.getElementById('preview-title');
if (titleInput && previewTitle) {
  titleInput.addEventListener('input', () => {
    previewTitle.textContent = titleInput.value || 'Event Title';
  });
}

// Real-time Club Search
const clubSearchInput = document.querySelector('input[name="q"]');
const clubGrid = document.querySelector('.col-lg-9 .row.g-4');

if (clubSearchInput && clubGrid && window.location.pathname.includes('/clubs/')) {
  clubSearchInput.addEventListener('input', (e) => {
    const query = e.target.value;
    if (query.length < 2) return;

    fetch(`/clubs/search-json/?q=${query}`)
      .then(r => r.json())
      .then(data => {
        if (data.results.length > 0) {
          clubGrid.innerHTML = '';
          data.results.forEach(club => {
            const logoHtml = club.logo_url 
              ? `<img src="${club.logo_url}" class="rounded-circle border p-1" width="80" height="80" style="object-fit: cover;">`
              : `<div class="bg-light-blue text-primary rounded-circle d-flex align-items-center justify-content-center border" style="width: 80px; height: 80px; font-size: 2rem;">${club.name[0]}</div>`;
            
            clubGrid.innerHTML += `
              <div class="col-md-6 col-xl-4" data-aos="fade-up">
                <div class="card h-100 text-center p-4">
                  <div class="mb-3 mx-auto">${logoHtml}</div>
                  <h5 class="fw-bold mb-1 text-truncate">${club.name}</h5>
                  <div class="mb-3">
                    <span class="badge rounded-pill bg-light-blue text-primary px-3">${club.category}</span>
                  </div>
                  <p class="text-muted small mb-4 flex-grow-1">${club.short_description}</p>
                  <div class="d-flex justify-content-between align-items-center mt-auto pt-3 border-top">
                    <span class="text-muted small"><i class="bi bi-people me-1"></i>${club.member_count} Members</span>
                    <a href="/clubs/${club.slug}/" class="btn btn-primary btn-sm rounded-pill px-3">View Details</a>
                  </div>
                </div>
              </div>
            `;
          });
        }
      });
  });
}
