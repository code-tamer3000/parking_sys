import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use(
  (config) => {
    const token = sessionStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle 401 errors (unauthorized)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      sessionStorage.removeItem('token');
      sessionStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Users API
export const usersApi = {
  getAll: () => api.get('/users'),
  getById: (id) => api.get(`/users/${id}`),
  create: (data) => api.post('/users', data),
  update: (id, data) => api.put(`/users/${id}`, data),
  delete: (id) => api.delete(`/users/${id}`),
};

// Cars API
export const carsApi = {
  getAll: () => api.get('/cars'),
  getById: (id) => api.get(`/cars/${id}`),
  create: (data) => api.post('/cars', data),
  update: (id, data) => api.put(`/cars/${id}`, data),
  delete: (id) => api.delete(`/cars/${id}`),
  getUserCars: (userId) => api.get(`/cars/user-cars/${userId}`),
  createUserCar: (data) => api.post('/cars/user-cars', data),
};

// Zones API
export const zonesApi = {
  getAll: () => api.get('/zones'),
  getById: (id) => api.get(`/zones/${id}`),
  create: (data) => api.post('/zones', data),
  update: (id, data) => api.put(`/zones/${id}`, data),
  delete: (id) => api.delete(`/zones/${id}`),
};

// Places API
export const placesApi = {
  getAll: (zoneId = null) => {
    const params = zoneId ? { zone_id: zoneId } : {};
    return api.get('/places', { params });
  },
  getById: (id) => api.get(`/places/${id}`),
  create: (data) => api.post('/places', data),
  update: (id, data) => api.put(`/places/${id}`, data),
  delete: (id) => api.delete(`/places/${id}`),
};

// Events API
export const eventsApi = {
  getAll: (userId = null, placeId = null) => {
    const params = {};
    if (userId) params.user_id = userId;
    if (placeId) params.place_id = placeId;
    return api.get('/events', { params });
  },
  getById: (id) => api.get(`/events/${id}`),
  create: (data) => api.post('/events', data),
  update: (id, data) => api.put(`/events/${id}`, data),
  delete: (id) => api.delete(`/events/${id}`),
};

// Payments API
export const paymentsApi = {
  getAll: (eventId = null, userId = null) => {
    const params = {};
    if (eventId) params.event_id = eventId;
    if (userId) params.user_id = userId;
    return api.get('/payments', { params });
  },
  getPending: (userId) => api.get(`/payments/pending/${userId}`),
  getById: (id) => api.get(`/payments/${id}`),
  create: (data) => api.post('/payments', data),
  process: (id) => api.post(`/payments/${id}/process`),
  cancel: (id) => api.post(`/payments/${id}/cancel`),
  refund: (id) => api.post(`/payments/${id}/refund`),
  update: (id, data) => api.put(`/payments/${id}`, data),
};

// Auth API
export const authApi = {
  login: (username, password) => {
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);
    return api.post('/auth/login', params, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
  },
  getMe: () => api.get('/auth/me'),
  logout: () => {
    sessionStorage.removeItem('token');
    sessionStorage.removeItem('user');
  },
};

// Places API - with devices
export const placesApiWithDevices = {
  getAll: (zoneId = null) => {
    const params = zoneId ? { zone_id: zoneId } : {};
    return api.get('/places/with-devices/', { params });
  },
};

export default api;

