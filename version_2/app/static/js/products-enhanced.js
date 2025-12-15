// products-enhanced.js - Enhanced product management with all new features

// Global state
let allProducts = [];
let allCategories = [];
let allLocations = [];
let allPriceLists = [];
let html5QrcodeScanner = null;

// Tab switching
function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(`${tabName}-tab`).classList.add('active');
    event.target.classList.add('active');

    // Load data for the tab
    if (tabName === 'products') loadProducts();
    if (tabName === 'categories') loadCategories();
    if (tabName === 'locations') loadLocations();
    if (tabName === 'pricelists') loadPriceLists();
}

// ============================================
// PRODUCTS
// ============================================

async function loadProducts() {
    try {
        allProducts = await Api.get('/products/');
        allPriceLists = await Api.get('/price-lists/');
        allCategories = await Api.get('/categories/');
        allLocations = await Api.get('/locations/');

        renderProducts(allProducts);
    } catch (error) {
        console.error('Error loading products:', error);
        alert('Error al cargar productos');
    }
}

function renderProducts(products) {
    const tbody = document.querySelector('#productsTable tbody');
    tbody.innerHTML = '';

    products.forEach(p => {
        // Get default price
        const defaultPrice = p.prices && p.prices.length > 0 ? p.prices[0].price : 0;

        // Get category name
        const category = allCategories.find(c => c.id === p.category_id);
        const categoryName = category ? category.name : '-';

        // Get location name
        const location = allLocations.find(l => l.id === p.location_id);
        const locationName = location ? location.name : '-';

        // Stock status
        let stockClass = '';
        if (p.stock <= p.min_stock && p.min_stock > 0) {
            stockClass = p.stock === 0 ? 'stock-critical' : 'stock-warning';
        }

        // Product type badge
        let typeBadge = '';
        if (p.product_type === 'ingredient') {
            typeBadge = '<span class="badge badge-ingredient">Ingrediente</span>';
        } else if (p.is_combinable) {
            typeBadge = '<span class="badge badge-combo">Combo</span>';
        } else {
            typeBadge = '<span class="badge badge-sale">Venta</span>';
        }

        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${p.internal_code}</td>
            <td>${p.name}</td>
            <td>${typeBadge}</td>
            <td>$${defaultPrice.toFixed(2)}</td>
            <td class="${stockClass}">${p.stock}</td>
            <td>${categoryName}</td>
            <td>${locationName}</td>
            <td>
                <button class="btn btn-primary" style="padding: 0.25rem 0.5rem;" onclick='editProduct(${JSON.stringify(p)})'>Editar</button>
                <button class="btn btn-danger" style="padding: 0.25rem 0.5rem;" onclick="deleteProduct(${p.id})">Borrar</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function searchProducts() {
    const query = document.getElementById('searchProducts').value.toLowerCase();
    const filtered = allProducts.filter(p =>
        p.internal_code.toLowerCase().includes(query) ||
        p.name.toLowerCase().includes(query) ||
        (p.barcode && p.barcode.toLowerCase().includes(query))
    );
    renderProducts(filtered);
}

async function showProductModal(product = null) {
    const modal = document.getElementById('productModal');
    const form = document.getElementById('productForm');

    // Load dropdowns
    await loadCategoriesDropdown();
    await loadLocationsDropdown();
    await loadPriceListsInputs();

    if (product) {
        document.getElementById('productModalTitle').textContent = 'Editar Producto';
        document.getElementById('productId').value = product.id;
        document.getElementById('barcode').value = product.barcode || '';
        document.getElementById('barcodeAlt').value = product.barcode_alt || '';
        document.getElementById('name').value = product.name;
        document.getElementById('description').value = product.description || '';
        document.getElementById('productType').value = product.product_type;
        document.getElementById('isCombinable').checked = product.is_combinable;
        document.getElementById('stock').value = product.stock;
        document.getElementById('minStock').value = product.min_stock;
        document.getElementById('categoryId').value = product.category_id || '';
        document.getElementById('locationId').value = product.location_id || '';

        // Load prices
        product.prices.forEach(price => {
            const input = document.getElementById(`price_${price.price_list_id}`);
            if (input) input.value = price.price;
        });
    } else {
        document.getElementById('productModalTitle').textContent = 'Nuevo Producto';
        form.reset();
        document.getElementById('productId').value = '';
        document.getElementById('stock').value = '0';
        document.getElementById('minStock').value = '0';
    }

    modal.style.display = 'flex';
}

function hideProductModal() {
    document.getElementById('productModal').style.display = 'none';
}

async function loadCategoriesDropdown() {
    const select = document.getElementById('categoryId');
    const categories = await Api.get('/categories/');

    select.innerHTML = '<option value="">Sin categoría</option>';
    categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat.id;
        option.textContent = cat.parent_id ? `  └─ ${cat.name}` : cat.name;
        select.appendChild(option);
    });
}

async function loadLocationsDropdown() {
    const select = document.getElementById('locationId');
    const locations = await Api.get('/locations/');

    select.innerHTML = '<option value="">Sin ubicación</option>';
    locations.forEach(loc => {
        const option = document.createElement('option');
        option.value = loc.id;
        option.textContent = `${loc.name} (${loc.zone || 'Sin zona'})`;
        select.appendChild(option);
    });
}

async function loadPriceListsInputs() {
    const container = document.getElementById('pricesContainer');
    const priceLists = await Api.get('/price-lists/');

    container.innerHTML = '';
    priceLists.forEach(pl => {
        const div = document.createElement('div');
        div.className = 'price-list-item';
        div.innerHTML = `
            <label>${pl.name}${pl.is_default ? ' (Por defecto)' : ''}</label>
            <input type="number" step="0.01" id="price_${pl.id}" class="form-control" placeholder="0.00" required>
        `;
        container.appendChild(div);
    });
}

document.getElementById('productForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('productId').value;

    // Collect prices
    const priceLists = await Api.get('/price-lists/');
    const prices = priceLists.map(pl => ({
        price_list_id: pl.id,
        price: parseFloat(document.getElementById(`price_${pl.id}`).value) || 0
    }));

    const data = {
        name: document.getElementById('name').value,
        description: document.getElementById('description').value || null,
        barcode: document.getElementById('barcode').value || null,
        barcode_alt: document.getElementById('barcodeAlt').value || null,
        product_type: document.getElementById('productType').value,
        is_combinable: document.getElementById('isCombinable').checked,
        stock: parseFloat(document.getElementById('stock').value),
        min_stock: parseInt(document.getElementById('minStock').value),
        category_id: parseInt(document.getElementById('categoryId').value) || null,
        location_id: parseInt(document.getElementById('locationId').value) || null,
        prices: prices
    };

    try {
        if (id) {
            // Update - need to handle prices separately
            const updateData = { ...data };
            delete updateData.prices; // Can't update prices in PUT
            await Api.put(`/products/${id}`, updateData);

            // Update prices individually
            for (const price of prices) {
                await Api.put(`/products/${id}/price/${price.price_list_id}?new_price=${price.price}`);
            }
        } else {
            await Api.post('/products/', data);
        }
        hideProductModal();
        loadProducts();
        alert('Producto guardado exitosamente');
    } catch (error) {
        console.error('Error saving product:', error);
        alert('Error al guardar: ' + error.message);
    }
});

