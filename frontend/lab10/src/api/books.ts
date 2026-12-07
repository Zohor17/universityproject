import { api, setTokenPair, type TokenPair } from "./client";

export interface Book {
  id: string;
  title: string;
  author_id: string;
  genres: string[];
  isbn: string;
  publication_year: number;
  available: boolean;
  total_copies: number;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}

export interface Reader {
  id: string;
  email: string;
  role: "member" | "librarian";
  display_name: string;
}

export async function listBooks(
  query: string,
  availableOnly: boolean,
  signal?: AbortSignal,
): Promise<Page<Book>> {
  const { data } = await api.get<Page<Book>>("/books", {
    params: { q: query || undefined, available_only: availableOnly, page: 1, size: 50 },
    signal,
  });
  return data;
}

export async function login(email: string, password: string): Promise<Reader> {
  const form = new URLSearchParams({ username: email, password });
  const { data: tokens } = await api.post<TokenPair>("/auth/token", form, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  setTokenPair(tokens);
  const { data: reader } = await api.get<Reader>("/auth/me");
  return reader;
}

export async function createLoan(bookId: string, dueDate: string): Promise<void> {
  await api.post("/loans", { book_id: bookId, due_date: dueDate });
}
