import {
    apiRequest,
    isLoggedIn,
    clearToken
} from "./api.js";


let toastTimer;


export function showToast(
    message,
    type = "success"
) {

    const toast = document.getElementById("toast");

    if (!toast) {

        return;
    }

    clearTimeout(toastTimer);

    toast.textContent = message;

    toast.className = `toast ${type}`;

    toast.hidden = false;

    toastTimer = setTimeout(() => {

        toast.hidden = true;

    }, 3000);
}


export function formatPrice(amount) {

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(amount));
}


export function requireLogin() {

    if (!isLoggedIn()) {

        window.location.href =
            "/shop/pages/login.html";

        return false;
    }

    return true;
}


export function logout() {

    clearToken();

    window.location.href = "/shop/";
}


async function updateNavigation() {

    const accountLink =
        document.getElementById("account-link");

    if (!accountLink || !isLoggedIn()) {

        return;
    }

    try {

        const user = await apiRequest(
            "/users/me",
            {
                auth: true
            }
        );

        const firstName =
            user.name.trim().split(/\s+/)[0];

        accountLink.textContent =
            `${firstName} · Logout`;

        accountLink.href = "#";

        accountLink.addEventListener(
            "click",
            event => {

                event.preventDefault();

                logout();
            }
        );

        if (user.role === "CUSTOMER") {

            await updateCartCount();

        } else {

            const ordersLink =
                document.querySelector(
                    'a[href="/shop/pages/orders.html"]'
                );

            const cartLink =
                document.querySelector(".cart-link");

            if (ordersLink) {

                ordersLink.hidden = true;
            }

            if (cartLink) {

                cartLink.hidden = true;
            }
        }

    } catch (error) {

        showToast(error.message, "error");
    }
}

export async function updateCartCount() {

    const cartCount =
        document.getElementById("cart-count");

    if (!cartCount) {

        return;
    }

    if (!isLoggedIn()) {

        cartCount.textContent = "0";

        return;
    }

    try {

        const cart = await apiRequest("/cart", {
            auth: true
        });

        cartCount.textContent = cart.total_items;

    } catch (error) {

        console.error(error.message);
    }
}


async function loadCategories() {

    const container =
        document.getElementById("category-list");

    if (!container) {

        return;
    }

    try {

        const categories =
            await apiRequest("/categories");

        container.replaceChildren();

        if (categories.length === 0) {

            container.textContent =
                "No categories available";

            return;
        }

        categories.forEach(category => {

            const card =
                document.createElement("a");

            card.className = "category-card";

            card.href =
                `/shop/?category_id=${encodeURIComponent(category.id)}#product-list`;

            const icon =
                document.createElement("div");

            icon.className = "category-icon";

            icon.textContent =
                category.name.charAt(0).toUpperCase();

            const title =
                document.createElement("h3");

            title.textContent = category.name;

            card.append(icon, title);

            container.appendChild(card);
        });

    } catch (error) {

        container.textContent =
            "Unable to load categories.";

        showToast(error.message, "error");
    }
}


document.addEventListener(
    "DOMContentLoaded",
    () => {

        updateNavigation();

        loadCategories();
    }
);