function editProduct(product) {
    showProductModal(product);
}

async function deleteProduct(id) {
    if (confirm('¿Estás seguro de eliminar este producto?')) {
        try {
            await Api.delete(`/products/${id}`);
            loadProducts();
            alert('Producto eliminado');
        } catch (error) {
            alert('Error al eliminar: ' + error.message);
        }
    }
}

// ============================================
// CATEGORIES
// ============================================

async function loadCategories() {
    try {
        allCategories = await Api.get('/categories/');
        renderCategories();
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

function renderCategories() {
    const tbody = document.querySelector('#categoriesTable tbody');
    tbody.innerHTML = '';

    allCategories.forEach(cat => {
        const type = cat.parent_id ? 'Subrubro' : 'Rubro';
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${cat.parent_id ? '  └─ ' : ''}${cat.name}</td>
            <td>${type}</td>
            <td>${cat.description || '-'}</td>
            <td>
                <button class="btn btn-primary" style="padding: 0.25rem 0.5rem;" onclick='editCategory(${JSON.stringify(cat)})'>Editar</button>
                <button class="btn btn-danger" style="padding: 0.25rem 0.5rem;" onclick="deleteCategory(${cat.id})">Borrar</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

async function showCategoryModal(category = null) {
    const modal = document.getElementById('categoryModal');

    // Load parent categories
    const parentSelect = document.getElementById('parentId');
    const categories = await Api.get('/categories/');
    const rubros = categories.filter(c => !c.parent_id);

    parentSelect.innerHTML = '<option value="">Ninguna (es un rubro principal)</option>';
    rubros.forEach(r => {
        const option = document.createElement('option');
        option.value = r.id;
        option.textContent = r.name;
        parentSelect.appendChild(option);
    });

    if (category) {
        document.getElementById('categoryModalTitle').textContent = 'Editar Categoría';
        document.getElementById('categoryId').value = category.id;
        document.getElementById('categoryName').value = category.name;
        document.getElementById('parentId').value = category.parent_id || '';
        document.getElementById('categoryDescription').value = category.description || '';
    } else {
        document.getElementById('categoryModalTitle').textContent = 'Nueva Categoría';
        document.getElementById('categoryForm').reset();
        document.getElementById('categoryId').value = '';
    }

    modal.style.display = 'flex';
}

function hideCategoryModal() {
    document.getElementById('categoryModal').style.display = 'none';
}

document.getElementById('categoryForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('categoryId').value;
    const data = {
        name: document.getElementById('categoryName').value,
        parent_id: parseInt(document.getElementById('parentId').value) || null,
        description: document.getElementById('categoryDescription').value || null
    };

    try {
        if (id) {
            await Api.put(`/categories/${id}`, data);
        } else {
            await Api.post('/categories/', data);
        }
        hideCategoryModal();
        loadCategories();
        alert('Categoría guardada');
    } catch (error) {
        alert('Error al guardar: ' + error.message);
    }
});

function editCategory(category) {
    showCategoryModal(category);
}

async function deleteCategory(id) {
    if (confirm('¿Estás seguro de eliminar esta categoría?')) {
        try {
            await Api.delete(`/categories/${id}`);
            loadCategories();
            alert('Categoría eliminada');
        } catch (error) {
            alert('Error al eliminar: ' + error.message);
        }
    }
}

// ============================================
// LOCATIONS
// ============================================

async function loadLocations() {
    try {
        allLocations = await Api.get('/locations/');
        renderLocations();
    } catch (error) {
        console.error('Error loading locations:', error);
    }
}

function renderLocations() {
    const tbody = document.querySelector('#locationsTable tbody');
    tbody.innerHTML = '';

    allLocations.forEach(loc => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${loc.name}</td>
            <td>${loc.zone || '-'}</td>
            <td>${loc.description || '-'}</td>
            <td>
                <button class="btn btn-primary" style="padding: 0.25rem 0.5rem;" onclick='editLocation(${JSON.stringify(loc)})'>Editar</button>
                <button class="btn btn-danger" style="padding: 0.25rem 0.5rem;" onclick="deleteLocation(${loc.id})">Borrar</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function showLocationModal(location = null) {
    const modal = document.getElementById('locationModal');

    if (location) {
        document.getElementById('locationModalTitle').textContent = 'Editar Ubicación';
        document.getElementById('locationIdEdit').value = location.id;
        document.getElementById('locationName').value = location.name;
        document.getElementById('locationZone').value = location.zone || '';
        document.getElementById('locationDescription').value = location.description || '';
    } else {
        document.getElementById('locationModalTitle').textContent = 'Nueva Ubicación';
        document.getElementById('locationForm').reset();
        document.getElementById('locationIdEdit').value = '';
    }

    modal.style.display = 'flex';
}

function hideLocationModal() {
    document.getElementById('locationModal').style.display = 'none';
}

document.getElementById('locationForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('locationIdEdit').value;
    const data = {
        name: document.getElementById('locationName').value,
        zone: document.getElementById('locationZone').value || null,
        description: document.getElementById('locationDescription').value || null
    };

    try {
        if (id) {
            await Api.put(`/locations/${id}`, data);
        } else {
            await Api.post('/locations/', data);
        }
        hideLocationModal();
        loadLocations();
        alert('Ubicación guardada');
    } catch (error) {
        alert('Error al guardar: ' + error.message);
    }
});

function editLocation(location) {
    showLocationModal(location);
}

async function deleteLocation(id) {
    if (confirm('¿Estás seguro de eliminar esta ubicación?')) {
        try {
            await Api.delete(`/locations/${id}`);
            loadLocations();
            alert('Ubicación eliminada');
        } catch (error) {
            alert('Error al eliminar: ' + error.message);
        }
    }
}

// ============================================
// PRICE LISTS
// ============================================

async function loadPriceLists() {
    try {
        allPriceLists = await Api.get('/price-lists/');
        renderPriceLists();
    } catch (error) {
        console.error('Error loading price lists:', error);
    }
}

function renderPriceLists() {
    const tbody = document.querySelector('#priceListsTable tbody');
    tbody.innerHTML = '';

    allPriceLists.forEach(pl => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${pl.name}</td>
            <td>${pl.description || '-'}</td>
            <td>${pl.is_default ? '✓ Sí' : 'No'}</td>
            <td>${pl.active ? 'Activa' : 'Inactiva'}</td>
            <td>
                <button class="btn btn-primary" style="padding: 0.25rem 0.5rem;" onclick='editPriceList(${JSON.stringify(pl)})'>Editar</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function showPriceListModal(priceList = null) {
    const modal = document.getElementById('priceListModal');

    if (priceList) {
        document.getElementById('priceListModalTitle').textContent = 'Editar Lista de Precios';
        document.getElementById('priceListIdEdit').value = priceList.id;
        document.getElementById('priceListName').value = priceList.name;
        document.getElementById('priceListDescription').value = priceList.description || '';
        document.getElementById('isDefault').checked = priceList.is_default;
        document.getElementById('isActive').checked = priceList.active;
    } else {
        document.getElementById('priceListModalTitle').textContent = 'Nueva Lista de Precios';
        document.getElementById('priceListForm').reset();
        document.getElementById('priceListIdEdit').value = '';
        document.getElementById('isActive').checked = true;
    }

    modal.style.display = 'flex';
}

function hidePriceListModal() {
    document.getElementById('priceListModal').style.display = 'none';
}

document.getElementById('priceListForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('priceListIdEdit').value;
    const data = {
        name: document.getElementById('priceListName').value,
        description: document.getElementById('priceListDescription').value || null,
        is_default: document.getElementById('isDefault').checked,
        active: document.getElementById('isActive').checked
    };

    try {
        if (id) {
            await Api.put(`/price-lists/${id}`, data);
        } else {
            await Api.post('/price-lists/', data);
        }
        hidePriceListModal();
        loadPriceLists();
        alert('Lista de precios guardada');
    } catch (error) {
        alert('Error al guardar: ' + error.message);
    }
});

function editPriceList(priceList) {
    showPriceListModal(priceList);
}

// ============================================
// BARCODE SCANNER
// ============================================

function startScan() {
    const scannerModal = document.getElementById('scannerModal');
    scannerModal.style.display = 'flex';
    html5QrcodeScanner = new Html5Qrcode("reader");
    html5QrcodeScanner.start(
        { facingMode: "environment" },
        {
            fps: 10,
            qrbox: { width: 250, height: 250 }
        },
        async (decodedText, decodedResult) => {
            console.log(`Scan result: ${decodedText}`);
            document.getElementById('barcode').value = decodedText;
            stopScan();

            // Check if product exists
            try {
                const product = await Api.get(`/products/code/${decodedText}`);
                if (product) {
                    if (confirm('Producto encontrado. ¿Desea editarlo?')) {
                        editProduct(product);
                    }
                }
            } catch (e) {
                // Product not found, continue with new product
            }
        },
        (errorMessage) => {
            // Ignore scan errors
        }
    ).catch(err => {
        console.error("Error starting scanner", err);
        alert("No se pudo iniciar la cámara");
        stopScan();
    });
}

function stopScan() {
    if (html5QrcodeScanner) {
        html5QrcodeScanner.stop().then(() => {
            html5QrcodeScanner.clear();
            document.getElementById('scannerModal').style.display = 'none';
        }).catch(err => {
            console.error("Failed to stop scanner", err);
            document.getElementById('scannerModal').style.display = 'none';
        });
    } else {
        document.getElementById('scannerModal').style.display = 'none';
    }
}

// Initialize
loadProducts();
