import { describe, expect, it } from "vitest";
import { canRefreshRequest, toApiError } from "./errors";

describe("API error handling", () => {
  it("maps FastAPI validation details to a readable message", () => {
    const error = toApiError({
      isAxiosError: true,
      response: { status: 422, data: { detail: [{ msg: "Поле обязательно" }] } },
    });

    expect(error.status).toBe(422);
    expect(error.message).toBe("Поле обязательно");
  });

  it("does not try to refresh token or refresh requests", () => {
    expect(canRefreshRequest({ url: "/books", _retry: false })).toBe(true);
    expect(canRefreshRequest({ url: "/auth/token" })).toBe(false);
    expect(canRefreshRequest({ url: "/auth/refresh" })).toBe(false);
    expect(canRefreshRequest({ url: "/books", _retry: true })).toBe(false);
  });
});
