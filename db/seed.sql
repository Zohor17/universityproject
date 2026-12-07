BEGIN;

INSERT INTO authors (name, email, biography) VALUES
    ('Анна Лесная', 'anna.lesnaya@example.test', 'Пишет камерную прозу и сказки.'),
    ('Михаил Воронов', 'm.voronov@example.test', 'Автор детективных романов.'),
    ('Ирина Соловьёва', 'i.solovyova@example.test', 'Исследует научную фантастику.'),
    ('Елена Мирова', 'elena.mirova@example.test', 'Пишет исторические романы.'),
    ('Олег Береговой', 'o.beregovoy@example.test', 'Автор приключенческих историй.');

INSERT INTO genres (slug, name) VALUES
    ('fiction', 'Художественная проза'),
    ('detective', 'Детектив'),
    ('science-fiction', 'Научная фантастика'),
    ('history', 'История'),
    ('adventure', 'Приключения');

INSERT INTO books (author_id, isbn, title, publication_year, total_copies)
SELECT (SELECT id FROM authors ORDER BY email OFFSET ((n - 1) % 5) LIMIT 1),
       '978000000' || lpad(n::text, 4, '0'),
       'Книга BookNest ' || lpad(n::text, 2, '0'),
       1995 + (n % 30),
       1 + (n % 3)
FROM generate_series(1, 30) AS n;

INSERT INTO book_genres (book_id, genre_id)
SELECT b.id, g.id FROM books b CROSS JOIN LATERAL (
    SELECT id FROM genres ORDER BY slug OFFSET ((right(b.isbn, 4)::int - 1) % 5) LIMIT 1
) AS g;
INSERT INTO book_genres (book_id, genre_id)
SELECT b.id, g.id FROM books b CROSS JOIN LATERAL (
    SELECT id FROM genres ORDER BY slug OFFSET ((right(b.isbn, 4)::int + 1) % 5) LIMIT 1
) AS g
WHERE right(b.isbn, 4)::int % 3 = 0;

INSERT INTO users (email, password_hash, role) VALUES
    ('reader01@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader02@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader03@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader04@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader05@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader06@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader07@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader08@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader09@example.test', 'seed-placeholder-not-for-login', 'member'),
    ('reader10@example.test', 'seed-placeholder-not-for-login', 'member');

INSERT INTO profiles (user_id, display_name, phone)
SELECT id, 'Читатель ' || row_number() OVER (ORDER BY email)::text, NULL FROM users;

INSERT INTO loans (book_id, profile_id, checked_out_at, due_date, returned_at)
SELECT (SELECT id FROM books ORDER BY isbn OFFSET ((n - 1) % 30) LIMIT 1),
       (SELECT id FROM profiles ORDER BY display_name OFFSET ((n - 1) % 10) LIMIT 1),
       DATE '2025-08-01' + n,
       DATE '2025-08-15' + n,
       CASE WHEN n <= 10 THEN DATE '2025-08-12' + n ELSE NULL END
FROM generate_series(1, 20) AS n;

COMMIT;
