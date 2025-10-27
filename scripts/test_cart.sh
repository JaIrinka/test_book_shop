#!/usr/bin/env bash
set -euo pipefail

# =========================
# ./scripts/test_cart.sh
# =========================
# параметры для локальной проверки
BASE_URL="http://localhost:8000"
USER_EMAIL="user@example.com"
USER_PASSWORD="user123"
AMOUNT1="2"
AMOUNT2="3"

# заголовки для запросов
hdr_json=(-H "Content-Type: application/json" -H "Accept: application/json")

# для красивого вывода сообщения
say() { printf "\n\033[1;36m%s\033[0m\n" "$*"; }

# формирую и отправляю курлы
req() {
  # $1: METHOD, $2: PATH, $3: DATA (optional), $4: TOKEN (optional)
  local method="$1" path="$2" data="${3:-}" token="${4:-}"
  local url="${BASE_URL}${path}"
  local auth=()
  # если токен есть - заполняем массив auth
  [[ -n "$token" ]] && auth=(-H "Authorization: Bearer ${token}")

  if [[ -n "$data" ]]; then
    set -x   # включить подробный вывод
    curl -sS -X "$method" "${url}" "${hdr_json[@]}" "${auth[@]}" -d "$data"
    set +x   # выключить после вызова
  else
    set -x   # включить подробный вывод
    curl -sS -X "$method" "${url}" "${hdr_json[@]}" "${auth[@]}"
    set +x   # выключить после вызова
  fi

}


chek_require() { command -v "$1" >/dev/null 2>&1 || { echo "Missing dependency: $1"; exit 1; }; }

main() {
  chek_require curl
  chek_require jq

  say "0) Healthcheck"
  req GET "/health" | jq .

  say "3.0) Логин"
  login_resp="$(req POST "/auth/login" "{\"email\":\"${USER_EMAIL}\",\"password\":\"${USER_PASSWORD}\"}" || true)"
  echo "$login_resp" | jq .
  TOKEN="$(echo "$login_resp" | jq -r '.access_token')"

  say "3.1) Берём любую книгу из каталога и запоминаем цену и айди"
  books_resp="$(req GET "/books?size=1")"
  echo "$books_resp" | jq .
  BOOK_ID="$(echo "$books_resp" | jq -r '.items[0].id')"
  PRICE="$(echo "$books_resp" | jq -r '.items[0].price')"
  [[ "$BOOK_ID" != "null" ]] || { echo "Не найдено ни одной книги"; exit 1; }

  say "3.2) Текущая корзина (пустая)"
  req GET "/cart" "" "$TOKEN" | jq .

  say "3.3) Добавляем в корзину book_id=${BOOK_ID}, amount=${AMOUNT1}"
  add_resp="$(req POST "/cart" "{\"book_id\":${BOOK_ID},\"amount\":${AMOUNT1}}" "$TOKEN")"
  echo "$add_resp" | jq .
  total_after_add="$(echo "$add_resp" | jq -r '.total_amount')"
  echo "   total_amount=${total_after_add}"
  
  say "3.4) Обновляем количество: amount=${AMOUNT2}"
  upd_resp="$(req PATCH "/cart/${BOOK_ID}" "{\"amount\":${AMOUNT2}}" "$TOKEN")"
  echo "$upd_resp" | jq .
  total_after_upd="$(echo "$upd_resp" | jq -r '.total_amount')"
  echo "   total_amount=${total_after_upd}"
  
  say "3.5) Удаляем позицию из корзины"
  del_resp="$(req DELETE "/cart/${BOOK_ID}" "" "$TOKEN")"
  echo "$del_resp" | jq .
  total_after_del="$(echo "$del_resp" | jq -r '.total_amount')"
  echo "   total_amount=${total_after_del}"

}

main "$@"