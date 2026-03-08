/**
 * API Client — Utility for communicating with the FastAPI backend
 */

const API_BASE = '';

const api = {
    async get(endpoint) {
        const res = await fetch(`${API_BASE}${endpoint}`);
        if (!res.ok) throw new Error(`API error: ${res.status}`);
        return res.json();
    },

    async post(endpoint, data) {
        const res = await fetch(`${API_BASE}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        if (!res.ok) throw new Error(`API error: ${res.status}`);
        return res.json();
    },

    // Specific endpoints
    getDashboard: ()          => api.get('/api/dashboard'),
    getCarriers: ()           => api.get('/api/carriers'),
    getLanes: ()              => api.get('/api/lanes'),
    getLaneRanking: (id, n=10) => api.get(`/api/rank/${id}?top_n=${n}`),
    postLaneRanking: (id, w)  => api.post(`/api/rank/${id}`, w),
    getRecommendations: (d)   => api.post('/api/recommend', d),
    simulate: (scenarios)     => api.post('/api/simulate', { scenarios }),
    askAgent: (question)      => api.post('/api/agent', { question }),
};
