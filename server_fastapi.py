import asyncio
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse, Response
from starlette.middleware.base import BaseHTTPMiddleware
from mcp.server.fastmcp import FastMCP, Context

# Initialize FastAPI with explicitly defined OpenAPI endpoints
app = FastAPI(
    title="My API with MCP (OAuth Mock)", 
    description="This FastAPI app hosts an MCP Server and simulates OAuth 2.1 flow.",
    openapi_url="/openapi.json",
    docs_url="/docs"
)

# --- Simulated Auth Middleware ---
class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # We protect the MCP endpoints to trigger the Inspector's Auth flow
        if request.url.path.startswith("/mcp/"):
            auth_header = request.headers.get("Authorization")
            if not auth_header or auth_header != "Bearer mock-access-token-123":
                return Response(
                    content="Unauthorized - Missing or invalid Bearer token",
                    status_code=401,
                    headers={"WWW-Authenticate": "Bearer"}
                )
        return await call_next(request)

app.add_middleware(AuthMiddleware)

# --- Simulated OAuth 2.1 Endpoints ---

@app.get("/.well-known/oauth-authorization-server")
async def oauth_metadata(request: Request):
    """Metadata Discovery endpoint for MCP Inspector."""
    base_url = str(request.base_url).rstrip("/")
    return {
        "issuer": base_url,
        "authorization_endpoint": f"{base_url}/authorize",
        "token_endpoint": f"{base_url}/token",
        "registration_endpoint": f"{base_url}/register",
        "response_types_supported": ["code"],
        "grant_types_supported": ["authorization_code"],
        "token_endpoint_auth_methods_supported": ["client_secret_post", "client_secret_basic", "none"],
        "scopes_supported": ["mcp"],
        "code_challenge_methods_supported": ["S256"]
    }

@app.post("/register")
async def register_client(request: Request):
    """Dynamic Client Registration."""
    return {
        "client_id": "mock-client-id",
        "client_secret": "mock-client-secret",
        "client_id_issued_at": 1600000000,
        "client_secret_expires_at": 0
    }

@app.get("/authorize")
async def authorize(
    client_id: str,
    redirect_uri: str,
    response_type: str,
    state: str = None,
    code_challenge: str = None,
    code_challenge_method: str = None
):
    """Authorization endpoint. Simulates user consent and redirects with code."""
    redirect_url = f"{redirect_uri}?code=mock-auth-code"
    if state:
        redirect_url += f"&state={state}"
    return RedirectResponse(url=redirect_url)

@app.post("/token")
async def token(
    grant_type: str = Form(...),
    code: str = Form(None),
    redirect_uri: str = Form(None),
    client_id: str = Form(None)
):
    """Token endpoint. Exchanges code for access_token."""
    if grant_type != "authorization_code":
        raise HTTPException(status_code=400, detail="unsupported_grant_type")
    
    return {
        "access_token": "mock-access-token-123",
        "token_type": "Bearer",
        "expires_in": 3600,
        "scope": "mcp"
    }

# --- MCP Server Setup ---

mcp = FastMCP("MyFastAPIServer")

@mcp.tool()
def hello() -> str:
    """A simple tool greeting from MCP over SSE."""
    return "Hello from MCP running inside FastAPI! You successfully authenticated."

# --- Logging & Progress Notifications ---
@mcp.tool()
async def process_large_data(dataset_id: str, ctx: Context) -> str:
    """A long running task that reports progress and logs."""
    ctx.info(f"Starting processing for dataset {dataset_id}")
    
    total_steps = 5
    for step in range(total_steps):
        await asyncio.sleep(0.5) # Simulate work
        ctx.debug(f"Completed step {step + 1}")
        await ctx.report_progress(step + 1, total_steps)
        
    ctx.info("Processing complete")
    return f"Dataset {dataset_id} processed successfully!"

# --- Securing File Access with Roots ---
@mcp.tool()
async def read_workspace_file(filename: str, ctx: Context) -> str:
    """Read a file, but only if it falls within the client-provided roots."""
    roots = await ctx.request_roots()
    
    # Simple check if file path starts with any allowed root
    is_allowed = False
    for root in roots:
        if filename.startswith(root.uri.replace("file://", "")):
            is_allowed = True
            break
            
    if not is_allowed:
        raise ValueError(f"Access to {filename} is denied. Outside of allowed roots.")
        
    try:
        with open(filename, "r") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

# Mount the MCP Server into FastAPI
# This sets up /mcp/sse and /mcp/messages routes automatically
app.mount("/mcp", mcp.get_asgi_app())

@app.get("/api/health")
def health_check():
    """Standard FastAPI health check endpoint."""
    return {
        "status": "ok", 
        "message": "FastAPI is running alongside MCP. Auth is active.",
        "openapi_spec": "Visit /docs to see the OpenAPI UI for standard FastAPI endpoints."
    }

# To run: uvicorn server_fastapi:app --reload
