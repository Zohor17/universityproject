import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";
import { canRefreshRequest, toApiError } from "./errors";

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
  expires_in: number;
}

const baseURL = import.meta.env.VITE_API_URL ?? "/api/v1";
export const api = axios.create({ baseURL, headers: { Accept: "application/json" } });
const refreshClient = axios.create({ baseURL, headers: { Accept: "application/json" } });

let accessToken: string | null = null;
let refreshToken: string | null = readRefreshToken();
let refreshInFlight: Promise<string> | null = null;

interface RetriableConfig extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

function readRefreshToken(): string | null {
  try {
    return sessionStorage.getItem("booknest.refresh-token");
  } catch {
    return null;
  }
}

export function setTokenPair(tokens: TokenPair): void {
  accessToken = tokens.access_token;
  refreshToken = tokens.refresh_token;
  try {
    sessionStorage.setItem("booknest.refresh-token", tokens.refresh_token);
  } catch {
    // The in-memory access token still works for the current tab.
  }
}

export function clearSession(): void {
  accessToken = null;
  refreshToken = null;
  try {
    sessionStorage.removeItem("booknest.refresh-token");
  } catch {
    // Session storage may be unavailable in a restricted browser context.
  }
}

api.interceptors.request.use((config) => {
  if (accessToken) config.headers.set("Authorization", `Bearer ${accessToken}`);
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const config = error.config as RetriableConfig | undefined;
    if (!config || error.response?.status !== 401 || !canRefreshRequest(config) || !refreshToken) {
      return Promise.reject(toApiError(error));
    }
    config._retry = true;
    refreshInFlight ??= refreshClient
      .post<TokenPair>("/auth/refresh", { refresh_token: refreshToken })
      .then(({ data }) => {
        setTokenPair(data);
        return data.access_token;
      })
      .catch((refreshError: unknown) => {
        clearSession();
        throw refreshError;
      })
      .finally(() => {
        refreshInFlight = null;
      });
    try {
      const token = await refreshInFlight;
      config.headers.set("Authorization", `Bearer ${token}`);
      return await api.request(config);
    } catch (refreshError) {
      return Promise.reject(toApiError(refreshError));
    }
  },
);
