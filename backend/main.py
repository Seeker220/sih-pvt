from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="QS Mail Backend", 
    version="1.0.0",
    openapi_version="3.1.0",
    description="A secure quantum-safe mail system backend API",
    docs_url="/docs",
    redoc_url="/redoc",
    root_path="/api"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Backend is running"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to QS Mail Backend API"}

@app.get("/version")
async def version():

    return {"Version" : "1.0.112"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
