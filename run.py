"""Run the ODIS MVP application."""
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    print(f"""
    ===================================================================
    
       ODIS - Operational Data Intelligence Service                
       IC Workbench MVP                                            
                                                                   
       Starting server at http://localhost:{settings.PORT}                  
                                                                   
       - Web UI:      http://localhost:{settings.PORT}                      
       - API Docs:    http://localhost:{settings.PORT}/docs                 
       - ReDoc:       http://localhost:{settings.PORT}/redoc                
                                                                   
    ===================================================================
    """)
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
