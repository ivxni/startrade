"""
Simple start script without reload to see errors
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # No reload to see errors clearly
        log_level="info"
    )

