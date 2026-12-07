-- 1. Каталог с авторами, жанрами и числом открытых выдач.
SELECT b.id, b.title, a.name AS author, string_agg(g.name, ', ' ORDER BY g.name) AS genres,
       count(DISTINCT l.id) FILTER (WHERE l.returned_at IS NULL) AS open_loans
FROM books b JOIN authors a ON a.id = b.author_id
JOIN book_genres bg ON bg.book_id = b.id JOIN genres g ON g.id = bg.genre_id
LEFT JOIN loans l ON l.book_id = b.id
GROUP BY b.id, a.name ORDER BY b.title;

-- 2. Просроченные выдачи.
SELECT l.id, p.display_name, b.title, l.due_date
FROM loans l JOIN profiles p ON p.id = l.profile_id JOIN books b ON b.id = l.book_id
WHERE l.returned_at IS NULL AND l.due_date < CURRENT_DATE ORDER BY l.due_date;

-- 3. Топ авторов по числу книг.
SELECT a.name, count(b.id) AS book_count
FROM authors a LEFT JOIN books b ON b.author_id = a.id
GROUP BY a.id ORDER BY book_count DESC, a.name LIMIT 10;

-- 4. Читатели без выдач.
SELECT p.id, p.display_name FROM profiles p
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.profile_id = p.id)
ORDER BY p.display_name;

-- 5. Статистика каталога по жанрам.
SELECT g.name, count(DISTINCT bg.book_id) AS titles
FROM genres g LEFT JOIN book_genres bg ON bg.genre_id = g.id
GROUP BY g.id ORDER BY titles DESC, g.name;

-- 6. Детерминированная пагинация.
SELECT id, title, publication_year FROM books
ORDER BY title, id LIMIT 20 OFFSET 20;

-- 7. История выдач одного профиля.
SELECT l.id, b.title, l.checked_out_at, l.due_date, l.returned_at
FROM loans l JOIN books b ON b.id = l.book_id
WHERE l.profile_id = (SELECT id FROM profiles ORDER BY display_name LIMIT 1)
ORDER BY l.checked_out_at DESC, l.id DESC;

-- 8. Количество доступных экземпляров.
SELECT b.id, b.title, b.total_copies - count(l.id) FILTER (WHERE l.returned_at IS NULL) AS copies_available
FROM books b LEFT JOIN loans l ON l.book_id = b.id
GROUP BY b.id HAVING b.total_copies > count(l.id) FILTER (WHERE l.returned_at IS NULL)
ORDER BY b.title;

-- 9. Книги, которые ещё не выдавали.
SELECT b.id, b.title FROM books b
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.book_id = b.id) ORDER BY b.title;

-- 10. Жанры по числу выдач.
SELECT g.name, count(l.id) AS loan_count
FROM genres g JOIN book_genres bg ON bg.genre_id = g.id
JOIN loans l ON l.book_id = bg.book_id GROUP BY g.id ORDER BY loan_count DESC;

-- 11. Выдачи по месяцу.
SELECT date_trunc('month', checked_out_at)::date AS month, count(*)
FROM loans GROUP BY month ORDER BY month;

-- 12. Средняя длительность завершённой выдачи.
SELECT avg(returned_at - checked_out_at) AS average_days
FROM loans WHERE returned_at IS NOT NULL;

-- Сравнение плана до/после ix_books_availability_year.
DROP INDEX IF EXISTS ix_books_availability_year;
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, publication_year FROM books
WHERE publication_year >= 2018 ORDER BY publication_year DESC, id LIMIT 20;
CREATE INDEX ix_books_availability_year ON books (publication_year DESC, id)
    INCLUDE (title, author_id);
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, publication_year FROM books
WHERE publication_year >= 2018 ORDER BY publication_year DESC, id LIMIT 20;

-- Сравнение открытых выдач до/после частичного индекса.
DROP INDEX IF EXISTS ix_loans_open_due_date;
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, profile_id, due_date FROM loans
WHERE returned_at IS NULL AND due_date < CURRENT_DATE ORDER BY due_date LIMIT 20;
CREATE INDEX ix_loans_open_due_date ON loans (due_date, profile_id)
    WHERE returned_at IS NULL;
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, profile_id, due_date FROM loans
WHERE returned_at IS NULL AND due_date < CURRENT_DATE ORDER BY due_date LIMIT 20;
