// const API_BASE = "http://127.0.0.1:8080";

function showAlert(message, type="info") {
    const area = document.getElementById("alertArea");
    const alert = document.createElement("div");
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    area.appendChild(alert);
    setTimeout(() => alert.remove(), 5000);
}

// Загрузка товаров
async function uploadProducts() {
    const file = document.getElementById("productsFile").files[0];
    if (!file) return showAlert("Выберите файл товаров", "warning");

    const formData = new FormData();
    formData.append("file", file);

    try {
        const resp = await fetch(`${API_BASE}/import/products`, { method: "POST", body: formData });
        if (!resp.ok) throw new Error(await resp.text());
        showAlert("Товары успешно загружены", "success");
    } catch (e) {
        showAlert("Ошибка загрузки товаров: " + e.message, "danger");
    }
}


// Загрузка продаж
async function uploadSales() {
    const file = document.getElementById("salesFile").files[0];
    if (!file) return showAlert("Выберите файл продаж", "warning");

    const formData = new FormData();
    formData.append("file", file);

    try {
        const resp = await fetch(`${API_BASE}/import/sales`, { method: "POST", body: formData });
        if (!resp.ok) throw new Error(await resp.text());
        showAlert("Продажи успешно загружены", "success");
    } catch (e) {
        showAlert("Ошибка загрузки продаж: " + e.message, "danger");
    }
}

// Аналитика
async function runAnalytics() {
    try {
        const resp = await fetch(`${API_BASE}/analytics/run`, { method: "POST" });
        if (!resp.ok) throw new Error(await resp.text());
        showAlert("Аналитика успешно выполнена", "success");
    } catch (e) {
        showAlert("Ошибка аналитики: " + e.message, "danger");
    }
}

// Рекомендации
async function generateRecommendations() {
    try {
        const resp = await fetch(`${API_BASE}/recommendations/generate`, { method: "POST" });
        if (!resp.ok) throw new Error(await resp.text());
        showAlert("Рекомендации сформированы", "success");
    } catch (e) {
        showAlert("Ошибка формирования рекомендаций: " + e.message, "danger");
    }
}

// Таблицы
let productsPage = 1;
const productsLimit = 50;


function updateSortIcons() {
    const headers = document.querySelectorAll("#productsTable thead th");

    headers.forEach(th => {
        const field = th.dataset.field;
        if (!field) return;

        let label = th.dataset.label;

        if (field === productSortField) {
            label += productSortAsc ? "" : "";
        }

        th.innerText = label;
    });
}

// ТОВАРЫ: пагинация + фильтры + сортировка

let allProducts = [];        // данные текущей страницы с сервера
let filteredProducts = [];   // данные после фильтров
let productSortField = null;
let productSortAsc = true;


// загрузка товаров с сервера
async function loadProducts(page = 1) {
    productsPage = page;

    const search = document.getElementById("productSearch")?.value || "";
    // const search = document.getElementById("productSearch")?.value.toLowerCase() || "";
    const brand = document.getElementById("brandFilter")?.value || "";
    const sort = productSortField || "";
    const order = productSortAsc ? "asc" : "desc";

    const url = new URL(`${API_BASE}/products`);
    url.searchParams.set("page", page);
    url.searchParams.set("limit", productsLimit);
    if (search) url.searchParams.set("search", search);
    if (brand) url.searchParams.set("brand", brand);
    if (sort) url.searchParams.set("sort", sort);
    if (sort) url.searchParams.set("order", order);

    const resp = await fetch(url);
    const data = await resp.json();

    filteredProducts = data.items;
    renderProductsTable();
    renderProductsPagination(data.total);
}

// умная пагинация для товаров
function renderProductsPagination(total) {
    const totalPages = Math.ceil(total / productsLimit);
    renderSmartPagination('productsPagination', productsPage, totalPages, 'loadProducts');
}

// заполнение списка брендов
async function fillBrandFilter() {
    const select = document.getElementById("brandFilter");
    if (!select) return;

    const resp = await fetch(`${API_BASE}/products/brands`);
    const brands = await resp.json();

    select.innerHTML = `<option value="">Все бренды</option>`;
    brands.forEach(b => {
        select.innerHTML += `<option value="${b}">${b}</option>`;
    });
}


// применение фильтров (поиск + бренд)
function applyProductFilters() {
    loadProducts(1);
}


// сброс фильтров
function resetProductFilters() {
    document.getElementById("productSearch").value = "";
    document.getElementById("brandFilter").value = "";
    loadProducts(1);
}

// сортировка по столбцам
function sortProducts(field) {
    if (productSortField === field) {
        productSortAsc = !productSortAsc;
    } else {
        productSortField = field;
        productSortAsc = true;
    }
    loadProducts(1);
}


