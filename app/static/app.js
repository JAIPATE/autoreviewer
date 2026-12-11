const state = {
  items: [],
  editingId: null,
};

const SAMPLE_ITEMS = [
  { name: "Wireless Barcode Scanner", quantity: 14, price: 89.99 },
  { name: "Thermal Label Printer", quantity: 4, price: 149.50 },
  { name: "Shipping Label Roll (1000ct)", quantity: 42, price: 12.75 },
  { name: "Heavy-Duty Storage Bin", quantity: 19, price: 24.00 },
  { name: "USB-C Dock Adapter", quantity: 0, price: 39.95 },
  { name: "Packing Tape Dispenser", quantity: 3, price: 16.49 },
];

const els = {
  healthBadge: document.getElementById("health-badge"),
  healthText: document.getElementById("health-text"),
  kpiSkus: document.getElementById("kpi-skus"),
  kpiUnits: document.getElementById("kpi-units"),
  kpiValue: document.getElementById("kpi-value"),
  kpiLow: document.getElementById("kpi-low"),
  form: document.getElementById("item-form"),
  formHeading: document.getElementById("form-heading"),
  formModeTag: document.getElementById("form-mode-tag"),
  itemId: document.getElementById("item-id"),
  itemName: document.getElementById("item-name"),
  itemQty: document.getElementById("item-quantity"),
  itemPrice: document.getElementById("item-price"),
  formError: document.getElementById("form-error"),
  submitBtn: document.getElementById("submit-btn"),
  cancelEditBtn: document.getElementById("cancel-edit-btn"),
  seedBtn: document.getElementById("seed-btn"),
  refreshBtn: document.getElementById("refresh-btn"),
  searchInput: document.getElementById("search-input"),
  sortSelect: document.getElementById("sort-select"),
  tbody: document.getElementById("items-tbody"),
  itemCountCaption: document.getElementById("item-count-caption"),
  toastContainer: document.getElementById("toast-container"),
};

function formatCurrency(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function showToast(message, type = "success") {
  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  els.toastContainer.appendChild(toast);
  setTimeout(() => toast.remove(), 3200);
}

function setFormError(message) {
  if (!message) {
    els.formError.hidden = true;
    els.formError.textContent = "";
    return;
  }
  els.formError.hidden = false;
  els.formError.textContent = message;
}

function extractErrorMessage(data, fallback) {
  if (!data) return fallback;
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail) && data.detail.length > 0) {
    return data.detail
      .map((err) => {
        const field = Array.isArray(err.loc) ? err.loc[err.loc.length - 1] : "field";
        return `${field}: ${err.msg}`;
      })
      .join(" | ");
  }
  return fallback;
}

async function checkHealth() {
  try {
    const res = await fetch("/health");
    if (!res.ok) throw new Error("Health check failed");
    const data = await res.json();
    if (data.status === "ok") {
      els.healthBadge.className = "status-pill status-online";
      els.healthText.textContent = "API Online";
      return;
    }
    throw new Error("Unexpected health response");
  } catch {
    els.healthBadge.className = "status-pill status-offline";
    els.healthText.textContent = "API Offline";
  }
}

async function loadItems() {
  try {
    const res = await fetch("/items?limit=200");
    if (!res.ok) throw new Error("Could not load inventory");
    state.items = await res.json();
    render();
  } catch (err) {
    els.tbody.innerHTML = `<tr><td colspan="7" class="empty-cell">Error loading items: ${escapeHtml(err.message)}</td></tr>`;
    showToast("Failed to fetch inventory items", "error");
  }
}

function updateKPIs() {
  const totalSkus = state.items.length;
  const totalUnits = state.items.reduce((sum, item) => sum + item.quantity, 0);
  const totalValue = state.items.reduce((sum, item) => sum + item.quantity * item.price, 0);
  const lowCount = state.items.filter((item) => item.quantity <= 5).length;

  els.kpiSkus.textContent = String(totalSkus);
  els.kpiUnits.textContent = totalUnits.toLocaleString("en-US");
  els.kpiValue.textContent = formatCurrency(totalValue);
  els.kpiLow.textContent = String(lowCount);
  els.kpiLow.classList.toggle("has-alerts", lowCount > 0);
}

function getFilteredAndSortedItems() {
  const q = els.searchInput.value.trim().toLowerCase();
  const sortBy = els.sortSelect.value;

  const filtered = state.items.filter((item) => {
    if (!q) return true;
    return item.name.toLowerCase().includes(q) || String(item.id) === q;
  });

  filtered.sort((a, b) => {
    switch (sortBy) {
      case "name-asc":
        return a.name.localeCompare(b.name);
      case "qty-asc":
        return a.quantity - b.quantity;
      case "price-desc":
        return b.price - a.price;
      case "value-desc":
        return b.quantity * b.price - a.quantity * a.price;
      case "id-asc":
      default:
        return a.id - b.id;
    }
  });

  return filtered;
}

function stockBadge(quantity) {
  if (quantity === 0) return '<span class="badge badge-out">Out of Stock</span>';
  if (quantity <= 5) return '<span class="badge badge-low">Low Stock</span>';
  return '<span class="badge badge-ok">In Stock</span>';
}

