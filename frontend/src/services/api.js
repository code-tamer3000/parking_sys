import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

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
  getAll: (eventId = null) => {
    const params = eventId ? { event_id: eventId } : {};
    return api.get('/payments', { params });
  },
  getById: (id) => api.get(`/payments/${id}`),
  create: (data) => api.post('/payments', data),
  process: (id) => api.post(`/payments/${id}/process`),
  refund: (id) => api.post(`/payments/${id}/refund`),
  update: (id, data) => api.put(`/payments/${id}`, data),
};

export default api;

