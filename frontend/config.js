// frontend/config.js
// Автоматическое определение API URL
const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://127.0.0.1:8080'
    : 'http://backend:8080'; // для Docker
