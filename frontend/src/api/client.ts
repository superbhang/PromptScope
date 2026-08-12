/**
 * Axios HTTP client configured for the LLM Observatory backend.
 *
 * Base URL defaults to `http://localhost:8000` and can be overridden
 * via the `VITE_API_BASE_URL` environment variable.
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15_000,
});

export default client;
