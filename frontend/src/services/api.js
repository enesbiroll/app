import axios from 'axios';

const API_URL = process.env.REACT_APP_BACKEND_URL + '/api';

const getHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  };
};

// Dashboard
export const getDashboardStats = async () => {
  const response = await axios.get(`${API_URL}/dashboard/stats`, { headers: getHeaders() });
  return response.data;
};

// Companies
export const getCompanies = async () => {
  const response = await axios.get(`${API_URL}/companies`, { headers: getHeaders() });
  return response.data;
};

export const createCompany = async (data) => {
  const response = await axios.post(`${API_URL}/companies`, data, { headers: getHeaders() });
  return response.data;
};

// Hotspot Users
export const getHotspotUsers = async () => {
  const response = await axios.get(`${API_URL}/hotspot-users`, { headers: getHeaders() });
  return response.data;
};

export const createHotspotUser = async (data) => {
  const response = await axios.post(`${API_URL}/hotspot-users`, data, { headers: getHeaders() });
  return response.data;
};

export const updateHotspotUser = async (id, data) => {
  const response = await axios.patch(`${API_URL}/hotspot-users/${id}`, data, { headers: getHeaders() });
  return response.data;
};

export const deleteHotspotUser = async (id) => {
  await axios.delete(`${API_URL}/hotspot-users/${id}`, { headers: getHeaders() });
};

// Devices
export const getDevices = async () => {
  const response = await axios.get(`${API_URL}/devices`, { headers: getHeaders() });
  return response.data;
};

export const createDevice = async (data) => {
  const response = await axios.post(`${API_URL}/devices`, data, { headers: getHeaders() });
  return response.data;
};

// Firewalls
export const getFirewalls = async () => {
  const response = await axios.get(`${API_URL}/firewalls`, { headers: getHeaders() });
  return response.data;
};

export const createFirewall = async (data) => {
  const response = await axios.post(`${API_URL}/firewalls`, data, { headers: getHeaders() });
  return response.data;
};

// Sessions
export const getSessions = async (activeOnly = true) => {
  const response = await axios.get(`${API_URL}/sessions?active_only=${activeOnly}`, { headers: getHeaders() });
  return response.data;
};

// Vouchers
export const getVouchers = async () => {
  const response = await axios.get(`${API_URL}/vouchers`, { headers: getHeaders() });
  return response.data;
};

export const createVouchers = async (data) => {
  const response = await axios.post(`${API_URL}/vouchers`, data, { headers: getHeaders() });
  return response.data;
};