function render() {
  updateKPIs();
  const rows = getFilteredAndSortedItems();

  els.itemCountCaption.textContent =
    rows.length === state.items.length
      ? `Showing ${rows.length} item${rows.length === 1 ? "" : "s"}`
      : `Showing ${rows.length} of ${state.items.length} items`;

  if (rows.length === 0) {
    const emptyMsg =
      state.items.length === 0
        ? 'No inventory items yet. Add an item on the left or click "Load Sample Items".'
        : "No items match your search filter.";
    els.tbody.innerHTML = `<tr><td colspan="7" class="empty-cell">${emptyMsg}</td></tr>`;
    return;
  }

  els.tbody.innerHTML = rows
    .map((item) => {
      const lineTotal = item.quantity * item.price;
      return `
        <tr>
          <td class="item-id-cell">#${item.id}</td>
          <td class="item-name-cell">${escapeHtml(item.name)}</td>
          <td>${stockBadge(item.quantity)}</td>
          <td class="num">${item.quantity.toLocaleString("en-US")}</td>
          <td class="num">${formatCurrency(item.price)}</td>
          <td class="num">${formatCurrency(lineTotal)}</td>
          <td class="actions-col">
            <div class="row-actions">
              <button type="button" class="btn btn-sm btn-edit" data-action="edit" data-id="${item.id}">Edit</button>
              <button type="button" class="btn btn-sm btn-delete" data-action="delete" data-id="${item.id}">Delete</button>
            </div>
          </td>
        </tr>
      `;
    })
    .join("");
}

function resetForm() {
  state.editingId = null;
  els.itemId.value = "";
  els.form.reset();
  els.itemQty.value = "10";
  els.formHeading.textContent = "Add New Item";
  els.formModeTag.textContent = "CREATE";
  els.formModeTag.classList.remove("editing");
  els.submitBtn.textContent = "Add Item";
  els.cancelEditBtn.hidden = true;
  setFormError("");
}

function startEdit(id) {
  const item = state.items.find((entry) => entry.id === id);
  if (!item) return;

  state.editingId = item.id;
  els.itemId.value = String(item.id);
  els.itemName.value = item.name;
  els.itemQty.value = String(item.quantity);
  els.itemPrice.value = String(item.price);
  els.formHeading.textContent = `Edit Item #${item.id}`;
  els.formModeTag.textContent = "UPDATE";
  els.formModeTag.classList.add("editing");
  els.submitBtn.textContent = "Save Changes";
  els.cancelEditBtn.hidden = false;
  setFormError("");
  els.itemName.focus();
}

async function deleteItem(id) {
  const item = state.items.find((entry) => entry.id === id);
  if (!item) return;
  if (!window.confirm(`Delete "${item.name}" (#${item.id})?`)) return;

  try {
    const res = await fetch(`/items/${id}`, { method: "DELETE" });
    if (!res.ok) {
      const data = await res.json().catch(() => null);
      throw new Error(extractErrorMessage(data, "Delete failed"));
    }
    if (state.editingId === id) resetForm();
    showToast(`Deleted "${item.name}"`);
    await loadItems();
  } catch (err) {
    showToast(err.message, "error");
  }
}

els.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setFormError("");

  const payload = {
    name: els.itemName.value,
    quantity: Number(els.itemQty.value),
    price: Number(els.itemPrice.value),
  };

  if (!payload.name.trim()) {
    setFormError("Item name must not be blank.");
    return;
  }
  if (!Number.isInteger(payload.quantity) || payload.quantity < 0) {
    setFormError("Quantity must be an integer greater than or equal to 0.");
    return;
  }
  if (!Number.isFinite(payload.price) || payload.price <= 0) {
    setFormError("Unit price must be a number greater than 0.");
    return;
  }

  const isEditing = state.editingId !== null;
  const url = isEditing ? `/items/${state.editingId}` : "/items";
  const method = isEditing ? "PUT" : "POST";

  try {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => null);
      throw new Error(extractErrorMessage(data, "Request failed"));
    }

    const saved = await res.json();
    resetForm();
    showToast(isEditing ? `Updated "${saved.name}"` : `Added "${saved.name}"`);
    await loadItems();
  } catch (err) {
    setFormError(err.message);
    showToast(err.message, "error");
  }
});

els.cancelEditBtn.addEventListener("click", resetForm);

els.tbody.addEventListener("click", (event) => {
  const btn = event.target.closest("button[data-action]");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  if (btn.dataset.action === "edit") startEdit(id);
  if (btn.dataset.action === "delete") deleteItem(id);
});

els.searchInput.addEventListener("input", render);
els.sortSelect.addEventListener("change", render);

els.refreshBtn.addEventListener("click", async () => {
  await checkHealth();
  await loadItems();
  showToast("Inventory refreshed");
});

els.seedBtn.addEventListener("click", async () => {
  els.seedBtn.disabled = true;
  try {
    for (const sample of SAMPLE_ITEMS) {
      await fetch("/items", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(sample),
      });
    }
    showToast(`Loaded ${SAMPLE_ITEMS.length} sample items`);
    await loadItems();
  } catch {
    showToast("Failed to load sample items", "error");
  } finally {
    els.seedBtn.disabled = false;
  }
});

// Initialize on page load
checkHealth();
loadItems();
