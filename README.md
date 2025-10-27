# Test Book Shop API — Init (FastAPI)

## Run
1. `docker compose up --build`
2. Открыть `http://localhost:8000/docs`

```bash
docker compose up --build

GET ENDPOINTS

- /categories — список категорий (для «меню»).
- /books?page?page=1&size=100&category=fantasy — список книг `?sort=price|title&order=asc|desc`.
- /books/{book_id} — детали книги.
- /search?q=...&sort=... — поиск по `title/author` (ILIKE).