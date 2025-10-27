from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse

from app.db.session import init_db, SessionLocal
from app.db.seed import seed
from app.api.public import router as public_router
from app.api.auth import router as auth_router
from app.api.auth_backend import JWTAuthBackend
from app.api.admin_categories import router as admin_categories_router
from app.api.admin_books import router as admin_book_router
from app.api.cart import router as cart_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup ---
    init_db()
    db = SessionLocal()
    try:
        seed(db)
        yield
    finally:
        db.close()
    print("App shutdown complete")

app = FastAPI(lifespan=lifespan)


async def on_auth_error(request, exc):
    return JSONResponse({"detail": "Invalid authentication"}, status_code=401)


app.add_middleware(AuthenticationMiddleware, backend=JWTAuthBackend(), on_error=on_auth_error)


app.include_router(public_router)
app.include_router(auth_router)
app.include_router(admin_categories_router)
app.include_router(admin_book_router)
app.include_router(cart_router)
