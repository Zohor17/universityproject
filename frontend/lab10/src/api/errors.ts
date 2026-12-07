import axios from "axios";

export interface ApiError extends Error {
  status?: number;
}

export function canRefreshRequest(config?: { url?: string; _retry?: boolean }): boolean {
  if (!config?.url || config._retry) return false;
  return !/\/auth\/(token|refresh)(?:$|\?)/.test(config.url);
}

export function toApiError(error: unknown): ApiError {
  if (axios.isAxiosError(error)) {
    const data: unknown = error.response?.data;
    let message = "Не удалось выполнить запрос к BookNest API.";
    if (typeof data === "object" && data !== null && "detail" in data) {
      const detail = data.detail;
      if (typeof detail === "string") message = detail;
      if (Array.isArray(detail)) {
        message = detail.map((entry) => {
          if (typeof entry === "object" && entry !== null && "msg" in entry) {
            return String(entry.msg);
          }
          return "Некорректные данные запроса";
        }).join("; ");
      }
    } else if (error.code === "ERR_NETWORK") {
      message = "Нет соединения с API. Проверьте, запущен ли backend.";
    }
    return Object.assign(new Error(message), { status: error.response?.status });
  }
  if (error instanceof Error) return Object.assign(new Error(error.message), { status: undefined });
  return Object.assign(new Error("Произошла неизвестная ошибка."), { status: undefined });
}
