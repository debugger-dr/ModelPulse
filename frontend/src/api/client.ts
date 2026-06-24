import axios, { type AxiosInstance } from "axios";

import { config } from "@/lib/config";

export const httpClient: AxiosInstance = axios.create({
  baseURL: config.apiBaseUrl,
  headers: { "Content-Type": "application/json" },
});

httpClient.interceptors.request.use((request) => {
  const token = localStorage.getItem(config.tokenStorageKey);
  if (token) {
    request.headers.Authorization = `Bearer ${token}`;
  }
  return request;
});
