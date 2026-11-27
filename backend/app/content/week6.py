from .schema import L, Q

BACKEND = ["Backend", "HTTP"]
FASTAPI = ["Backend", "FastAPI"]
DATA = ["Backend", "SQL", "SQLAlchemy"]
SECURITY = ["Backend", "Security"]
TESTING = ["Backend", "Testing"]

DAYS = [
    L(
        day=31,
        week=6,
        title="HTTP and REST: how the web talks",
        goal="Read and reason about HTTP requests, responses, methods and status codes.",
        objectives=[
            "Describe the request/response cycle",
            "Choose the right HTTP method and status code",
            "Explain statelessness, headers and idempotency",
            "Design resource-oriented REST endpoints",
        ],
        concept=(
            "**HTTP** is the text protocol browsers and servers use to exchange messages. A client sends a *request* with a method, "
            "a path, headers and an optional body. The server sends a *response* with a status code, headers and an optional body. "
            "**REST** is a set of conventions for exposing *resources* (nouns such as `/lessons/12`) and acting on them with standard methods "
            "(`GET` read, `POST` create, `PUT` replace, `PATCH` update, `DELETE` remove). HTTP is **stateless**: each request must carry everything "
            "the server needs, which is why authentication travels in a header such as `Authorization: Bearer <token>`."
        ),
        why=(
            "Every AI product you will build is ultimately an HTTP service. The frontend, the mobile app, the AI agent and the payment provider all speak "
            "HTTP. If you cannot read a request and predict a status code, you cannot debug a failing integration, design a clean API, or explain why "
            "a retry created two payments instead of one."
        ),
        real_world=(
            "When you ask an AI tutor a question, the browser sends `POST /api/mentor/messages` with JSON. The backend validates the token, stores the "
            "message, calls an LLM provider, and returns `201 Created` with the reply. A dashboard refresh sends `GET /api/dashboard` and expects `200 OK`. "
            "A missing lesson returns `404 Not Found`. Rate-limited users receive `429 Too Many Requests` with a `Retry-After` header."
        ),
        analogy=(
            "Think of a restaurant. The menu is the API documentation. Your order is a request: the dish (path), how you want it (method), and special "
            "instructions (headers/body). The waiter returns a plate (response body) and a status: served (200), created fresh (201), you ordered something "
            "that does not exist (404), or the kitchen is overloaded (503). The waiter does not remember you between visits — that is statelessness — so "
            "your table number (token) must be on every order."
        ),
        mechanics=[
            "The client opens a TCP/TLS connection and writes a request line: `METHOD /path?query HTTP/1.1`.",
            "Headers follow, one per line: `Host`, `Authorization`, `Content-Type`, `Accept`.",
            "A blank line separates headers from the optional body (JSON, form data, file bytes).",
            "The server routes the request, runs application logic, and picks a status code.",
            "The response returns status, headers (`Content-Type`, `Cache-Control`) and a body.",
            "The connection may be reused; the server keeps no memory of the previous request.",
        ],
        syntax='''GET /api/lessons/12?include=questions HTTP/1.1
Host: api.aiengineer60.dev
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...
Accept: application/json

HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: no-store

{"id": 12, "title": "Dictionaries", "questions": []}''',
        syntax_note=(
            "Status code families: **2xx** success, **3xx** redirect, **4xx** the client made a mistake, **5xx** the server failed. "
            "`GET`, `PUT` and `DELETE` should be *idempotent* — repeating them must not create extra side effects. `POST` is not idempotent, "
            "which is why payment APIs accept an idempotency key. Use nouns in paths (`/projects/7`), not verbs (`/getProject?id=7`)."
        ),
        example_title="inspecting a request and response without a network",
        example_code='''from urllib.parse import urlencode, urlparse, parse_qs

# 1. Build a request the way a client library would.
params = {"include": "questions", "limit": 5}
path = "/api/lessons/12?" + urlencode(params)
request_line = f"GET {path} HTTP/1.1"
headers = {
    "Host": "api.aiengineer60.dev",
    "Authorization": "Bearer demo-token",
    "Accept": "application/json",
}
print(request_line)
for key, value in headers.items():
    print(f"{key}: {value}")

# 2. Parse the path the way a server router would.
parsed = urlparse(path)
relative = parsed.path.removeprefix("/api/")
segments = [part for part in relative.split("/") if part]
print("resource:", segments[0])
print("resource id:", int(segments[1]))
print("filters:", parse_qs(parsed.query))

# 3. Map outcomes to status codes.
def status_for(found: bool, authorized: bool) -> int:
    if not authorized:
        return 401
    if not found:
        return 404
    return 200

print("ok:", status_for(True, True))
print("missing:", status_for(False, True))
print("anonymous:", status_for(True, False))''',
        line_by_line=[
            "We import small standard-library helpers so the example needs no server.",
            "`params` holds query-string filters: include questions, limit to five.",
            "`urlencode` turns the dictionary into `include=questions&limit=5` with correct escaping.",
            "The request line places the method, path and query together — exactly what a browser sends.",
            "A dictionary models headers; real clients attach auth, content type and accepted formats.",
            "`urlparse` splits the URL into path and query so a router can inspect it.",
            "Splitting the path on `/` yields `api`, `lessons`, `12`; segment 1 is the resource id.",
            "`parse_qs` converts the query string back into a dictionary of lists.",
            "The helper encodes the decision table: authorization first (401), then existence (404), then success (200).",
        ],
        output='''GET /api/lessons/12?include=questions&limit=5 HTTP/1.1
Host: api.aiengineer60.dev
Authorization: Bearer demo-token
Accept: application/json
resource: lessons
resource id: 12
filters: {'include': ['questions'], 'limit': ['5']}
ok: 200
missing: 404
anonymous: 401''',
        example_note=(
            "The path is stripped of the `/api` prefix before routing, exactly as a mounted router does. Without that step the first segment "
            "would be `api` and every lookup would fail. Prefix handling is a common source of 404s in real deployments."
        ),
        mistakes=[
            ("Using GET for changes", "Search engines, proxies and browsers may prefetch or retry a GET, silently mutating data.", "Use POST/PUT/PATCH/DELETE for writes; keep GET safe and cacheable."),
            ("Returning 200 for every error", "Clients cannot distinguish success from failure and will cache or display broken data.", "Return 400/401/403/404/409/422/429/500 with a JSON error body."),
            ("Putting the token in the URL", "URLs are logged by proxies, stored in browser history and leaked in Referer headers.", "Send credentials in the Authorization header over HTTPS."),
            ("Designing verb-based paths", "`/createUser`, `/deleteUser` sprawl and ignore HTTP semantics.", "Model resources: `POST /users`, `DELETE /users/7`."),
        ],
        debug=(
            '''POST /api/submissions HTTP/1.1
Content-Type: application/json

{"code": "print(2+2)"}

# The client retried after a timeout and now sees:
HTTP/1.1 201 Created
{"id": 91, "status": "queued"}
HTTP/1.1 201 Created
{"id": 92, "status": "queued"}''',
            "Two submissions were created for one click.",
            "The client timed out waiting for a response and retried. Because POST is not idempotent, the server created a second row. "
            "Network failures are ambiguous: the request may have succeeded even though the response was lost.",
            "Accept an `Idempotency-Key` header, store it with the created row, and return the original result on retry. Alternatively expose a "
            "client-generated unique submission id and enforce a unique constraint.",
        ),
        practice=(
            "Design the endpoint table for a document-intelligence API. Cover uploading a document, listing documents, reading one, deleting one, "
            "and asking a question about one. For each endpoint give method, path, success status, likely error statuses and whether it is idempotent.",
            '''endpoints = [
    # {"method": "POST", "path": "/api/documents", "success": 201, "idempotent": False},
]

for endpoint in endpoints:
    print(endpoint)
''',
            [
                "Upload is a create: POST on the collection, 201, not idempotent.",
                "Reading one resource is GET with 200 or 404.",
                "Delete is idempotent in effect: a second delete may return 404 or 204.",
                "Asking a question creates a message: POST on a sub-collection.",
            ],
            "A five-row table that a teammate could implement without asking you follow-up questions.",
        ),
        summary=[
            "HTTP is a stateless request/response protocol built on methods, headers and status codes.",
            "REST models nouns as paths and actions as methods.",
            "Use 2xx/4xx/5xx codes to communicate outcomes honestly.",
            "Idempotency makes retries safe for writes.",
            "Authentication belongs in headers, never in URLs.",
        ],
        assignment=(
            "Write a one-page API contract for a personal finance tracker: list the resources, endpoints, request/response JSON, status codes and "
            "idempotency strategy. Then send three real requests to any public API with `curl` or Python `httpx` and annotate every header and status code."
        ),
        questions=[
            Q("mcq", "Which method should create a new document resource?", options=["GET", "POST", "DELETE", "HEAD"], correct=1, explanation="POST on a collection creates a subordinate resource and returns 201 Created with a Location header.", concept="http methods", anchor=0),
            Q("mcq", "A valid token is supplied for a lesson that does not exist. Which status is most accurate?", options=["401 Unauthorized", "403 Forbidden", "404 Not Found", "500 Internal Server Error"], correct=2, explanation="Authentication succeeded, so 401/403 are wrong. The addressed resource is missing, so 404 is correct.", concept="status codes", anchor=5, difficulty="medium"),
            Q("short_answer", "Why must `GET` and `PUT` be idempotent?", accept=["so retries do not create duplicate side effects", "repeating the request has the same effect as sending it once", "because clients and proxies may retry them safely"], keywords=["retry", "same effect"], explanation="Networks retry requests. Idempotent methods guarantee repeated calls leave the server in the same state as a single call.", concept="idempotency", anchor=3),
            Q("find_error", "What is wrong with `GET /api/users/5/delete`?", options=["GET cannot carry a path", "it uses a verb and performs a destructive action through a safe method", "users cannot be deleted", "the id must be a string"], correct=1, explanation="DELETE /api/users/5 expresses the intent; destructive actions must not ride on a safe, cacheable method.", concept="rest design", anchor=2),
            Q("predict_output", "What does this print?\n\n```python\nfrom urllib.parse import urlencode\nprint(urlencode({'q': 'rag pipelines', 'page': 2}))\n```", options=["q=rag pipelines&page=2", "q=rag+pipelines&page=2", "{'q': 'rag pipelines'}", "q%3Drag%20pipelines"], correct=1, explanation="urlencode uses `+` for spaces in query strings and joins key=value pairs with `&`.", concept="query strings", anchor=8),
        ],
        skills=BACKEND,
    ),
    L(
        day=32,
        week=6,
        title="FastAPI fundamentals: routes, parameters and validation",
        goal="Build and test a typed FastAPI service with path, query and body parameters.",
        objectives=[
            "Create an app and register routes",
            "Use path, query and body parameters",
            "Return typed responses and raise HTTPException",
            "Test endpoints without starting a server",
        ],
        concept=(
            "**FastAPI** is a Python web framework built on **Starlette** (networking) and **Pydantic** (validation). You declare a function, decorate it with "
            "`@app.get(...)` or `@app.post(...)`, and annotate its parameters. FastAPI reads the annotations to decide where each value comes from: a parameter "
            "named in the path template is a **path parameter**, a singular type is a **query parameter**, and a Pydantic model is a **JSON body**. It then "
            "validates, converts and documents everything automatically, returning `422 Unprocessable Entity` when the client sends bad input. "
            "Responses are generated from your return value (dicts become JSON) and errors from `HTTPException`."
        ),
        why=(
            "Hand-written request parsing is where security bugs live: unvalidated integers become string comparisons, missing fields crash deep in business logic, "
            "and undocumented behavior breaks clients. FastAPI makes the type signature the contract, so invalid requests are rejected at the boundary before "
            "they reach your database or your LLM prompt."
        ),
        real_world=(
            "A learning platform exposes `/api/lessons/{day}`, `/api/progress?week=3` and `POST /api/mentor/messages`. The generated OpenAPI schema powers the "
            "frontend's typed client and the `/docs` page. The same pattern underlies most production Python AI services: validate input, call the model or database, "
            "return a typed response."
        ),
        analogy=(
            "A factory reception desk. The path is the department you are visiting, the query string is optional preferences, and the body is the parcel you hand over. "
            "The receptionist (Pydantic) opens the parcel, checks it against the manifest, and rejects it at the desk if it does not match — rather than letting a "
            "broken parcel explode on the assembly line."
        ),
        mechanics=[
            "Create `app = FastAPI()`.",
            "Decorate functions with the method and path, e.g. `@app.get('/lessons/{day}')`.",
            "Annotate parameters; FastAPI resolves path, query and body automatically.",
            "Raise `HTTPException(status_code=..., detail=...)` for expected failures.",
            "Declare `response_model` or return type annotations to filter sensitive fields.",
            "Run with `uvicorn app:app --reload`, or test with `TestClient(app)`.",
        ],
        syntax='''from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="AI Engineer 60 API")

@app.get("/lessons/{day}")
def read_lesson(day: int, include: str = Query(default="summary")):
    if day < 1 or day > 45:
        raise HTTPException(status_code=404, detail="Day out of range")
    return {"day": day, "include": include}

@app.post("/solutions", status_code=201)
def submit_solution(payload: dict):
    return {"received": payload}''',
        syntax_note=(
            "Order matters in function signatures: parameters with defaults must come after required ones. Use `Query(...)` for validation such as "
            "`ge=1, le=45`, `Path(...)` for path constraints, and Pydantic models for bodies. Never trust a type annotation alone for security — "
            "it converts types, but your authorization rules still need explicit checks."
        ),
        example_title="a lesson service tested in-process",
        example_code='''from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

LESSONS = {
    1: {"title": "Variables", "minutes": 45, "published": True},
    2: {"title": "Loops", "minutes": 60, "published": True},
    3: {"title": "Draft notes", "minutes": 30, "published": False},
}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/lessons/{day}")
def get_lesson(day: int):
    lesson = LESSONS.get(day)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return {"day": day, **lesson}

@app.get("/lessons")
def list_lessons(published: bool = True):
    return [
        {"day": day, **lesson}
        for day, lesson in LESSONS.items()
        if lesson["published"] == published
    ]

client = TestClient(app)
print(client.get("/health").json())
print(client.get("/lessons/2").json())
print(client.get("/lessons/99").status_code)
print(client.get("/lessons/99").json())
print(client.get("/lessons?published=false").json())
print(client.get("/lessons/abc").status_code)''',
        line_by_line=[
            "Import the framework and its test client; no network or uvicorn is required.",
            "`LESSONS` stands in for a database so the example stays deterministic.",
            "`/health` returns a plain dictionary; FastAPI serialises it as JSON with status 200.",
            "The `{day}` placeholder and `day: int` annotation form a path parameter.",
            "`dict.get` returns `None` for missing keys, which we translate into a 404.",
            "`{**lesson}` merges the stored fields into the response alongside the day.",
            "`published: bool = True` becomes a query parameter with a default.",
            "The list comprehension filters lessons by publication state.",
            "`TestClient` calls the ASGI app directly, so tests are fast and hermetic.",
            "Requesting a non-integer path is rejected by validation before our function runs.",
        ],
        output='''{'status': 'ok'}
{'day': 2, 'title': 'Loops', 'minutes': 60, 'published': True}
404
{'detail': 'Lesson not found'}
[{'day': 3, 'title': 'Draft notes', 'minutes': 30, 'published': False}]
422''',
        example_note=(
            "The final call returns 422, not 404 or a crash: FastAPI rejected `abc` because the path parameter is typed as `int`. "
            "This boundary validation is the main reason to use the framework."
        ),
        mistakes=[
            ("Returning ORM objects directly", "They may include password hashes or trigger lazy-loading errors during serialisation.", "Return Pydantic models or an explicit dict with `response_model`."),
            ("Doing validation inside the handler", "Invalid data reaches business logic and error responses become inconsistent.", "Annotate types, use `Query(ge=..., le=...)` and Pydantic models so bad input is rejected first."),
            ("Blocking calls in `async def`", "A synchronous database or HTTP call inside an async handler blocks the event loop for every user.", "Use sync `def` handlers for blocking work, or await async clients."),
            ("Placing auth checks only in the UI", "Anyone can call the API directly with curl.", "Enforce identity and ownership on the server for every request."),
        ],
        debug=(
            '''from fastapi import FastAPI

app = FastAPI()

@app.get("/lessons/{day}")
def get_lesson(day: int, include_questions: bool = False, week: int):
    return {"day": day, "week": week, "questions": include_questions}''',
            "SyntaxError: non-default argument follows default argument",
            "Python evaluates the signature left to right. `include_questions` has a default, so the later required parameter `week` is illegal. "
            "FastAPI never starts because the module cannot be imported.",
            "Reorder to put required parameters first, or give `week` a default: `def get_lesson(day: int, week: int, include_questions: bool = False)`.",
        ),
        practice=(
            "Build a FastAPI service with `/health`, `GET /lessons/{day}` returning 404 outside 1–45, `GET /lessons?week=` filtering by week, and "
            "`POST /notes` accepting a JSON body with `day` and `text`. Test every success and failure path with `TestClient` and print status codes.",
            '''from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

# TODO: add routes, then test them
client = TestClient(app)
''',
            [
                "Use a module-level list or dict as the in-memory store.",
                "A path and a query route for the same prefix can coexist; order specific paths first.",
                "Assert both the status code and the parsed JSON.",
                "For POST, send `json={...}` and set `status_code=201` on the decorator.",
            ],
            "Prints 200, 404, 200 with filtered results, 201 and 422 for a malformed body.",
        ),
        summary=[
            "FastAPI derives request parsing from type annotations.",
            "Path, query and body parameters are distinguished by their position and type.",
            "`HTTPException` produces clean error responses.",
            "`TestClient` tests endpoints in-process.",
            "Validation at the boundary protects everything downstream.",
        ],
        assignment=(
            "Extend the lesson service with `GET /lessons` supporting `week` and `published` filters plus pagination (`limit`, `offset`). "
            "Add a `/search` endpoint that validates a non-empty query of at most 80 characters. Write at least eight TestClient assertions covering "
            "happy paths and validation failures."
        ),
        questions=[
            Q("mcq", "In `def read(day: int, week: int = 1)`, where does `week` come from?", options=["The path", "The JSON body", "The query string", "A header"], correct=2, explanation="A scalar parameter not present in the path template and with a default is read from the query string.", concept="parameters", anchor=3),
            Q("predict_output", "What status does this return for `/lessons/abc`?\n\n```python\n@app.get('/lessons/{day}')\ndef get_lesson(day: int):\n    return {'day': day}\n```", options=["200", "400", "404", "422"], correct=3, explanation="FastAPI's validation layer cannot convert `abc` to int and returns 422 before the handler runs.", concept="validation", anchor=5),
            Q("short_answer", "Why should you declare a `response_model` or return type?", accept=["to filter fields and prevent leaking sensitive data", "it documents and validates the output shape", "so password hashes are not serialised"], keywords=["filter", "sensitive"], explanation="Return types validate output and strip fields that are not declared, such as password hashes.", concept="response models", anchor=6),
            Q("find_error", "Which handler will hurt concurrency most?", options=["A sync `def` that calls a blocking DB client", "An async handler awaiting an async DB client", "A handler returning a dict", "A handler raising HTTPException"], correct=0, explanation="Synchronous handlers run in a worker thread, so blocking is contained. A blocking call inside `async def` freezes the event loop.", concept="async", anchor=4, difficulty="medium"),
            Q("true_false", "`TestClient` requires you to start uvicorn on a port first.", options=["True", "False"], correct=1, explanation="TestClient calls the ASGI application directly in-process; no server or port is needed.", concept="testing", anchor=8),
        ],
        skills=FASTAPI,
    ),
    L(
        day=33,
        week=6,
        title="CRUD with Pydantic: contracts, validation and errors",
        goal="Design a validated create/read/update/delete API with clean error handling.",
        objectives=[
            "Model request and response schemas separately",
            "Add field constraints and custom validators",
            "Return correct status codes for create, update and delete",
            "Handle conflicts and not-found cases explicitly",
        ],
        concept=(
            "**CRUD** means Create, Read, Update, Delete. In a typed API each operation gets its own schema: `LessonCreate` for input, "
            "`LessonRead` for output, `LessonUpdate` for partial changes. **Pydantic** models validate types, ranges, lengths and cross-field rules, "
            "and serialise safely. Using separate models prevents clients from setting server-controlled fields such as `id`, `owner_id` or `created_at`, "
            "and prevents secrets from leaking in responses. Correct status codes complete the contract: `201` create, `200` read/update, `204` delete, "
            "`404` missing, `409` conflict, `422` invalid payload."
        ),
        why=(
            "Most API bugs are contract bugs: the client sends `score: \"90\"`, the server stores it as text, and sorting breaks. Or the client PATCHes "
            "`owner_id` and takes over another user's data. Explicit schemas plus ownership checks close both holes. They also give the AI tutor reliable, "
            "structured data instead of guessing at free-form payloads."
        ),
        real_world=(
            "Every product surface follows this pattern: a task tracker creates tasks and toggles completion; a learning platform records progress; "
            "a RAG admin console uploads documents and edits metadata. The same schema discipline keeps mobile, web and agent clients consistent."
        ),
        analogy=(
            "A customs checkpoint. The create form is the declaration: every field is checked, forbidden items are refused, and the officer stamps it `201`. "
            "The response is the receipt: it lists what was accepted but never your private passport number. An update is an amendment form; a conflict "
            "means someone else already changed the record."
        ),
        mechanics=[
            "Define `Base` fields shared by all schemas.",
            "Subclass for `Create` (required inputs), `Update` (all optional) and `Read` (server fields added).",
            "Use `Field(...)` for constraints: `min_length`, `ge`, `le`, `pattern`.",
            "Add `@field_validator` for normalisation and cross-field checks.",
            "In the handler, check existence (404) and ownership (403) before writing.",
            "Return 201 on create, 204 with no body on delete, and 409 for duplicates.",
        ],
        syntax='''from pydantic import BaseModel, Field, field_validator

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    priority: int = Field(default=2, ge=1, le=3)
    tags: list[str] = Field(default_factory=list, max_length=8)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("title cannot be blank")
        return value''',
        syntax_note=(
            "Use `model_config = ConfigDict(extra='forbid')` to reject unknown keys instead of silently ignoring them. "
            "For partial updates, use `model_dump(exclude_unset=True)` so an omitted field means 'leave unchanged', not 'set to None'. "
            "Never reuse the database model as the API input model."
        ),
        example_title="a validated task endpoint",
        example_code='''from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI()
TASKS: dict[int, dict] = {}
NEXT_ID = 1

class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=120)
    priority: int = Field(default=2, ge=1, le=3)

    @field_validator("title")
    @classmethod
    def clean(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("title cannot be blank")
        return value

class TaskRead(TaskCreate):
    id: int
    done: bool = False

@app.post("/tasks", response_model=TaskRead, status_code=201)
def create_task(payload: TaskCreate):
    global NEXT_ID
    for task in TASKS.values():
        if task["title"].lower() == payload.title.lower():
            raise HTTPException(status_code=409, detail="Task already exists")
    task = {"id": NEXT_ID, "done": False, **payload.model_dump()}
    TASKS[NEXT_ID] = task
    NEXT_ID += 1
    return task

@app.patch("/tasks/{task_id}", response_model=TaskRead)
def update_task(task_id: int, done: bool):
    task = TASKS.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    task["done"] = done
    return task

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if TASKS.pop(task_id, None) is None:
        raise HTTPException(status_code=404, detail="Task not found")

client = TestClient(app)
print(client.post("/tasks", json={"title": "  Review   RAG notes "}).json())
print(client.post("/tasks", json={"title": "review rag notes"}).status_code)
print(client.post("/tasks", json={"title": "x" * 200}).status_code)
print(client.post("/tasks", json={"title": "ok", "owner_id": 9}).status_code)
print(client.patch("/tasks/1?done=true").json())
print(client.delete("/tasks/1").status_code)''',
        line_by_line=[
            "An in-memory dictionary keeps the example runnable and deterministic.",
            "`extra='forbid'` turns unknown fields such as `owner_id` into validation errors.",
            "`Field` enforces length and the 1–3 priority range at the boundary.",
            "The validator collapses internal whitespace and rejects an all-blank title.",
            "`TaskRead` extends the create schema with server-controlled fields.",
            "`response_model` guarantees only declared fields leave the server.",
            "Creating checks for a duplicate before allocating an id and returns 201.",
            "`model_dump()` converts validated input into a plain dictionary.",
            "The PATCH handler reads a query flag and returns 404 for a missing id.",
            "DELETE returns 204 with an empty body, or 404 when nothing was removed.",
        ],
        output='''{'title': 'Review RAG notes', 'priority': 2, 'id': 1, 'done': False}
409
422
422
{'title': 'Review RAG notes', 'priority': 2, 'id': 1, 'done': True}
204''',
        example_note=(
            "Both validation failures return 422 with a detailed `detail` array naming the offending field. The duplicate returns 409 because the payload "
            "was valid but conflicts with existing state — a distinction clients rely on."
        ),
        mistakes=[
            ("Trusting client-supplied ids or owner ids", "A user can update or claim another user's record.", "Take identity from the authenticated token; ignore or forbid ownership fields in input."),
            ("Using PUT semantics for partial updates", "Omitted fields get wiped because PUT replaces the whole resource.", "Use PATCH with `exclude_unset=True`, or send a complete representation with PUT."),
            ("Returning the ORM object on delete", "A 204 response must have no body; some frameworks raise an error.", "Return `None` with `status_code=204`."),
            ("Validating only in the frontend", "The API is directly reachable, so validation is bypassed.", "Duplicate every critical constraint in Pydantic and the database."),
        ],
        debug=(
            '''@app.patch("/tasks/{task_id}")
def patch_task(task_id: int, payload: TaskUpdate):
    task = TASKS[task_id]          # KeyError -> 500
    data = payload.model_dump()     # includes None for omitted fields
    task.update(data)
    return task''',
            "KeyError: 42\n(500 Internal Server Error, and unrelated fields became null)",
            "Two bugs. Indexing the dictionary raises `KeyError` for a missing id, which the client sees as a server fault. "
            "`model_dump()` includes fields the client never sent, so omitted values overwrite existing data with `None`.",
            "Use `TASKS.get(task_id)` and raise `HTTPException(404)` when it is `None`. Call `payload.model_dump(exclude_unset=True)` "
            "and only then update the stored record.",
        ),
        practice=(
            "Implement CRUD for `documents` with fields `title` (1–120 chars), `content` (max 5000), `tags` (max 5) and server fields "
            "`id`, `owner_id`, `created_at`. Add duplicate-title detection, partial update, delete, and a list endpoint with pagination. "
            "Write tests for 201, 409, 404, 204 and 422.",
            '''from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# TODO: create schemas and routes
''',
            [
                "Share a base model and subclass for create/read/update.",
                "Use `Field(default_factory=list, max_length=5)` for tags.",
                "`exclude_unset=True` is the key to safe PATCH.",
                "Return 204 with no return value for delete.",
            ],
            "All six status codes appear in your test output and stored data is unchanged by invalid requests.",
        ),
        summary=[
            "Separate input and output schemas protect server-controlled fields.",
            "Pydantic enforces types, ranges, lengths and custom rules at the boundary.",
            "Use 201/204/404/409/422 precisely.",
            "PATCH uses `exclude_unset` for true partial updates.",
            "Ownership must be enforced on the server, never trusted from the client.",
        ],
        assignment=(
            "Add a `tags` filter and a `q` text search to the document list endpoint, with validated pagination. Then write a table mapping each "
            "operation to its success code, error codes and idempotency behaviour. Commit the tests alongside the code."
        ),
        questions=[
            Q("mcq", "Why use a separate `Create` schema instead of accepting the database model?", options=["It is shorter", "It blocks clients from setting server-controlled fields", "FastAPI requires it", "It improves database speed"], correct=1, explanation="Separate schemas prevent mass-assignment of ids, ownership and timestamps, and avoid leaking secrets.", concept="schema design", anchor=1),
            Q("predict_output", "What status is returned?\n\n```python\nclient.post('/tasks', json={'title': ''})\n```\nwith `title: str = Field(min_length=1)`", options=["200", "201", "409", "422"], correct=3, explanation="The payload is structurally valid JSON but violates a field constraint, so validation returns 422.", concept="validation errors", anchor=5),
            Q("short_answer", "What does `model_dump(exclude_unset=True)` change in a PATCH handler?", accept=["it only includes fields the client actually sent", "omitted fields are not written", "it enables partial updates without nulling fields"], keywords=["omitted", "partial"], explanation="By default omitted fields appear as None; excluding unset fields leaves existing values untouched.", concept="partial update", anchor=4),
            Q("find_error", "A user PATCHes `{\"owner_id\": 99}` and gains access to another record. What is the root cause?", options=["PATCH is unsafe", "the input schema allowed an ownership field and the server trusted it", "the database had no index", "the token expired"], correct=1, explanation="Mass assignment of ownership fields is the vulnerability; identity must come from the token.", concept="authorization", anchor=2, difficulty="medium"),
            Q("true_false", "A DELETE for an already-missing resource should return 500.", options=["True", "False"], correct=1, explanation="Missing resources are a client-visible condition: return 404 (or 204 if you choose delete-idempotent semantics).", concept="status codes", anchor=8),
        ],
        skills=FASTAPI,
    ),
    L(
        day=34,
        week=6,
        title="PostgreSQL and SQLAlchemy: persistent relational models",
        goal="Model related tables with SQLAlchemy and query them safely in transactions.",
        objectives=[
            "Define ORM models with keys and relationships",
            "Open sessions and commit transactions",
            "Query, filter and aggregate with SQLAlchemy 2.0",
            "Avoid N+1 queries and unsafe string SQL",
        ],
        concept=(
            "**SQLAlchemy** maps Python classes to relational tables. A class inheriting `DeclarativeBase` becomes a table; `Mapped[...]` annotations "
            "become typed columns; `ForeignKey` and `relationship` express links. Reads and writes happen inside a **Session**, which tracks pending "
            "changes and flushes them on `commit()`. **PostgreSQL** is the production database: it enforces types, unique and foreign-key constraints, "
            "handles concurrent transactions with MVCC, and offers indexes plus extensions such as `pgvector`. The same ORM code targets SQLite for local "
            "development and PostgreSQL through a URL such as `postgresql+psycopg://user:pass@host/db`."
        ),
        why=(
            "In-memory dictionaries vanish on restart and cannot enforce consistency. A database gives you durability, concurrency control and constraints "
            "that hold even when two requests arrive at once. For AI systems it is also your source of truth for documents, chunks, embeddings and user "
            "progress — retrieval quality depends on correct relational structure."
        ),
        real_world=(
            "A RAG platform stores `users → documents → chunks → embeddings`, with foreign keys so deleting a document cascades to its chunks. "
            "Progress tracking stores one row per user per lesson with a unique constraint, which makes double-submissions harmless. "
            "Analytics aggregates these tables instead of recomputing from logs."
        ),
        analogy=(
            "A filing cabinet with strict rules. Each drawer is a table, each folder a row, and the label on the folder is the primary key. "
            "A cross-reference slip (foreign key) says 'this document belongs to user 7' and the cabinet refuses to file it if user 7 does not exist. "
            "A transaction is a clerk who either files the whole batch or nothing at all."
        ),
        mechanics=[
            "Create an engine from `DATABASE_URL`; it manages a connection pool.",
            "Define models on a shared `Base`, with `mapped_column` and `Mapped` types.",
            "Call `Base.metadata.create_all(engine)` in development or Alembic in production.",
            "Open `with Session(engine) as session:` for a unit of work.",
            "Add objects, then `session.commit()`; refresh if you need database defaults.",
            "Query with `select(Model).where(...)` and execute scalars.",
            "Use `selectinload` or joins to fetch relationships in bulk.",
        ],
        syntax='''from sqlalchemy import ForeignKey, String, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    documents: Mapped[list["Document"]] = relationship(back_populates="owner")

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    owner: Mapped[User] = relationship(back_populates="documents")''',
        syntax_note=(
            "Always parameterise values — never build SQL with f-strings, which invites injection. `session.get(Model, id)` is the fast primary-key "
            "lookup; `select()` is for everything else. Use `with Session(...)` so connections return to the pool even on exceptions. "
            "In production, manage schema changes with Alembic migrations, not `create_all`."
        ),
        example_title="a user-document relationship and aggregate query",
        example_code='''from sqlalchemy import ForeignKey, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    documents: Mapped[list["Document"]] = relationship(back_populates="owner")

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    owner: Mapped[User] = relationship(back_populates="documents")

engine = create_engine("sqlite://")
Base.metadata.create_all(engine)

with Session(engine) as session:
    ada = User(email="ada@example.com")
    ada.documents = [Document(title="RAG design"), Document(title="Eval plan")]
    session.add(ada)
    session.commit()

    user = session.scalars(
        select(User).where(User.email == "ada@example.com")
    ).one()
    print("user:", user.id, user.email)
    print("titles:", [doc.title for doc in user.documents])

    counts = session.execute(
        select(User.email, func.count(Document.id))
        .join(Document)
        .group_by(User.id)
    ).all()
    print("counts:", counts)''',
        line_by_line=[
            "The engine is the connection factory; SQLite in memory keeps the example self-contained.",
            "`create_all` creates tables that do not exist yet — convenient locally, replaced by migrations in production.",
            "A session begins a unit of work and will roll back automatically if an exception escapes.",
            "A user is created and two related documents are attached through the relationship.",
            "`session.add` stages the whole object graph; committing flushes it as ordered INSERTs.",
            "`select(...).where(...)` builds a parameterised query; `scalars().one()` expects exactly one row.",
            "Accessing `user.documents` loads related rows through the relationship.",
            "The aggregate query JOINs documents to users and counts documents per email.",
            "`group_by(User.id)` is required because every non-aggregated column must be grouped.",
        ],
        output='''user: 1 ada@example.com
titles: ['RAG design', 'Eval plan']
counts: [('ada@example.com', 2)]''',
        example_note=(
            "Swapping to PostgreSQL changes only the URL: `create_engine('postgresql+psycopg://app:secret@localhost:5432/aiengineer')`. "
            "Add `pool_pre_ping=True` so stale connections are discarded, and run Alembic to apply versioned schema changes."
        ),
        mistakes=[
            ("Building SQL with f-strings", "User input becomes executable SQL, enabling injection.", "Use ORM expressions or bound parameters (`text('... :id')` with params)."),
            ("Leaking sessions", "Connections stay checked out and the pool exhausts under load.", "Use `with Session(engine)` or a FastAPI dependency that closes the session."),
            ("Serialising lazy relationships in a loop", "Each access triggers a query: the N+1 problem.", "Eager-load with `selectinload(User.documents)` or query the needed rows in one statement."),
            ("Using `create_all` in production", "Schema drift becomes invisible and destructive changes are impossible to roll back.", "Generate and review Alembic migrations; run them in deployment."),
        ],
        debug=(
            '''user = session.scalars(select(User)).first()
for doc in user.documents:
    print(doc.title)
session.close()

print(user.documents[0].title)''',
            "DetachedInstanceError: Parent instance <User> is not bound to a Session; lazy load operation of attribute 'documents' cannot proceed",
            "After `session.close()` the objects are detached. The relationship was never loaded, so accessing it triggers a lazy query against a closed session.",
            "Access the relationship while the session is open, or eager-load it with `selectinload(User.documents)`. In APIs, convert to a Pydantic "
            "response model inside the session scope instead of returning ORM objects.",
        ),
        practice=(
            "Model `users`, `documents` and `chunks` with cascade deletes. Insert one user with two documents, each with three chunks. "
            "Then write queries for: all documents of a user, chunk counts per document, and the newest document. Add a unique constraint on "
            "`(document_id, position)` for chunks and prove a duplicate insert fails.",
            '''from sqlalchemy import ForeignKey, String, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

class Base(DeclarativeBase):
    pass

# TODO: define User, Document, Chunk with relationships and constraints
''',
            [
                "Use `cascade='all, delete-orphan'` on the parent relationship.",
                "`UniqueConstraint('document_id', 'position')` goes in `__table_args__`.",
                "Aggregate with `func.count` and `group_by`.",
                "Wrap the duplicate insert in `try/except IntegrityError` and roll back.",
            ],
            "Deleting a document removes its chunks; counts print 3 and 3; the duplicate insert raises IntegrityError.",
        ),
        summary=[
            "SQLAlchemy maps classes to tables and relationships to foreign keys.",
            "Sessions define transactions and must be closed reliably.",
            "Use `select()` and bound parameters, never string-built SQL.",
            "Eager loading prevents N+1 queries.",
            "PostgreSQL is the production target; Alembic manages schema changes.",
        ],
        assignment=(
            "Add a `LessonProgress` model with a unique constraint on `(user_id, lesson_id)` and a `score` between 0 and 100. "
            "Write an upsert-style function that creates or updates progress in one transaction, plus queries for per-user completion count "
            "and average score per week."
        ),
        questions=[
            Q("mcq", "What does a Session represent in SQLAlchemy?", options=["A database server", "A unit of work and transaction boundary", "A single table", "A cached query result"], correct=1, explanation="A Session tracks objects and flushes them within a transaction; closing it returns the connection.", concept="sessions", anchor=3),
            Q("predict_output", "What must be added to make this valid?\n\n```python\nselect(User.email, func.count(Document.id)).join(Document)\n```", options=["`.group_by(User.id)`", "`session.close()`", "`create_all()`", "`order_by(Document.id)`"], correct=0, explanation="Mixing a column with an aggregate requires grouping by the non-aggregated column.", concept="aggregation", anchor=4),
            Q("short_answer", "What is the N+1 query problem?", accept=["one query for a list plus one per item to load a relationship", "loading related rows lazily in a loop causes many queries", "n+1 queries where eager loading would need one"], keywords=["lazy", "per item"], explanation="Accessing a lazy relationship for each of N parents issues N extra queries; eager loading fetches them in bulk.", concept="n+1", anchor=6, difficulty="medium"),
            Q("find_error", "Why is `session.execute(f\"SELECT * FROM users WHERE email = '{email}'\")` dangerous?", options=["It is slow", "it allows SQL injection via crafted email values", "it bypasses the ORM cache", "it fails on PostgreSQL only"], correct=1, explanation="Interpolating input into SQL lets an attacker alter the statement. Use bound parameters.", concept="sql injection", anchor=2),
            Q("true_false", "`Base.metadata.create_all()` is the recommended way to evolve production schemas.", options=["True", "False"], correct=1, explanation="It only creates missing tables; it cannot alter or roll back existing ones. Use Alembic migrations.", concept="migrations", anchor=8),
        ],
        skills=DATA,
    ),
    L(
        day=35,
        week=6,
        title="Authentication and authorization: hashing, JWT and ownership",
        goal="Secure an API with password hashing, signed tokens and per-user access checks.",
        objectives=[
            "Hash and verify passwords safely",
            "Issue and validate JWT access tokens",
            "Distinguish 401 authentication from 403 authorization",
            "Enforce ownership without leaking resource existence",
        ],
        concept=(
            "**Authentication** answers *who are you*; **authorization** answers *what may you do*. Passwords are never stored in plain text: you store a "
            "slow, salted hash (Argon2 or PBKDF2). At login you compare hashes in constant time. On success the server signs a **JWT**: a base64url header, "
            "payload and signature. The payload holds claims such as `sub` (user id), `exp` (expiry) and `role`. The server verifies the signature with its "
            "secret and checks expiry on every request. Because HTTP is stateless, the token travels in `Authorization: Bearer <token>` — in an httpOnly "
            "cookie for browsers, which protects it from JavaScript theft."
        ),
        why=(
            "An AI platform stores private documents, conversations and assessment answers. Without real authentication, one user can read another's data by "
            "changing an id. Password breaches destroy trust instantly, and a stolen signing secret compromises every account. These are the controls an "
            "interviewer will probe first when you say you built a backend."
        ),
        real_world=(
            "Signing in to your learning platform issues a short-lived access token and a longer-lived refresh token. Every API call decodes the token, loads the "
            "user and filters queries by `owner_id`. Admin endpoints add a role check. Sensitive actions such as changing an email re-verify the password. "
            "Production systems add rate limiting, token revocation and audit logs."
        ),
        analogy=(
            "A festival wristband. The ticket desk checks your ID once and gives you a signed wristband with a colour (role) and a date (expiry). "
            "Every tent checks the band rather than calling the desk. A forged band fails because staff know the signature. The band does not reveal your "
            "password, and cutting it off (revocation) requires a list the tents trust."
        ),
        mechanics=[
            "Generate a random per-user salt and hash the password with a slow KDF.",
            "Store only algorithm, salt and hash; compare in constant time.",
            "On login, sign a JWT with `sub`, `exp`, `iat` and `role` using a secret from the environment.",
            "Send it as an httpOnly, Secure, SameSite cookie or in the Authorization header.",
            "On each request, decode and verify the signature and expiry.",
            "Load the user; reject missing users and invalid tokens with 401.",
            "Check role and ownership; use 403 or a deliberate 404 for forbidden access.",
        ],
        syntax='''import jwt
from datetime import datetime, timedelta, timezone

SECRET = os.environ["JWT_SECRET"]
ALGORITHM = "HS256"

def create_access_token(user_id: int, role: str = "student") -> str:
    now = datetime.now(timezone.utc)
    claims = {"sub": str(user_id), "role": role, "iat": now, "exp": now + timedelta(hours=2)}
    return jwt.encode(claims, SECRET, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    return jwt.decode(token, SECRET, algorithms=[ALGORITHM])''',
        syntax_note=(
            "Pin the algorithm when decoding (`algorithms=[ALGORITHM]`) — accepting `none` or attacker-chosen algorithms is a classic vulnerability. "
            "Keep access tokens short-lived (minutes to hours) and store refresh tokens server-side so they can be revoked. Never put secrets or personal "
            "data in the JWT payload; it is signed, not encrypted. Use a long random secret from the environment, not a code default."
        ),
        example_title="hashing, signing and ownership checks",
        example_code='''import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import jwt

SECRET = "dev-only-secret-replace-in-env"
ALGORITHM = "HS256"
DEMO_NOW = datetime.now(timezone.utc)

def hash_password(password: str, salt: bytes = b"fixed-demo-salt") -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    candidate = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), 200_000
    )
    return hmac.compare_digest(candidate.hex(), digest_hex)

stored = hash_password("DemoPass123!")
print("correct:", verify_password("DemoPass123!", stored))
print("wrong:", verify_password("demopass123!", stored))

def create_access_token(user_id: int, role: str = "student") -> str:
    claims = {
        "sub": str(user_id),
        "role": role,
        "iat": DEMO_NOW,
        "exp": DEMO_NOW + timedelta(hours=2),
    }
    return jwt.encode(claims, SECRET, algorithm=ALGORITHM)

token = create_access_token(7)
decoded = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
print("subject:", decoded["sub"], "role:", decoded["role"])

try:
    jwt.decode(token, "attacker-secret", algorithms=[ALGORITHM])
except jwt.InvalidSignatureError:
    print("rejected: signature mismatch")

DOCUMENTS = {1: {"id": 1, "owner_id": 7, "title": "Private spec"}}

def read_document(doc_id: int, user_id: int) -> dict:
    doc = DOCUMENTS.get(doc_id)
    if doc is None or doc["owner_id"] != user_id:
        raise PermissionError("404 Document not found")
    return doc

print("owner can read:", read_document(1, 7)["title"])
try:
    read_document(1, 8)
except PermissionError as error:
    print("other user:", error)''',
        line_by_line=[
            "PBKDF2 with a per-user salt makes each hash unique and slow to brute-force.",
            "The stored value combines the salt and digest so verification needs no other state.",
            "`compare_digest` avoids timing differences that could leak how much of a hash matched.",
            "Password comparison is case-sensitive: `demopass123!` must fail.",
            "JWT claims carry the subject, role, issue time and expiry.",
            "A fixed time makes the demo reproducible; production uses `datetime.now(timezone.utc)`.",
            "The signature covers the header and payload, so tampering invalidates it.",
            "Decoding with the wrong secret raises `InvalidSignatureError` and the request is rejected.",
            "The ownership check treats someone else's document as not found, so ids cannot be probed.",
            "The owner succeeds while a different authenticated user is denied.",
        ],
        output='''correct: True
wrong: False
subject: 7 role: student
rejected: signature mismatch
owner can read: Private spec
other user: 404 Document not found''',
        example_note=(
            "In production use Argon2id (`argon2-cffi`) rather than PBKDF2, and never reuse a demo salt. The same flow applies: hash on register, "
            "verify on login, sign a short-lived token, and check ownership on every read and write."
        ),
        mistakes=[
            ("Storing plain or fast-hashed passwords", "A database leak exposes every password, and MD5/SHA-256 are trivial to brute-force.", "Use Argon2id or PBKDF2 with a unique salt and high work factor."),
            ("Trusting the JWT payload without verifying", "Anyone can base64-decode and edit claims; only the signature proves authenticity.", "Always call `jwt.decode` with a pinned algorithm and catch expiry/signature errors."),
            ("Returning 403 for foreign resources", "It confirms the resource exists, enabling enumeration.", "Return 404 when a resource does not belong to the caller."),
            ("Putting an admin role in a client-set field", "Users can promote themselves by editing the request body.", "Derive roles from server-side records and enforce them in a dependency."),
        ],
        debug=(
            '''token = jwt.encode({"user": 7}, SECRET, algorithm="HS256")

@app.get("/documents/{doc_id}")
def get_document(doc_id: int, authorization: str = Header(default="")):
    token = authorization.split(" ")[1]
    claims = jwt.decode(token, options={"verify_signature": False})
    return DOCUMENTS[claims["user"]]''',
            "KeyError: 'user'  (or worse: another user's document returned)",
            "The token uses the claim `user`, but the code reads `user` only after disabling signature verification. Decoding without verification means "
            "any forged token is accepted, and indexing a missing key crashes with a 500.",
            "Use the registered claim `sub`, verify the signature with a pinned algorithm, handle `ExpiredSignatureError`/`InvalidTokenError` as 401, "
            "and look up the document by `doc_id` with an ownership filter instead of trusting an id from the token.",
        ),
        practice=(
            "Implement register/login for a FastAPI app: hash passwords with a random salt, issue a two-hour token, and protect `GET /me` and "
            "`GET /documents`. Give two users documents and prove each sees only their own. Add an admin-only endpoint that checks the role claim.",
            '''from fastapi import Depends, FastAPI, HTTPException, Header
from pydantic import BaseModel, Field

app = FastAPI()

class Credentials(BaseModel):
    email: str
    password: str = Field(min_length=8)

# TODO: register, login, current_user dependency, protected routes
''',
            [
                "Store a random salt per user; never a global one.",
                "Use `os.urandom(16)` and `hmac.compare_digest`.",
                "Read the token from the Authorization header or an httpOnly cookie.",
                "Return 401 for a missing/invalid token and 404 for foreign resources.",
            ],
            "Login returns a token; `/me` works with it and returns 401 without it; user B receives 404 for user A's document id.",
        ),
        summary=[
            "Hash passwords with a salted, slow KDF and compare in constant time.",
            "JWTs carry signed claims; always verify signature and expiry.",
            "Authentication is 401; authorization is 403 or a deliberate 404.",
            "Use short-lived access tokens and revocable refresh tokens.",
            "Enforce ownership on the server for every query.",
        ],
        assignment=(
            "Add refresh-token rotation: store a hashed refresh token per session, issue a new access token, and revoke on logout. "
            "Then write a threat checklist covering token theft, replay, CSRF, enumeration and brute-force login, with one mitigation for each."
        ),
        questions=[
            Q("mcq", "What belongs in a stored password record?", options=["The plain password", "A fast SHA-256 hash", "A unique salt and a slow hash", "The JWT"], correct=2, explanation="A per-user salt plus a slow KDF (Argon2/PBKDF2) resists brute-force and rainbow tables.", concept="password hashing", anchor=1),
            Q("predict_output", "What error occurs?\n\n```python\njwt.decode(token, 'wrong-secret', algorithms=['HS256'])\n```", options=["ExpiredSignatureError", "InvalidSignatureError", "DecodeError", "No error"], correct=1, explanation="The signature is recomputed with the supplied key and does not match, raising InvalidSignatureError.", concept="jwt verification", anchor=4),
            Q("short_answer", "Why return 404 instead of 403 when a document belongs to another user?", accept=["it avoids revealing that the resource exists", "prevents enumeration of valid ids", "so attackers cannot confirm existence"], keywords=["reveal", "enumerat"], explanation="404 makes foreign and missing resources indistinguishable, preventing id enumeration.", concept="authorization", anchor=2, difficulty="medium"),
            Q("find_error", "What is the critical flaw in `jwt.decode(token, options={'verify_signature': False})`?", options=["It is slower", "it accepts forged tokens because the signature is not checked", "it rejects expired tokens", "it breaks JSON parsing"], correct=1, explanation="Without verification, anyone can craft claims for any user id or role.", concept="jwt security", anchor=3),
            Q("true_false", "A JWT payload is encrypted, so it is safe to store secrets in it.", options=["True", "False"], correct=1, explanation="JWT payloads are base64url-encoded and readable by anyone. Only the signature is protected.", concept="jwt claims", anchor=8),
        ],
        skills=SECURITY,
    ),
    L(
        day=36,
        week=6,
        title="Backend project: a secure document vault API",
        goal="Combine routing, validation, persistence and auth into one tested service.",
        objectives=[
            "Structure a service into schemas, data access and routes",
            "Use dependency injection for identity",
            "Enforce per-user isolation and pagination",
            "Ship meaningful automated tests",
        ],
        concept=(
            "A production endpoint is a pipeline: **authenticate → validate → authorize → execute → serialise**. Dependencies in FastAPI let you extract "
            "shared steps (current user, database session, pagination) and inject them into handlers, which keeps route code small and testable. "
            "This project assembles everything from Week 6 into a **Document Vault**: users create private documents, list them with pagination, read one, "
            "and delete one. Isolation rules are explicit: a document you do not own behaves exactly like a missing document."
        ),
        why=(
            "Knowing individual features is not the same as shipping a service. Interviews and real work test whether you can combine them without "
            "leaking data, duplicating logic or leaving untested branches. This project is the pattern you will reuse for the capstone: typed boundaries, "
            "one source of truth for identity, and tests that prove isolation."
        ),
        real_world=(
            "The capstone document-intelligence platform is this API plus ingestion, embeddings, retrieval and an agent. Every product with private data — "
            "notes, medical records, contracts, chat history — implements the same ownership filter. The test that user B cannot read user A's document is "
            "non-negotiable."
        ),
        analogy=(
            "A members-only cloakroom. Your ticket (token) is checked at the counter, and the attendant only fetches coats whose tag matches your ticket. "
            "If you ask for someone else's tag, the answer is 'no such coat' — not 'that coat belongs to someone else'. The counter never reveals what it holds."
        ),
        mechanics=[
            "Define Pydantic schemas for create, read and pagination.",
            "Create a `current_user` dependency that validates the bearer token.",
            "Create a repository layer (in-memory here, SQLAlchemy in production).",
            "Filter every query by the authenticated user id.",
            "Paginate with validated `limit` and `offset`.",
            "Return 201 on create, 204 on delete, 404 for foreign or missing ids.",
            "Test anonymous, owner, other-user and validation paths.",
        ],
        syntax='''from fastapi import Depends, FastAPI, Header, HTTPException

def current_user(authorization: str = Header(default="")) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    return authorization.removeprefix("Bearer ")

@app.get("/documents")
def list_documents(user: str = Depends(current_user)):
    return [doc for doc in DOCUMENTS.values() if doc["owner"] == user]''',
        syntax_note=(
            "Dependencies are ordinary functions; FastAPI resolves them per request and caches the result within that request. "
            "Put authorization inside the dependency or the query, never in the client. Keep the same error shape everywhere so clients can "
            "handle failures generically."
        ),
        example_title="the vault service with isolation tests",
        example_code='''from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI(title="Document Vault")
DOCUMENTS: dict[int, dict] = {}
NEXT_ID = 1

class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    content: str = Field(default="", max_length=5000)

class DocumentRead(DocumentCreate):
    id: int
    owner: str

def current_user(authorization: str = Header(default="")) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.removeprefix("Bearer ")
    if not token or token == "expired":
        raise HTTPException(status_code=401, detail="Invalid token")
    return token

@app.post("/documents", response_model=DocumentRead, status_code=201)
def create_document(payload: DocumentCreate, user: str = Depends(current_user)):
    global NEXT_ID
    document = {"id": NEXT_ID, "owner": user, **payload.model_dump()}
    DOCUMENTS[NEXT_ID] = document
    NEXT_ID += 1
    return document

@app.get("/documents", response_model=list[DocumentRead])
def list_documents(
    limit: int = 10, offset: int = 0, user: str = Depends(current_user)
):
    if limit < 1 or limit > 50 or offset < 0:
        raise HTTPException(status_code=422, detail="Invalid pagination")
    owned = [doc for doc in DOCUMENTS.values() if doc["owner"] == user]
    return owned[offset : offset + limit]

@app.get("/documents/{doc_id}", response_model=DocumentRead)
def get_document(doc_id: int, user: str = Depends(current_user)):
    document = DOCUMENTS.get(doc_id)
    if document is None or document["owner"] != user:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@app.delete("/documents/{doc_id}", status_code=204)
def delete_document(doc_id: int, user: str = Depends(current_user)):
    document = DOCUMENTS.get(doc_id)
    if document is None or document["owner"] != user:
        raise HTTPException(status_code=404, detail="Document not found")
    del DOCUMENTS[doc_id]

client = TestClient(app)
ada = {"Authorization": "Bearer ada"}
ravi = {"Authorization": "Bearer ravi"}

print("anonymous:", client.get("/documents").status_code)
created = client.post("/documents", json={"title": "Spec"}, headers=ada)
print("created:", created.status_code, created.json()["owner"])
client.post("/documents", json={"title": "Plan"}, headers=ada)
print("ada count:", len(client.get("/documents", headers=ada).json()))
print("ravi count:", len(client.get("/documents", headers=ravi).json()))
print("ravi reads ada:", client.get("/documents/1", headers=ravi).status_code)
print("bad page:", client.get("/documents?limit=500", headers=ada).status_code)
print("delete own:", client.delete("/documents/2", headers=ada).status_code)''',
        line_by_line=[
            "The app and in-memory store stand in for FastAPI plus PostgreSQL; route code is unchanged in structure.",
            "Create and read schemas separate client input from owner and id fields.",
            "The dependency rejects missing or empty tokens with 401.",
            "Creating merges validated input with server-derived id and owner — the client cannot choose them.",
            "Listing filters by owner before paginating, so ids cannot leak across users.",
            "Pagination bounds are checked explicitly for a clear error.",
            "Reading treats foreign documents as missing.",
            "Deleting repeats the ownership check before mutating the store.",
            "Tests exercise anonymous, owner, other-user and validation paths in sequence.",
            "The final two calls prove ownership deletes and invalid pagination are rejected.",
        ],
        output='''anonymous: 401
created: 201 ada
ada count: 2
ravi count: 0
ravi reads ada: 404
bad page: 422
delete own: 204''',
        example_note=(
            "In the real backend, replace `DOCUMENTS` with a SQLAlchemy repository and `current_user` with JWT decoding. "
            "The dependency signature, ownership filters and status codes stay identical — that is the value of layering."
        ),
        mistakes=[
            ("Filtering after pagination", "You fetch a page of all users' rows, then discard most, returning short or inconsistent pages.", "Apply the owner filter in the query before limit/offset."),
            ("Repeating auth logic in every handler", "Divergent behavior creates holes; one endpoint forgets the check.", "Centralise identity in a dependency and ownership in the repository."),
            ("Testing only happy paths", "Isolation and validation bugs survive until an attacker finds them.", "Test 401, 404-foreign, 422 and empty-list cases explicitly."),
            ("Exposing sequential ids with no ownership check", "Ids are guessable, so isolation must come from authorization.", "Keep the owner filter even when using UUIDs."),
        ],
        debug=(
            '''@app.get("/documents/{doc_id}")
def get_document(doc_id: int, user: str = Depends(current_user)):
    for document in DOCUMENTS.values():
        if document["id"] == doc_id:
            return document
    raise HTTPException(status_code=404, detail="Not found")''',
            "User ravi receives ada's private document with 200 OK.",
            "The loop matches on id only. Authentication ran, but authorization never did: ownership is not part of the query.",
            "Check both conditions: `if document is None or document['owner'] != user: raise HTTPException(404)`. "
            "Add a regression test where a second user requests the first user's id.",
        ),
        practice=(
            "Extend the vault with update (`PATCH`), text search on title, and a `GET /documents/stats` endpoint returning the caller's count and total "
            "characters. Add tests proving a foreign update returns 404 and search never returns another user's documents.",
            '''from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# TODO: reuse the vault structure and add PATCH, search and stats
''',
            [
                "A partial update schema makes every field optional.",
                "Filter by owner before matching the search term.",
                "Compute stats from the caller's documents only.",
                "Test update and search with a second user's token.",
            ],
            "PATCH updates only owned documents, search is owner-scoped, and stats match the caller's data.",
        ),
        summary=[
            "Structure endpoints as authenticate → validate → authorize → execute → serialise.",
            "Dependencies centralise identity and shared request logic.",
            "Filter by owner before pagination or search.",
            "Use 401 for identity, 404 for foreign resources, 422 for bad input.",
            "Isolation tests are part of the feature, not optional.",
        ],
        assignment=(
            "Port the vault to SQLAlchemy with PostgreSQL and JWT auth. Add document versioning (each edit creates a version row), "
            "soft delete, and a per-user activity log. Write an integration test suite covering 12 scenarios including token expiry, "
            "cross-user access, pagination edges and validation failures."
        ),
        questions=[
            Q("mcq", "Where should the owner of a new document come from?", options=["The JSON body", "A query parameter", "The authenticated token", "A hidden form field"], correct=2, explanation="Identity comes from the verified token; client-supplied ownership enables impersonation.", concept="ownership", anchor=3),
            Q("predict_output", "What does ravi receive for ada's document?\n\n```python\ndoc = DOCUMENTS.get(doc_id)\nif doc is None or doc['owner'] != user:\n    raise HTTPException(404)\n```", options=["200 with the document", "401", "403 with a reason", "404"], correct=3, explanation="The combined condition treats foreign and missing resources identically, returning 404.", concept="isolation", anchor=6),
            Q("short_answer", "Why must the owner filter be applied before pagination?", accept=["otherwise pages contain other users' rows and counts are wrong", "filtering after pagination returns incomplete or leaked pages", "pagination must operate on the authorized set"], keywords=["before", "authorized"], explanation="Pagination must slice the authorized set; filtering afterwards leaks row counts and produces short pages.", concept="pagination", anchor=4, difficulty="medium"),
            Q("find_error", "A handler catches every exception and returns `{\"error\": \"something went wrong\"}` with status 200. What breaks?", options=["Nothing", "clients cannot detect failures and caching may store errors", "FastAPI crashes", "the database locks"], correct=1, explanation="Errors hidden behind 200 are treated as success by clients, retries and caches.", concept="error handling", anchor=2),
            Q("true_false", "Testing only the owner's happy path is sufficient for a private-document API.", options=["True", "False"], correct=1, explanation="Isolation failures appear only when a second identity attempts access; cross-user tests are mandatory.", concept="testing", anchor=8),
        ],
        skills=TESTING,
    ),
    # MORE_LESSONS
]
