import {
    apiRequest,
    saveToken,
    clearToken
} from "./api.js";


function showMessage(message, type = "error") {

    const messageBox =
        document.getElementById("form-message");

    messageBox.textContent = message;

    messageBox.className = `form-message ${type}`;

    messageBox.hidden = false;
}


function clearMessage() {

    const messageBox =
        document.getElementById("form-message");

    messageBox.hidden = true;

    messageBox.textContent = "";
}


function setLoading(isLoading, text) {

    const button =
        document.getElementById("submit-btn");

    button.disabled = isLoading;

    button.textContent = text;

    button.setAttribute(
        "aria-busy",
        String(isLoading)
    );
}


function initializePasswordToggles() {

    const buttons =
        document.querySelectorAll(".password-toggle");

    buttons.forEach(button => {

        button.addEventListener("click", () => {

            const targetId = button.dataset.target;

            const input =
                document.getElementById(targetId);

            const isHidden =
                input.type === "password";

            input.type = isHidden
                ? "text"
                : "password";

            button.textContent = isHidden
                ? "Hide"
                : "Show";

            button.setAttribute(
                "aria-pressed",
                String(isHidden)
            );

            button.setAttribute(
                "aria-label",
                isHidden
                    ? "Hide password"
                    : "Show password"
            );

        });

    });
}


async function handleRegistration(event) {

    event.preventDefault();

    clearMessage();

    const formData = new FormData(
        event.currentTarget
    );

    const name =
        String(formData.get("name")).trim();

    const email =
        String(formData.get("email"))
            .trim()
            .toLowerCase();

    const password =
        String(formData.get("password"));

    const confirmPassword =
        String(formData.get("confirm_password"));

    if (name.length < 2) {

        showMessage(
            "Please enter a valid full name."
        );

        return;
    }

    if (password !== confirmPassword) {

        showMessage(
            "Passwords do not match."
        );

        return;
    }

    setLoading(true, "Creating account...");

    try {

        await apiRequest("/auth/register", {

            method: "POST",

            body: {
                name,
                email,
                password
            }

        });

        window.location.replace(
            "/shop/pages/login.html?registered=true"
        );

    } catch (error) {

        showMessage(error.message);

        setLoading(false, "Create account");
    }
}


async function handleLogin(event) {

    event.preventDefault();

    clearMessage();

    const formData = new FormData(
        event.currentTarget
    );

    const email =
        String(formData.get("email"))
            .trim()
            .toLowerCase();

    const password =
        String(formData.get("password"));

    const loginData = new URLSearchParams();

    loginData.append("username", email);

    loginData.append("password", password);

    loginData.append("grant_type", "password");

    setLoading(true, "Signing in...");

    try {

        clearToken();

        const response = await apiRequest(
            "/auth/login",
            {
                method: "POST",
                body: loginData
            }
        );

        saveToken(response.access_token);

        const user = await apiRequest(
            "/users/me",
            {
                auth: true
            }
        );

        redirectAfterLogin(user);

    } catch (error) {

        clearToken();

        showMessage(error.message);

        setLoading(false, "Sign in");
    }
}


function redirectAfterLogin(user) {

    // Admin and seller dashboards
    // will be connected in Step 14.

    window.location.replace("/shop/");
}


document.addEventListener(
    "DOMContentLoaded",
    () => {

        initializePasswordToggles();

        const loginForm =
            document.getElementById("login-form");

        const registerForm =
            document.getElementById("register-form");

        if (loginForm) {

            loginForm.addEventListener(
                "submit",
                handleLogin
            );

            const params = new URLSearchParams(
                window.location.search
            );

            if (params.get("registered") === "true") {

                showMessage(
                    "Account created successfully. Please sign in.",
                    "success"
                );

                window.history.replaceState(
                    {},
                    "",
                    window.location.pathname
                );
            }
        }

        if (registerForm) {

            registerForm.addEventListener(
                "submit",
                handleRegistration
            );
        }

    }
);
