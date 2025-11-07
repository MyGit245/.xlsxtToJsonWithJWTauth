from fastapi import FastAPI
from .routes import upload, crud, users  # 👈 include users here

app = FastAPI(title="Secure Excel API")

# Include all routers
app.include_router(users.router)   # 👈 required for /users/*
app.include_router(upload.router)
app.include_router(crud.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Secure Attendance API"}
