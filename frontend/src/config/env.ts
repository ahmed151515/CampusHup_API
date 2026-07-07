// Centralized environment configuration.
// All API and WebSocket hosts are resolved from here so a single .env change
// propagates everywhere (FR-UI-004, FR-UI-005).

export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

export const WS_BASE_URL: string =
  import.meta.env.VITE_WS_BASE_URL ?? 'ws://127.0.0.1:8000';
