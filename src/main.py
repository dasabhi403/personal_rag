"""
Main FastAPI application file.

To run this application, use the following command:
uvicorn src.main:app --reload
"""

from fastapi import FastAPI, Request, Depends, WebSocket, WebSocketDisconnect
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from src import auth
from src import rag

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    """
    Root endpoint. If the user is authenticated, redirect to the app.
    Otherwise, show the login page.
    """
    user = auth.get_current_user(request)
    if user:
        return RedirectResponse(url="/app")
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/login")
def login():
    """
    Redirects the user to the Google authentication page.
    """
    flow = auth.get_google_auth_flow()
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true'
    )
    return RedirectResponse(authorization_url)

@app.get("/auth/callback")
def auth_callback(request: Request):
    """
    Callback endpoint for Google OAuth.
    """
    flow = auth.get_google_auth_flow()
    flow.fetch_token(authorization_response=str(request.url))
    credentials = flow.credentials

    response = RedirectResponse(url="/app")
    response.set_cookie(
        key="session",
        value=auth.create_session_cookie(credentials),
        httponly=True
    )
    return response

@app.get("/logout")
def logout():
    """
    Clears the session cookie and logs the user out.
    """
    response = RedirectResponse(url="/")
    response.delete_cookie("session")
    return response

@app.get("/app", response_class=HTMLResponse)
def get_app(request: Request, current_user: dict = Depends(auth.get_current_user)):
    """
    The main application page, only accessible to authenticated users.
    """
    if not current_user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("chat.html", {"request": request})

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    The WebSocket endpoint for the chat.
    """
    await websocket.accept()
    user = auth.get_current_user_ws(websocket)
    if not user:
        await websocket.close(code=4001, reason="Authentication failed")
        return

    try:
        while True:
            data = await websocket.receive_text()
            # Send a "thinking" message
            await websocket.send_text("Bot: Thinking...")

            # Get the answer from the RAG chain
            answer = rag.query_rag(data)

            # Send the final answer
            await websocket.send_text(f"Bot: {answer}")

    except WebSocketDisconnect:
        print("Client disconnected")
