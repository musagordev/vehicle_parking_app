import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)

const { fetch: originalFetch } = window;

window.fetch = async (...args) => {
    let [resource, config] = args;
    const response = await originalFetch(resource, config);
    if (response.status === 401) {
        console.warn("Token expired...");

        localStorage.removeItem('token');
        localStorage.removeItem('user');

        window.location.href = '/unauthorized';

        return Promise.reject("Session Expired");

    }

    return response;
};

app.mount('#app')
