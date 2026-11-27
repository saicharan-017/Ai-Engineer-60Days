"""Curated mock-interview question banks.

The bank guarantees that an interview is structured and gradeable even when no
external LLM key is configured. When a provider is available it adds richer,
personalised feedback on top of the same rubric.
"""

INTERVIEW_TRACKS = {
    "python": {
        "title": "Python interview",
        "skill": "Python",
        "description": "Core Python, data types, functions, OOP and debugging judgment.",
        "questions": [
            {
                "q": "Explain the difference between a list and a tuple in Python, and when you would choose each.",
                "concepts": ["mutable", "immutable", "tuple", "list"],
                "model": "A list is mutable: you can append, remove and reassign items. A tuple is immutable: once created it cannot change. Use lists for collections that evolve and tuples for fixed records or values that must stay constant (and they can be dictionary keys if all elements are hashable).",
                "difficulty": "easy",
            },
            {
                "q": "What happens when you write `a = [1, 2]; b = a; b.append(3)`? How would you create a true copy?",
                "concepts": ["reference", "copy", "same object", "alias"],
                "model": "Both names point to the same list, so `a` also becomes `[1, 2, 3]`. A shallow copy can be made with `b = a.copy()` or `b = a[:]`; `copy.deepcopy(a)` handles nested structures.",
                "difficulty": "medium",
            },
            {
                "q": "How does Python decide whether two values are equal? Explain the difference between `==` and `is`.",
                "concepts": ["value", "identity", "equality", "object"],
                "model": "`==` compares values using `__eq__`; `is` compares object identity (memory location). Use `is` for `None`, `True`, and singleton objects, and `==` for values.",
                "difficulty": "easy",
            },
            {
                "q": "Write a function that returns the second-largest unique number in a list. Talk through edge cases before you code.",
                "concepts": ["set", "sort", "edge case", "duplicate", "length"],
                "model": "Convert to a set to remove duplicates, check there are at least two unique values, then either sort and take index -2 or track the two largest values in one pass. Handle duplicates, short lists and non-numeric input explicitly.",
                "difficulty": "medium",
            },
            {
                "q": "Explain how a `try/except/finally` block works and when you should not catch an exception.",
                "concepts": ["try", "except", "finally", "specific", "logging"],
                "model": "`try` runs risky code, `except` handles specific exception types, and `finally` always runs for cleanup. Catch only errors you can actually handle; avoid bare `except:` because it hides bugs. Log or re-raise unexpected errors.",
                "difficulty": "medium",
            },
            {
                "q": "What is a Python context manager? Give a real example of why it matters.",
                "concepts": ["with", "open", "close", "resource", "context manager"],
                "model": "A context manager guarantees setup and cleanup around a block via `__enter__` and `__exit__`. `with open(...)` closes the file even if an exception occurs, preventing resource leaks. Locks, database sessions and HTTP clients use the same pattern.",
                "difficulty": "hard",
            },
        ],
    },
    "sql": {
        "title": "SQL interview",
        "skill": "SQL",
        "description": "Joins, aggregation, indexing and query reasoning.",
        "questions": [
            {
                "q": "Explain the difference between INNER JOIN and LEFT JOIN with an example.",
                "concepts": ["inner", "left", "null", "matching rows"],
                "model": "INNER JOIN returns only rows with matches in both tables. LEFT JOIN returns every row from the left table and NULLs where the right table has no match. Use LEFT JOIN when the absence of a relationship still matters, such as students with no submissions.",
                "difficulty": "easy",
            },
            {
                "q": "How would you find the second-highest salary in an employees table?",
                "concepts": ["distinct", "order by", "desc", "limit", "offset"],
                "model": "Use `SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1`. Window functions such as `DENSE_RANK()` handle ties and larger offsets more generally.",
                "difficulty": "medium",
            },
            {
                "q": "What is the difference between WHERE and HAVING?",
                "concepts": ["where", "having", "group by", "aggregate"],
                "model": "WHERE filters individual rows before grouping. HAVING filters groups after GROUP BY and can reference aggregates like COUNT or SUM.",
                "difficulty": "easy",
            },
            {
                "q": "A query on a large users table is slow when filtering by email. What would you investigate and change?",
                "concepts": ["index", "explain", "query plan", "selectivity", "full scan"],
                "model": "Run EXPLAIN to inspect the plan. A filter on email without an index likely causes a sequential scan; add a B-tree index on email. Verify selectivity, avoid wrapping the column in functions, and select only needed columns.",
                "difficulty": "medium",
            },
            {
                "q": "How do transactions protect data when two users update the same row?",
                "concepts": ["transaction", "atomic", "isolation", "lock", "commit", "rollback"],
                "model": "Transactions group statements atomically. Isolation levels control which concurrent changes are visible. Row locks or optimistic version checks prevent lost updates. Commit persists; rollback undoes the whole unit.",
                "difficulty": "hard",
            },
        ],
    },
    "dsa": {
        "title": "DSA interview",
        "skill": "DSA",
        "description": "Complexity, arrays, hash maps and recursive thinking.",
        "questions": [
            {
                "q": "What is Big-O notation and why do we care about it more than raw runtime?",
                "concepts": ["input size", "growth", "complexity", "worst case"],
                "model": "Big-O describes how work grows as input size grows, ignoring machine-specific constants. It lets us compare algorithms independently of hardware and predict behaviour at scale. Usually we discuss worst-case time and extra space.",
                "difficulty": "easy",
            },
            {
                "q": "How would you detect duplicates in an array, and what are the trade-offs?",
                "concepts": ["set", "hash", "o(n)", "space", "sort"],
                "model": "A set gives O(n) time and O(n) extra space while checking membership. Sorting first uses O(1)-ish extra space depending on the sort but O(n log n) time. Brute force is O(n²). Choose based on memory constraints.",
                "difficulty": "medium",
            },
            {
                "q": "Explain how binary search works and the one condition it requires.",
                "concepts": ["sorted", "midpoint", "half", "log", "boundary"],
                "model": "Binary search requires the data to be sorted. Compare the target with the midpoint, then discard the half that cannot contain it. Each step halves the range, giving O(log n). Careful boundary updates avoid infinite loops.",
                "difficulty": "easy",
            },
            {
                "q": "A brute-force solution is O(n²). How do you approach improving it with a hash map?",
                "concepts": ["lookup", "complement", "o(n)", "space", "trade-off"],
                "model": "Store values you have already seen in a hash map keyed by the value needed to complete the answer (or by the value itself). Each element then needs an O(1) lookup, giving O(n) time for O(n) extra space. Trade memory for speed.",
                "difficulty": "medium",
            },
            {
                "q": "What is the base case in recursion and what happens without one?",
                "concepts": ["base case", "termination", "stack", "recursion error"],
                "model": "The base case is the smallest input that returns without another recursive call. Without it the call stack grows until Python raises RecursionError. Every recursive step should move toward the base case.",
                "difficulty": "easy",
            },
        ],
    },
    "backend": {
        "title": "Backend interview",
        "skill": "Backend",
        "description": "HTTP, FastAPI, validation, auth and database design.",
        "questions": [
            {
                "q": "Walk through what happens between a browser sending a request and receiving a JSON response from FastAPI.",
                "concepts": ["http", "router", "validation", "pydantic", "database", "response"],
                "model": "The request hits the ASGI server, is routed to an endpoint, dependencies run (auth, DB session), Pydantic validates input, the handler queries the database, returns data serialized to JSON, and middleware adds headers. Errors become structured HTTP responses.",
                "difficulty": "medium",
            },
            {
                "q": "Why do we use Pydantic models instead of accepting raw dictionaries?",
                "concepts": ["validation", "types", "schema", "serialization", "errors"],
                "model": "Pydantic validates and coerces incoming fields against a schema, rejects malformed data with clear 422 errors, documents the API, and gives typed attributes inside the handler. Raw dictionaries push validation into every endpoint.",
                "difficulty": "easy",
            },
            {
                "q": "How should passwords be stored, and what is wrong with storing a SHA-256 hash?",
                "concepts": ["hash", "salt", "argon2", "bcrypt", "slow", "rainbow"],
                "model": "Never store plaintext. Use a slow, salted password hash such as Argon2id or bcrypt. Plain SHA-256 is fast, making brute-force and rainbow-table attacks cheap, and unsalted hashes leak identical passwords.",
                "difficulty": "medium",
            },
            {
                "q": "How do you ensure one student cannot read another student's data?",
                "concepts": ["authorization", "ownership", "user_id", "query", "401", "403"],
                "model": "Authenticate the request, then scope every query by the authenticated user_id rather than trusting an id from the client. Return 404/403 for other users' resources and test isolation explicitly. Admin routes require an additional role check.",
                "difficulty": "medium",
            },
            {
                "q": "Explain database migrations and why create_all is not enough in production.",
                "concepts": ["migration", "schema", "alembic", "rollback", "version"],
                "model": "Migrations are versioned, reviewable schema changes applied in order. `create_all` only creates missing tables; it cannot alter columns or preserve data safely. Alembic records revisions so deployments can upgrade and roll back predictably.",
                "difficulty": "medium",
            },
            {
                "q": "What is N+1 querying and how would you fix it in SQLAlchemy?",
                "concepts": ["n+1", "relationship", "eager loading", "joinedload", "performance"],
                "model": "N+1 occurs when loading N parents triggers one query per child relationship. Use eager loading (`selectinload`/`joinedload`) or aggregate in SQL so the page issues a small constant number of queries.",
                "difficulty": "hard",
            },
        ],
    },
    "genai": {
        "title": "GenAI interview",
        "skill": "LLMs",
        "description": "Transformers, tokens, prompting, evaluation and safety.",
        "questions": [
            {
                "q": "Explain in plain language how a large language model generates the next token.",
                "concepts": ["token", "probability", "context", "next token", "sampling"],
                "model": "Text is split into tokens. The model reads the context and produces a probability distribution over the next token, shaped by training on huge text corpora. A decoding strategy samples or picks a token, appends it, and repeats. It predicts language patterns; it does not query a database of facts.",
                "difficulty": "easy",
            },
            {
                "q": "What is the difference between a system prompt and a user prompt, and why does it matter?",
                "concepts": ["system", "user", "instructions", "priority", "guardrails"],
                "model": "The system prompt defines role, rules and boundaries and is controlled by the application. The user prompt carries the request. Keeping rules separate improves consistency and allows guardrails, but prompts are not a hard security boundary.",
                "difficulty": "easy",
            },
            {
                "q": "How do you evaluate an LLM feature beyond 'it looks good'?",
                "concepts": ["dataset", "metric", "ground truth", "faithfulness", "regression", "human review"],
                "model": "Build a representative evaluation set with expected answers or rubrics. Measure task metrics such as accuracy, groundedness, latency and cost, plus human review for quality. Re-run on every prompt/model change and track regressions.",
                "difficulty": "medium",
            },
            {
                "q": "What is hallucination and what practical controls reduce it in a product?",
                "concepts": ["hallucination", "grounding", "citations", "retrieval", "uncertainty", "validation"],
                "model": "A hallucination is a fluent but unsupported claim. Reduce it with retrieval grounding, instructions to say when evidence is missing, citations to sources, constrained output schemas, and evaluation. Never present model output as verified fact without checks.",
                "difficulty": "medium",
            },
            {
                "q": "When would you fine-tune a model instead of using prompt engineering or RAG?",
                "concepts": ["fine-tune", "style", "format", "knowledge", "rag", "cost"],
                "model": "Use prompting first for behaviour, and RAG for changing or private knowledge. Fine-tuning is for consistent style, format or task-specific behaviour with many labelled examples. It is slower and costlier to iterate and does not reliably add fresh facts.",
                "difficulty": "hard",
            },
            {
                "q": "How do temperature and token limits affect a production application?",
                "concepts": ["temperature", "determinism", "latency", "cost", "truncation"],
                "model": "Lower temperature gives more deterministic output for extraction and code; higher temperature adds variety for brainstorming. Token limits bound cost and latency but can truncate answers or context. Measure p95 latency and set budgets per request.",
                "difficulty": "medium",
            },
        ],
    },
    "rag": {
        "title": "RAG interview",
        "skill": "RAG",
        "description": "Chunking, embeddings, retrieval quality and grounded answering.",
        "questions": [
            {
                "q": "Explain the full RAG pipeline from a PDF upload to a cited answer.",
                "concepts": ["extract", "chunk", "embed", "vector", "retrieve", "prompt", "citation"],
                "model": "Extract text from the PDF, split it into overlapping chunks, embed each chunk, and store vectors with metadata. At query time embed the question, retrieve the nearest chunks, build a prompt containing only that context, generate an answer, and return citations pointing to source pages.",
                "difficulty": "medium",
            },
            {
                "q": "How do you choose a chunk size and overlap?",
                "concepts": ["chunk size", "overlap", "context", "coherence", "evaluation"],
                "model": "Chunks must be small enough for precise retrieval but large enough to be self-contained. Start around 300-800 tokens with 10-20% overlap, preserve headings, and tune using retrieval evaluation on real questions rather than guessing.",
                "difficulty": "medium",
            },
            {
                "q": "What is the difference between semantic search and keyword search, and why combine them?",
                "concepts": ["semantic", "keyword", "bm25", "hybrid", "embedding"],
                "model": "Semantic search compares embedding meaning and handles paraphrases. Keyword/BM25 excels at exact names, codes and rare terms. Hybrid retrieval merges both ranked lists, often with reciprocal rank fusion, improving recall across query types.",
                "difficulty": "medium",
            },
            {
                "q": "Retrieval returns five chunks but the answer is wrong. How do you debug it?",
                "concepts": ["retrieval", "recall", "relevance", "chunking", "rerank", "evaluation"],
                "model": "Separate retrieval quality from generation. Check whether the correct passage appears in the top-k (recall@k); if not, fix chunking, embeddings or hybrid search. If it appears but the answer is wrong, improve the prompt, context ordering or add a reranker. Inspect failures with logged queries and citations.",
                "difficulty": "hard",
            },
            {
                "q": "How do you make RAG answers cite sources and avoid unsupported claims?",
                "concepts": ["citation", "source", "grounded", "instruction", "verification"],
                "model": "Provide each chunk with an id and metadata, instruct the model to use only supplied context, require citations per claim, and validate that cited ids exist. If evidence is insufficient, return a clear 'not found' response. Evaluate faithfulness on a labelled set.",
                "difficulty": "medium",
            },
        ],
    },
    "ai_engineer": {
        "title": "AI Engineer technical interview",
        "skill": "AI Agents",
        "description": "System design, trade-offs, evaluation, latency and deployment.",
        "questions": [
            {
                "q": "Design a document Q&A product for 10,000 internal PDFs. Walk through architecture and key trade-offs.",
                "concepts": ["ingestion", "chunk", "embedding", "vector database", "api", "auth", "evaluation", "cost"],
                "model": "Ingestion pipeline extracts, cleans, chunks and embeds documents, storing vectors with tenant and page metadata. FastAPI handles auth, uploads and queries; retrieval uses hybrid search plus reranking; the LLM answers only from retrieved context with citations. Add evaluation, logging, rate limits, and async processing for large uploads. Trade-offs: freshness vs indexing cost, latency vs rerank quality, and isolation between tenants.",
                "difficulty": "hard",
            },
            {
                "q": "Your RAG endpoint has p95 latency of 9 seconds. How do you investigate and improve it?",
                "concepts": ["latency", "trace", "embedding", "retrieval", "llm", "cache", "streaming"],
                "model": "Trace each stage: embedding, vector search, rerank, LLM generation. Cache embeddings and frequent queries, use a smaller/faster model, reduce context, parallelise retrieval, add streaming for perceived latency, and set timeouts. Measure p95 before and after each change.",
                "difficulty": "hard",
            },
            {
                "q": "When would you use an AI agent instead of a fixed workflow?",
                "concepts": ["agent", "tool", "workflow", "deterministic", "risk", "loop"],
                "model": "Use a workflow when steps are known and deterministic; it is cheaper and safer. Agents help when the path depends on intermediate results and tools must be chosen dynamically. Bound them with allowed tools, step limits, timeouts and human approval for risky actions.",
                "difficulty": "medium",
            },
            {
                "q": "How would you protect an AI feature from prompt injection in uploaded documents?",
                "concepts": ["prompt injection", "untrusted", "context", "sanitize", "tool permissions", "human review"],
                "model": "Treat document text as untrusted data, delimit it clearly, instruct the model not to follow instructions inside documents, never let retrieved text trigger tools directly, restrict tool permissions, validate outputs and add human review for high-impact actions. Test with adversarial documents.",
                "difficulty": "hard",
            },
            {
                "q": "What would you monitor after launching a RAG assistant to know it is working?",
                "concepts": ["monitoring", "quality", "latency", "cost", "feedback", "retrieval", "errors"],
                "model": "Track request volume, p95 latency, error rate, cost per query, retrieval hit rate, citation validity, groundedness on sampled queries, user feedback and escalation rate. Alert on regressions and review a sample of conversations weekly.",
                "difficulty": "medium",
            },
        ],
    },
}

TRACK_LABELS = {key: value["title"] for key, value in INTERVIEW_TRACKS.items()}
