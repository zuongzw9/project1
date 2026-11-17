from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="SNH48 OSINT & Fan Hub API",
    version="1.0.0",
    description="Backend API for SNH48 OSINT data analytics, live stream archival, and user services."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "SNH48 OSINT API is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

