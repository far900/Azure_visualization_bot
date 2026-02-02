# import azure.functions as func
# from app.dummy_main import app as fastapi_app

# # This bridges Azure Functions and FastAPI
# import os
# conn= os.getenv("AZURE_MONITOR_CONNECTION_STRING")
# app = func.AsgiFunctionApp(
#     app=fastapi_app, 
#     http_auth_level=func.AuthLevel.ANONYMOUS
# )


import azure.functions as func

from app.main import app as fastapi_app



app = func.AsgiFunctionApp(
    app=fastapi_app,
    http_auth_level=func.AuthLevel.ANONYMOUS,
)