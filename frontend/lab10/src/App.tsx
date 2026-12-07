import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { clearSession } from "./api/client";
import { createLoan, listBooks, login } from "./api/books";
import type { Book, Reader } from "./api/books";
import { toApiError } from "./api/errors";

export default function App() {
  const [books, setBooks] = useState<Book[]>([]);
  const [query, setQuery] = useState("");
  const [availableOnly, setAvailableOnly] = useState(false);
  const [reader, setReader] = useState<Reader | null>(null);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    listBooks(query, availableOnly, controller.signal)
      .then((page) => {
        if (!controller.signal.aborted) setBooks(page.items);
      })
      .catch((reason: unknown) => {
        if (!controller.signal.aborted) setError(toApiError(reason).message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, [query, availableOnly]);

  async function handleLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      setReader(await login(email, password));
      setPassword("");
      setNotice("Вы вошли в BookNest.");
    } catch (reason) {
      setError(toApiError(reason).message);
    }
  }

  async function handleLoan(book: Book) {
    setError("");
    setNotice("");
    const dueDate = new Date(Date.now() + 14 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10);
    try {
      await createLoan(book.id, dueDate);
      setNotice(`Заявка на «${book.title}» оформлена.`);
      const refreshed = await listBooks(query, availableOnly);
      setBooks(refreshed.items);
    } catch (reason) {
      setError(toApiError(reason).message);
    }
  }

  function handleLogout() {
    clearSession();
    setReader(null);
    setNotice("Вы вышли из BookNest.");
  }

  return (
    <main className="app-shell">
      <header className="site-header">
        <a className="brand" href="/">BookNest</a>
        <p>Каталог читательской библиотеки</p>
        {reader ? (
          <div className="account-summary">
            <span>{reader.display_name} · {reader.role}</span>
            <button type="button" onClick={handleLogout}>Выйти</button>
          </div>
        ) : (
          <form className="login-form" onSubmit={handleLogin}>
            <label>
              Email
              <input type="email" autoComplete="username" required value={email}
                onChange={(event) => setEmail(event.target.value)} />
            </label>
            <label>
              Пароль
              <input type="password" autoComplete="current-password" required value={password}
                onChange={(event) => setPassword(event.target.value)} />
            </label>
            <button type="submit">Войти</button>
          </form>
        )}
      </header>

      <section className="catalog" aria-labelledby="catalog-title">
        <div className="catalog-heading">
          <h1 id="catalog-title">Книги каталога</h1>
          <p>Найдите книгу и оформите выдачу после входа.</p>
        </div>
        <form className="filters" role="search" onSubmit={(event) => event.preventDefault()}>
          <label>
            Поиск по названию или автору
            <input type="search" value={query} maxLength={120}
              onChange={(event) => setQuery(event.target.value)} />
          </label>
          <label className="checkbox-label">
            <input type="checkbox" checked={availableOnly}
              onChange={(event) => setAvailableOnly(event.target.checked)} />
            Только доступные
          </label>
        </form>

        {error && <p className="message message-error" role="alert">{error}</p>}
        {notice && <p className="message" role="status">{notice}</p>}
        {loading && <p role="status">Загружаем книги…</p>}
        {!loading && books.length === 0 && <p>По запросу книг не найдено.</p>}

        <ul className="book-list">
          {books.map((book) => (
            <li className="book-card" key={book.id}>
              <article>
                <h2>{book.title}</h2>
                <p>Год издания: {book.publication_year}</p>
                <p>Жанры: {book.genres.join(", ") || "не указаны"}</p>
                <p>{book.available ? "Доступна для выдачи" : "Сейчас нет свободных экземпляров"}</p>
                <button type="button" disabled={!reader || !book.available}
                  onClick={() => void handleLoan(book)}>
                  {reader ? "Взять на 14 дней" : "Войдите для выдачи"}
                </button>
              </article>
            </li>
          ))}
        </ul>
      </section>
      <footer className="site-footer">
        <p>BookNest · интеграция React и FastAPI</p>
      </footer>
    </main>
  );
}
