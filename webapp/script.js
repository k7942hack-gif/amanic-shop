
const API = "http://127.0.0.1:8000";
const MANAGER = "Amanic_53";

let products = [];
let cart = [];

const container = document.getElementById("products");

async function loadProducts() {
    try {
        container.textContent = "Загружаем каталог...";

        const response = await fetch(`${API}/products`);

        if (!response.ok) {
            throw new Error("Сервер не отвечает");
        }

        products = await response.json();

        renderProducts(products);

    } catch (error) {
        console.error(error);
        container.textContent = "Не удалось загрузить товары.";
    }
}

function renderProducts(items) {
    container.innerHTML = "";

    if (items.length === 0) {
        container.textContent = "Пока товаров нет.";
        return;
    }

    items.forEach(product => {
        const card = document.createElement("div");
        card.className = "product";

        if (product.photo_id) {
            const img = document.createElement("img");

            img.src = `${API}/photo/${encodeURIComponent(product.photo_id)}`;
            img.alt = product.name;
            img.className = "product-image";

            img.onerror = () => {
                img.style.display = "none";
            };

            card.appendChild(img);
        }

        const info = document.createElement("div");
        info.className = "product-info";

        const name = document.createElement("h3");
        name.textContent = product.name;

        const description = document.createElement("p");
        description.textContent = product.description || "";

        const price = document.createElement("p");
        price.className = "price";
        price.textContent =
            product.price.toLocaleString("ru-RU") + " ₽";

        const button = document.createElement("button");
        button.className = "order";
        button.textContent = "В КОРЗИНУ";

        button.onclick = () => addToCart(product.id);

        info.append(name, description, price, button);
        card.appendChild(info);

        container.appendChild(card);
    });
}

function showCategory(category) {
    const filtered = category === "all"
        ? products
        : products.filter(p => p.category === category);

    renderProducts(filtered);
}

function addToCart(id) {
    const product = products.find(p => p.id === id);

    if (!product) return;

    cart.push(product);
    updateCart();

    if (window.Telegram?.WebApp) {
        Telegram.WebApp.HapticFeedback.impactOccurred("light");
    }
}

function updateCart() {
    const items = document.getElementById("cart-items");
    const total = document.getElementById("cart-total");

    if (!items || !total) return;

    items.innerHTML = "";

    if (cart.length === 0) {
        items.textContent = "Корзина пуста";
    } else {
        cart.forEach((product, index) => {
            const row = document.createElement("p");
            row.textContent =
                `${product.name} — ${product.price} ₽ `;

            const remove = document.createElement("button");
            remove.textContent = "✕";

            remove.onclick = () => {
                cart.splice(index, 1);
                updateCart();
            };

            row.appendChild(remove);
            items.appendChild(row);
        });
    }

    const sum = cart.reduce(
        (total, product) => total + product.price, 0
    );

    total.textContent =
        `Итого: ${sum.toLocaleString("ru-RU")} ₽`;
}

function checkout() {
    if (cart.length === 0) {
        alert("Сначала добавь товары в корзину!");
        return;
    }

    const order = cart
        .map(p => `${p.name} — ${p.price} ₽`)
        .join("\n");

    const sum = cart.reduce(
        (total, p) => total + p.price, 0
    );

    const message =
        `Здравствуйте! Хочу оформить заказ:\n${order}\nИтого: ${sum} ₽`;

    const url = `https://t.me/Amanic_53?text=${encodeURIComponent(message)}`;

    window.open(url, "_blank");
}

loadProducts();
updateCart();

if (window.Telegram?.WebApp) {
    Telegram.WebApp.ready();
    Telegram.WebApp.expand();
}