// отрисовка таблицы товаров
function renderProductsTable() {
    const tbody = document.querySelector("#productsTable tbody");
    if (!tbody) return;

    tbody.innerHTML = "";

    filteredProducts.forEach(p => {
        tbody.innerHTML += `
            <tr>
                <td>${p.id}</td>
                <td>${p.article}</td>
                <td>${p.name}</td>
                <td>${p.brand}</td>
                <td>${p.price}</td>
                <td>${p.stock}</td>
                <td>${p.length}×${p.width}×${p.height}</td>
                <td>${p.weight}</td>
            </tr>
        `;
    });
    updateSortIcons();
}


let salesPage = 1;
const salesLimit = 50;


async function loadSales(page = 1) {
    salesPage = page;

    const search = document.getElementById("salesSearch")?.value || "";
    const month = document.getElementById("salesMonthFilter")?.value || "";

    const url = new URL(`${API_BASE}/sales`);
    url.searchParams.set("page", page);
    url.searchParams.set("limit", salesLimit);
    if (search) url.searchParams.set("search", search);
    if (month) url.searchParams.set("month", month);

    const resp = await fetch(url);
    const data = await resp.json();

    const tbody = document.querySelector("#salesTable tbody");
    tbody.innerHTML = "";

    data.items.forEach(s => {
        tbody.innerHTML += `
            <tr>
                <td>${s.id}</td>
                <td>${s.product_id}</td>
                <td>${s.product_name}</td>
                <td>${s.month}</td>
                <td>${s.quantity}</td>
                <td>${s.cost ?? ""}</td>
            </tr>
        `;
    });

    renderSalesPagination(data.total);
}


function applySalesFilters() {
    loadSales(1);
}

function resetSalesFilters() {
    document.getElementById("salesSearch").value = "";
    document.getElementById("salesMonthFilter").value = "";
    loadSales(1);
}



// Обновлённая функция рендеринга пагинации для продаж
function renderSalesPagination(total) {
    const totalPages = Math.ceil(total / salesLimit);
    renderSmartPagination('salesPagination', salesPage, totalPages, 'loadSales');
}

// Аналитика с пагинацией
let analyticsPage = 1;
const analyticsLimit = 50;


function fmt2(x) {
    return x !== null && x !== undefined ? x.toFixed(2) : "";
}

function fmtInt(x) {
    return x !== null && x !== undefined ? Math.round(x) : "";
}

async function loadAnalytics(page = 1) {
    analyticsPage = page;

    const search = document.getElementById("analyticsSearch")?.value || "";

    const url = new URL(`${API_BASE}/analytics`);
    url.searchParams.set("page", page);
    url.searchParams.set("limit", analyticsLimit);

    if (search) url.searchParams.set("search", search);
    if (analyticsSortField) {
        url.searchParams.set("sort", analyticsSortField);
        url.searchParams.set("order", analyticsSortAsc ? "asc" : "desc");
    }

    const resp = await fetch(url);
    const data = await resp.json();

    const tbody = document.querySelector("#analyticsTable tbody");
    tbody.innerHTML = "";

    data.items.forEach(a => {
        tbody.innerHTML += `
            <tr>
                <td>${a.id}</td>
                <td>${a.product_name}</td>

                <td class="abc-${a.abc_class}">${a.abc_class}</td>
                <td class="xyz-${a.xyz_class}">${a.xyz_class}</td>

                <td>${fmt2(a.mean_demand)}</td>
                <td>${fmt2(a.std_demand)}</td>
                <td>${fmt2(a.safety_stock)}</td>
                <td>${fmtInt(a.reorder_point)}</td>
            </tr>
        `;
    });

    updateAnalyticsSortIcons();
    renderAnalyticsPagination(data.total);
}

let analyticsSortField = null;
let analyticsSortAsc = true;

function sortAnalytics(field) {
    if (analyticsSortField === field) {
        analyticsSortAsc = !analyticsSortAsc;
    } else {
        analyticsSortField = field;
        analyticsSortAsc = true;
    }

    loadAnalytics(1);
}

function updateAnalyticsSortIcons() {
    const headers = document.querySelectorAll("#analyticsTable thead th");

    headers.forEach(th => {
        const field = th.dataset.field;
        const label = th.dataset.label;

        if (!field) return;

        if (field === analyticsSortField) {
            th.innerText = label + (analyticsSortAsc ? "" : "");
        } else {
            th.innerText = label;
        }
    });
}

function renderAnalyticsPagination(total) {
    const totalPages = Math.ceil(total / analyticsLimit);
    renderSmartPagination('analyticsPagination', analyticsPage, totalPages, 'loadAnalytics');
}

// Рекомендации с пагинацией
let recommendationsPage = 1;
const recommendationsLimit = 50;
let recPage = 1;
let recLimit = 50;
let recSortField = null;
let recSortAsc = true;


