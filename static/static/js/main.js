/**
 * ============================================================
 *  SIGPQR — main.js
 *  Utilidades globales compartidas por todos los templates.
 *  Se carga en cada página que lo necesite.
 * ============================================================
 */

document.addEventListener('DOMContentLoaded', function () {

  /* ──────────────────────────────────────────────────
     1. Auto-dismiss de alertas flash  (después de 5s)
  ─────────────────────────────────────────────────── */
  document.querySelectorAll('.alert').forEach(function (alert) {
    // Solo las alertas estáticas (no las inyectadas por AJAX)
    if (alert.closest('#ajax-flash')) return;
    setTimeout(function () {
      alert.style.transition = 'opacity .5s ease';
      alert.style.opacity    = '0';
      setTimeout(function () { alert.remove(); }, 500);
    }, 5000);
  });


  /* ──────────────────────────────────────────────────
     2. Marcar enlace activo en la navbar
        Compara el pathname actual con el href de cada link
  ─────────────────────────────────────────────────── */
  const currentPath = window.location.pathname;
  document.querySelectorAll('.navbar__link, .dash-nav-item').forEach(function (link) {
    const href = link.getAttribute('href');
    if (href && href !== '#' && currentPath === href) {
      link.classList.add('active');
    }
  });


  /* ──────────────────────────────────────────────────
     3. Búsqueda rápida en index  (tecla Enter)
  ─────────────────────────────────────────────────── */
  const buscarInput = document.getElementById('buscar-id');
  if (buscarInput) {
    buscarInput.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        const id = buscarInput.value.trim().toUpperCase();
        if (id) buscarPQRGlobal(id);
      }
    });
  }


  /* ──────────────────────────────────────────────────
     4. Textarea — contador de caracteres global
        Busca cualquier textarea con data-maxlength
  ─────────────────────────────────────────────────── */
  document.querySelectorAll('textarea[maxlength]').forEach(function (ta) {
    const max     = parseInt(ta.getAttribute('maxlength'), 10);
    const counter = document.getElementById('char-count');
    if (!counter) return;
    ta.addEventListener('input', function () {
      counter.textContent = ta.value.length + ' / ' + max;
      counter.style.color = ta.value.length > max * 0.9
        ? 'var(--red)' : 'var(--gray-400)';
    });
  });


  /* ──────────────────────────────────────────────────
     5. Confirmar antes de cerrar sesión
  ─────────────────────────────────────────────────── */
  document.querySelectorAll('a[href*="logout"]').forEach(function (link) {
    link.addEventListener('click', function (e) {
      if (!confirm('¿Seguro que deseas cerrar sesión?')) {
        e.preventDefault();
      }
    });
  });


  /* ──────────────────────────────────────────────────
     6. Tabla dashboard — highlight de fila al hover
        (ya lo hace CSS, pero aquí lo hacemos accesible)
  ─────────────────────────────────────────────────── */
  document.querySelectorAll('.dash-table tbody tr').forEach(function (row) {
    row.setAttribute('tabindex', '0');
    row.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        const verBtn = row.querySelector('.btn-outline');
        if (verBtn) verBtn.click();
      }
    });
  });

}); // fin DOMContentLoaded


/* ──────────────────────────────────────────────────
   Función global de búsqueda rápida de PQR
   Usada en index.html y disponible en toda la app
─────────────────────────────────────────────────── */
async function buscarPQRGlobal(id) {
  const div = document.getElementById('resultado-busqueda');
  if (!div) return;
  div.innerHTML = '<p style="color:var(--gray-400);font-size:.875rem;text-align:center;">Buscando…</p>';
  try {
    const res  = await fetch('/api/buscar-pqr', {
      method : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body   : JSON.stringify({ id: id })
    });
    const data = await res.json();

    if (data.found) {
      const badgeClass = data.estado === 'Resuelto' ? 'badge-green'
                       : data.estado === 'En Proceso' ? 'badge-blue' : 'badge-orange';
      div.innerHTML = `
        <div style="background:var(--white);border:1px solid var(--gray-200);
                    border-radius:var(--radius-lg);padding:20px 24px;box-shadow:var(--shadow);">
          <div style="display:flex;justify-content:space-between;align-items:center;
                      margin-bottom:10px;flex-wrap:wrap;gap:8px;">
            <span style="font-family:monospace;font-weight:800;font-size:1rem;
                         color:var(--navy);">${data.id}</span>
            <span class="badge ${badgeClass}">${data.estado}</span>
          </div>
          <p style="font-size:.875rem;color:var(--gray-500);margin-bottom:14px;">
            <strong>${data.tipo}</strong> · ${data.categoria}
            · Urgencia: ${data.urgencia} · ${data.fecha}
          </p>
          <a href="/tracking?pqr_id=${data.id}" class="btn btn-primary btn-sm">
            Ver detalle completo →
          </a>
        </div>`;
    } else {
      div.innerHTML = `
        <div class="alert alert-danger">
          ❌ No se encontró ninguna PQR con el número <strong>${id}</strong>.
        </div>`;
    }
  } catch (err) {
    console.error('Error buscando PQR:', err);
    div.innerHTML = `<div class="alert alert-danger">Error de conexión. Inténtalo de nuevo.</div>`;
  }
}