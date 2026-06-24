const API_V1_PREFIX = "/api/v1";

export const config = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? API_V1_PREFIX,
  tokenStorageKey: "modelpulse.access_token",
} as const;
