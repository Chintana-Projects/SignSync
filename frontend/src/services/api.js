
import axios from "axios";

// =====================================================
// AXIOS API INSTANCE
// =====================================================

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "https://signsync-backend-7m43.onrender.com",

    headers: {
        "Content-Type": "application/json",
    },
});

// =====================================================
// REQUEST INTERCEPTOR
// Automatically attaches JWT token to every request
// =====================================================

api.interceptors.request.use(
    (config) => {

        const token =
            localStorage.getItem("signsync_access_token");

        if (token) {

            config.headers.Authorization =
                `Bearer ${token}`;

        }

        return config;
    },

    (error) => {

        return Promise.reject(error);

    }
);

// =====================================================
// EXPORT API
// =====================================================

export default api;

