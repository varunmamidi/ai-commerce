const API_BASE_URL = "/api/v1";

const TOKEN_KEY = "ai_commerce_token";


export function saveToken(token) {

    sessionStorage.setItem(TOKEN_KEY, token);
}


export function getToken() {

    return sessionStorage.getItem(TOKEN_KEY);
}


export function clearToken() {

    sessionStorage.removeItem(TOKEN_KEY);
}


export function isLoggedIn() {

    return Boolean(getToken());
}


export async function apiRequest(
    endpoint,
    options = {}
) {

    const {
        method = "GET",
        body = null,
        headers = {},
        auth = false
    } = options;

    const requestHeaders = new Headers(headers);

    if (auth) {

        const token = getToken();

        if (!token) {

            window.location.href =
                "/shop/pages/login.html";

            throw new Error("Please log in");
        }

        requestHeaders.set(
            "Authorization",
            `Bearer ${token}`
        );
    }

    let requestBody = body;

    if (
        body !== null &&
        !(body instanceof URLSearchParams) &&
        !(body instanceof FormData)
    ) {

        requestHeaders.set(
            "Content-Type",
            "application/json"
        );

        requestBody = JSON.stringify(body);
    }

    let response;

    try {

        response = await fetch(
            `${API_BASE_URL}${endpoint}`,
            {
                method,
                headers: requestHeaders,
                body: requestBody
            }
        );

    } catch (error) {

        throw new Error(
            "Unable to connect to the server"
        );
    }

    if (response.status === 204) {

        return null;
    }

    const data = await response.json()
        .catch(() => null);

    if (!response.ok) {

        if (response.status === 401 && auth) {

            clearToken();

            window.location.href =
                "/shop/pages/login.html";
        }

        let message =
            data?.message ||
            data?.detail ||
            `Request failed (${response.status})`;

        if (Array.isArray(message)) {

            message = message
                .map(item => item.msg)
                .join(", ");
        }

        if (typeof message !== "string") {

            message = "Request failed";
        }

        throw new Error(message);
    }

    return data;
}