async function loadRecommendations(page = 1) {
    recPage = page;

    const brand = document.getElementById("recBrandFilter")?.value || "";

    const url = new URL(`${API_BASE}/recommendations`);
    url.searchParams.set("page", page);
    url.searchParams.set("limit", recLimit);

    if (brand) url.searchParams.set("brand", brand);
    if (recSortField) {
        url.searchParams.set("sort", recSortField);
        url.searchParams.set("order", recSortAsc ? "asc" : "desc");
    }

    const resp = await fetch(url);
    const data = await resp.json();

    const tbody = document.querySelector("#recTable tbody");
    tbody.innerHTML = "";

    data.items.forEach(r => {
        tbody.innerHTML += `
            <tr>
                <td>${r.product_name}</td>
                <td>${r.brand}</td>
                <td>${fmtInt(r.recommended_qty)}</td>
                <td>${new Date(r.created_at).toLocaleString()}</td>
                <td>${r.status}</td>
                <td>
                    <button class="btn btn-success btn-sm" onclick="markRecDone(${r.id})">✔</button>
                </td>
            </tr>
        `;
    });

    updateRecSortIcons();
    renderRecPagination(data.total);
}

function renderRecPagination(total) {
    const totalPages = Math.ceil(total / recLimit);
    renderSmartPagination("recPagination", recPage, totalPages, 'loadRecommendations');
}

function applyRecFilters() {
    loadRecommendations(1);
}

function sortRecs(field) {
    if (recSortField === field) {
        recSortAsc = !recSortAsc;
    } else {
        recSortField = field;
        recSortAsc = true;
    }
    loadRecommendations(1);
}

async function markRecDone(id) {
    await fetch(`${API_BASE}/recommendations/${id}/status?status=done`, {
        method: "PATCH"
    });
    loadRecommendations(recPage);
}

async function fillRecBrandFilter() {
    const resp = await fetch(`${API_BASE}/recommendations/brands`);
    const brands = await resp.json();

    const select = document.getElementById("recBrandFilter");
    select.innerHTML = `<option value="">Все бренды</option>`;

    brands.forEach(b => {
        select.innerHTML += `<option value="${b}">${b}</option>`;
    });
}


function updateRecSortIcons() {
    const headers = document.querySelectorAll("#recTable thead th");

    headers.forEach(th => {
        const field = th.dataset.field;
        const label = th.dataset.label;

        if (!field) return;

        if (field === recSortField) {
            th.innerText = label + (recSortAsc ? "" : "");
        } else {
            th.innerText = label;
        }
    });
}


function renderSmartPagination(containerId, currentPage, totalPages, onPageChangeFuncName) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = '';

    if (totalPages <= 1) return;

    // Создание кнопки "Назад"
    const prevLi = document.createElement('li');
    prevLi.className = `page-item ${currentPage === 1 ? 'disabled' : ''}`;
    prevLi.innerHTML = `
        <button class="page-link" onclick="if(${currentPage !== 1}) ${onPageChangeFuncName}(${currentPage - 1})">
            &laquo; Назад
        </button>
    `;
    container.appendChild(prevLi);

    // Определение, какие страницы показывать
    const pagesToShow = getPagesToShow(currentPage, totalPages);

    for (const page of pagesToShow) {
        if (page === '...') {
            const dotsLi = document.createElement('li');
            dotsLi.className = 'page-item disabled';
            dotsLi.innerHTML = '<span class="page-link">...</span>';
            container.appendChild(dotsLi);
        } else {
            const pageLi = document.createElement('li');
            pageLi.className = `page-item ${page === currentPage ? 'active' : ''}`;
            pageLi.innerHTML = `
                <button class="page-link" onclick="${onPageChangeFuncName}(${page})">
                    ${page}
                </button>
            `;
            container.appendChild(pageLi);
        }
    }

    // Создание кнопки "Вперёд"
    const nextLi = document.createElement('li');
    nextLi.className = `page-item ${currentPage === totalPages ? 'disabled' : ''}`;
    nextLi.innerHTML = `
        <button class="page-link" onclick="if(${currentPage !== totalPages}) ${onPageChangeFuncName}(${currentPage + 1})">
            Вперёд &raquo;
        </button>
    `;
    container.appendChild(nextLi);
}


// Функция определения страниц для отображения
function getPagesToShow(currentPage, totalPages) {
    const pages = [];
    const delta = 2; // Сколько страниц показывать слева и справа от текущей

    for (let i = 1; i <= totalPages; i++) {
        // Всегда показываем первую, последнюю и страницы в диапазоне
        if (
            i === 1 ||
            i === totalPages ||
            (i >= currentPage - delta && i <= currentPage + delta)
        ) {
            pages.push(i);
        }
    }

    // Добавление многоточий
    const result = [];
    for (let i = 0; i < pages.length; i++) {
        if (i > 0 && pages[i] - pages[i - 1] > 1) {
            result.push('...');
        }
        result.push(pages[i]);
    }

    return result;
}


document.addEventListener("DOMContentLoaded", () => {
    fillRecBrandFilter();
    fillBrandFilter();
    loadProducts(1);
    loadSales(1);
    loadAnalytics(1);
    loadRecommendations(1);
});
