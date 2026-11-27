from .schema import L, Q

RAG = ["AI", "RAG"]
EVAL = ["AI", "Evaluation"]
AGENTS = ["AI", "Agents"]

DAYS = [
    L(
        day=43,
        week=8,
        title="Retrieval-augmented generation from end to end",
        goal="Build a grounded question-answering pipeline that retrieves, cites and refuses.",
        objectives=[
            "Describe every stage of a RAG pipeline",
            "Chunk and index documents with metadata",
            "Assemble a context window within a token budget",
            "Require citations and refuse unsupported questions",
        ],
        concept=(
            "**Retrieval-augmented generation (RAG)** combines a search system with a language model. Offline, documents are parsed, split into chunks, "
            "embedded and indexed. Online, the user's question is embedded, the top-k chunks are retrieved (optionally reranked), and a prompt is assembled "
            "with those chunks as the only allowed evidence. The model must answer from that context, cite source ids, and refuse when the evidence is "
            "insufficient. RAG does not retrain the model; it changes what the model can see. That makes knowledge updatable, attributable and auditable — "
            "but only if retrieval actually finds the right chunks and the prompt enforces grounding."
        ),
        why=(
            "A model's training data is frozen, may be wrong, and cannot answer questions about a private document it has never seen. Fine-tuning is slow and "
            "cannot cite sources. RAG is the default architecture for support assistants, internal search, contract analysis and this platform's document "
            "intelligence features. It also fails in specific, debuggable ways: bad chunking, weak retrieval, context overflow, or a model that ignores the "
            "evidence."
        ),
        real_world=(
            "A contracts assistant retrieves clauses from the user's own agreements and answers with page citations. A support bot retrieves help-centre "
            "articles filtered by product version. A research tool retrieves passages, reranks them and compares sources. "
            "The capstone for this course is exactly this pipeline with authentication, evaluation and an agent interface."
        ),
        analogy=(
            "An open-book exam. The student (model) may be smart, but the answer must come from the pages on the desk (retrieved chunks). "
            "A good exam sets a page budget, numbers the pages for citation, and marks 'not in the provided material' as an acceptable answer. "
            "Handing over the whole library defeats the exercise; handing over the wrong three pages produces confident nonsense."
        ),
        mechanics=[
            "Parse documents and preserve headings, page numbers and ids.",
            "Chunk into overlapping windows of roughly 300–800 tokens, splitting on structure where possible.",
            "Embed chunks with one model and store vectors plus metadata.",
            "Embed the question and retrieve candidates, filtered by permissions.",
            "Rerank or deduplicate, then select chunks within a token budget.",
            "Build a prompt with numbered sources and an explicit grounding rule.",
            "Generate, validate citations, and refuse when evidence is weak.",
            "Log the question, retrieved ids, answer and citation coverage for evaluation.",
        ],
        syntax='''prompt = f"""{SYSTEM}

<context>
[1] {chunk_1}
[2] {chunk_2}
</context>

<question>{question}</question>

Answer only from the context. Cite every claim as [n].
If the context is insufficient, say so and cite nothing."""''',
        syntax_note=(
            "Number sources so citations are unambiguous. Reserve tokens for the answer and keep total context below the model limit. "
            "A retrieval score threshold prevents answering from irrelevant chunks, but tune it on real queries — too high refuses valid questions, "
            "too low invites hallucination. Citations must be validated against the chunks actually supplied."
        ),
        example_title="a minimal grounded pipeline with citations and refusal",
        example_code='''import math
import re
import zlib

DIM = 512
STOPWORDS = {"the", "a", "an", "is", "are", "was", "were", "to", "of", "and", "or", "in", "on", "for", "with", "my", "i", "you", "your", "it", "this", "that", "do", "does", "what", "how"}

def embed(text: str) -> list[float]:
    vector = [0.0] * DIM
    words = [w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOPWORDS]
    for word in words:
        for i in range(len(word) - 2):
            trigram = word[i : i + 3]
            vector[zlib.crc32(trigram.encode()) % DIM] += 1.0
    norm = math.sqrt(sum(v * v for v in vector))
    return [v / norm for v in vector] if norm else vector

def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))

DOCS = [
    {"id": "d1", "title": "Password reset", "text": "Open the sign-in page and choose Forgot password. A reset link is emailed to you and expires in 30 minutes."},
    {"id": "d2", "title": "Account lockout", "text": "After five failed sign-in attempts the account locks for 15 minutes. Wait, then retry or contact support."},
    {"id": "d3", "title": "Refunds", "text": "Refunds are processed within five business days to the original payment method."},
    {"id": "d4", "title": "Two-factor authentication", "text": "Enable two-factor authentication in security settings using an authenticator app."},
]
INDEX = [(doc, embed(doc["title"] + " " + doc["text"])) for doc in DOCS]

def retrieve(question: str, k: int = 2, threshold: float = 0.2):
    query = embed(question)
    ranked = sorted(
        ((cosine(query, vector), doc) for doc, vector in INDEX),
        key=lambda pair: pair[0],
        reverse=True,
    )
    return [(score, doc) for score, doc in ranked if score >= threshold][:k]

def answer(question: str) -> dict:
    hits = retrieve(question)
    if not hits:
        return {"answer": "I do not have enough information in the provided documents.", "citations": []}
    sources = "\\n".join(f"[{i + 1}] {doc['title']}: {doc['text']}" for i, (_, doc) in enumerate(hits))
    prompt = f"Answer only from these sources and cite them.\\n{sources}\\nQuestion: {question}"
    best = hits[0][1]
    citations = [f"[{i + 1}] {doc['id']}" for i, (_, doc) in enumerate(hits)]
    return {
        "answer": f"{best['text']} {citations[0]}",
        "citations": citations,
        "prompt_preview": prompt.splitlines()[0],
        "retrieved": [doc["id"] for _, doc in hits],
    }

print([(round(score, 3), doc["id"]) for score, doc in retrieve("I cannot log in after too many attempts")])
print(answer("How long does a refund take?"))
print(answer("What is the capital of France?"))''',
        line_by_line=[
            "The feature-hashing embedding is deterministic and needs no external service.",
            "Each chunk is embedded once with its title prepended for extra context.",
            "Retrieval ranks all chunks and then applies a score threshold.",
            "Below the threshold, the pipeline returns no hits rather than forcing an answer.",
            "The prompt numbers every source so citations are unambiguous.",
            "The grounding instruction restricts the model to supplied sources.",
            "The answer includes the best passage and its citation label.",
            "The refusal branch has an empty citation list, so the UI can explain why.",
        ],
        output='''[(0.265, 'd2')]
{'answer': 'Refunds are processed within five business days to the original payment method. [1] d3', 'citations': ['[1] d3'], 'prompt_preview': 'Answer only from these sources and cite them.', 'retrieved': ['d3']}
{'answer': 'I do not have enough information in the provided documents.', 'citations': []}''',
        example_note=(
            "This uses lexical trigrams, so it is a pipeline demonstration rather than a semantic one. Replace `embed` with a production embedding model, "
            "add a reranker, and the rest of the architecture — filtering, thresholding, numbering, citing, refusing — stays the same."
        ),
        mistakes=[
            ("Dumping entire documents into the prompt", "Context overflows, cost explodes and relevant details get lost among noise.", "Retrieve and rerank a small set of chunks within a reserved budget."),
            ("No refusal path", "The model answers from prior knowledge and invents support policy.", "Instruct refusal when evidence is absent and enforce a retrieval threshold."),
            ("Citing sources the model never received", "The model may fabricate plausible ids that do not correspond to the context.", "Validate every citation against the supplied source list before display."),
            ("Ignoring permissions in retrieval", "Another user's private text can appear in an answer.", "Filter by owner and access rules inside the vector query."),
        ],
        debug=(
            '''chunks = retriever.search(question, k=50)
prompt = "\\n\\n".join(chunk.text for chunk in chunks)
response = llm.generate(f"Answer using this context:\\n{prompt}\\nQ: {question}")''',
            "The answer omits the key sentence, quotes an unrelated section, and the request sometimes fails with a context-length error.",
            "Fifty chunks were passed without ordering, numbering or a token budget. The relevant passage is buried in the middle — models often underuse "
            "information in the middle of long contexts — and there is no instruction to cite or refuse.",
            "Retrieve a smaller candidate set, rerank, select the top few within a token budget, number the sources, place the most relevant first, "
            "and require citations with a refusal path.",
        ),
        practice=(
            "Extend the pipeline with `rerank(question, hits)` that scores chunks by term overlap and keeps the best three, and a `token_budget` that drops "
            "the lowest-ranked chunks until the estimated tokens fit. Add a question whose answer is absent and show the refusal.",
            '''def rerank(question, hits):
    ...

def build_context(hits, max_chars=800):
    ...
''',
            [
                "Reranking can be a simple heuristic before you add a model-based reranker.",
                "Estimate tokens as characters divided by four, with headroom.",
                "Always keep at least one source if any passed the threshold.",
                "Refusal requires no sources and no fabricated citation.",
            ],
            "A ranked context under budget, plus a refusal for an unrelated question.",
        ),
        summary=[
            "RAG changes what the model can see rather than retraining it.",
            "Parsing, chunking and retrieval quality bound answer quality.",
            "Number sources, require citations and reserve answer tokens.",
            "Refuse when retrieval is weak or empty.",
            "Filter by permissions before ranking.",
        ],
        assignment=(
            "Build a RAG service over ten of your own documents. Implement ingestion, chunking with metadata, embedding, retrieval, a grounded prompt and "
            "citation validation. Create twenty questions, including five unanswerable ones, and record whether each answer was grounded, cited and correct."
        ),
        questions=[
            Q("mcq", "What is the primary purpose of retrieval in RAG?", options=["To retrain the model", "To supply relevant evidence the model did not memorise", "To reduce the model size", "To replace the tokenizer"], correct=1, explanation="Retrieval provides current, private or specific evidence at inference time.", concept="rag purpose", anchor=0),
            Q("mcq", "Which failure is most likely when 40 chunks are stuffed into the prompt?", options=["The model refuses", "Relevant details are diluted and the context limit may be exceeded", "Embeddings change", "Citations become encrypted"], correct=1, explanation="Long, unordered contexts dilute signal, raise cost and risk context overflow.", concept="context budget", anchor=5, difficulty="medium"),
            Q("short_answer", "Why must a RAG system have an explicit refusal path?", accept=["so it does not answer from unsupported prior knowledge", "to avoid hallucinating when evidence is missing", "grounding requires admitting insufficient context"], keywords=["hallucinat", "unsupported"], explanation="Without refusal, the model fills gaps with invented information.", concept="grounding", anchor=3),
            Q("find_error", "A RAG answer cites `[7]` but the prompt only contained sources `[1]`–`[3]`. What is wrong?", options=["Nothing", "the citation was fabricated and must be validated against supplied sources", "the model needs more tokens", "the index is corrupt"], correct=1, explanation="Citations must map to actual supplied sources; fabricated ids break trust and auditability.", concept="citations", anchor=2),
            Q("true_false", "RAG guarantees factual correctness as long as embeddings are used.", options=["True", "False"], correct=1, explanation="RAG improves grounding but retrieval and generation can still fail; evaluation is required.", concept="rag limits", anchor=8),
        ],
        skills=RAG,
    ),
    L(
        day=44,
        week=8,
        title="Evaluating and operating RAG in production",
        goal="Measure retrieval and answer quality, then harden the system for real traffic.",
        objectives=[
            "Build a labelled evaluation set",
            "Compute recall@k, MRR and precision@k",
            "Assess faithfulness and answer relevance",
            "Add guardrails, caching and observability",
        ],
        concept=(
            "RAG quality has two halves. **Retrieval metrics** ask whether the right chunks were found: `recall@k` is the fraction of relevant chunks in the "
            "top k, `precision@k` is the fraction of the top k that are relevant, and **MRR** (mean reciprocal rank) rewards putting the first relevant chunk "
            "near the top. **Generation metrics** ask whether the answer is supported and useful: **faithfulness** (every claim is entailed by the cited "
            "context), **answer relevance** (it addresses the question), and citation correctness. Evaluation needs a small **golden set** of real questions "
            "with labelled relevant chunks and reference answers. Production adds latency and cost budgets, caching, rate limits, guardrails, logging and a "
            "feedback loop for continuous improvement."
        ),
        why=(
            "Without measurement, every RAG change is a guess. A new chunk size might improve one demo query and quietly destroy ten others. "
            "A prompt tweak might make answers sound better while increasing unsupported claims. Stakeholders ask 'is it accurate?' and 'how fast is it?' — "
            "you need numbers, not anecdotes. Evaluation is also the only defence against regressions when you change models, indexes or prompts."
        ),
        real_world=(
            "A document assistant ships only if recall@5 is above 0.9 on a curated set, faithfulness exceeds 0.95 on sampled answers, and p95 latency stays "
            "under four seconds. The team monitors refusal rate, citation coverage, thumbs-down feedback and cost per conversation. "
            "Every prompt or model change runs the same evaluation suite before deployment."
        ),
        analogy=(
            "A restaurant inspection. Retrieval metrics check whether the right ingredients reached the kitchen. Faithfulness checks whether the dish matches "
            "the recipe rather than improvisation. Latency and cost are the service standards. You do not inspect one plate and declare the kitchen safe — "
            "you sample systematically and keep records."
        ),
        mechanics=[
            "Collect 30–100 real questions and label the relevant chunk ids.",
            "Run the pipeline and store retrieved ids, citations, answer and latency.",
            "Compute recall@k, precision@k and MRR for retrieval.",
            "Score faithfulness by checking answer claims against cited contexts.",
            "Score answer relevance, using humans or a calibrated judge model.",
            "Set thresholds and fail the build when a metric regresses.",
            "Monitor production: refusal rate, feedback, latency percentiles and cost.",
        ],
        syntax='''def recall_at_k(retrieved, relevant, k):
    top = set(retrieved[:k])
    return len(top & set(relevant)) / len(relevant) if relevant else 0.0

def reciprocal_rank(retrieved, relevant):
    for position, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant:
            return 1 / position
    return 0.0''',
        syntax_note=(
            "Report metrics with the k you actually use in production. A rise in refusal rate can mean better honesty or worse retrieval — inspect both. "
            "LLM-as-judge is useful for scale but must be validated against human labels and can inherit position and verbosity bias. "
            "Always version the golden set and the pipeline configuration together."
        ),
        example_title="retrieval metrics and a faithfulness check over a small golden set",
        example_code='''CASES = [
    {"q": "reset password", "retrieved": [1, 2, 5], "relevant": [1, 2],
     "answer": "open the sign in page and choose forgot password",
     "contexts": {1: "open the sign in page and choose forgot password", 2: "reset link expires in thirty minutes"}},
    {"q": "account lockout", "retrieved": [3, 2, 4], "relevant": [2],
     "answer": "the account locks for fifteen minutes after five failed attempts",
     "contexts": {2: "the account locks for fifteen minutes after five failed attempts"}},
    {"q": "refund timing", "retrieved": [5, 6, 7], "relevant": [5, 8],
     "answer": "refunds arrive within five business days",
     "contexts": {5: "refunds arrive within five business days"}},
]

def recall_at_k(retrieved, relevant, k=3):
    return len(set(retrieved[:k]) & set(relevant)) / len(relevant) if relevant else 0.0

def precision_at_k(retrieved, relevant, k=3):
    top = retrieved[:k]
    return sum(1 for doc in top if doc in set(relevant)) / len(top) if top else 0.0

def reciprocal_rank(retrieved, relevant):
    for position, doc in enumerate(retrieved, start=1):
        if doc in set(relevant):
            return 1 / position
    return 0.0

def faithfulness(answer, contexts):
    words = set(answer.lower().split())
    evidence = " ".join(contexts.values()).lower()
    return sum(1 for word in words if word in evidence) / len(words) if words else 0.0

rows = []
for case in CASES:
    rows.append((
        case["q"],
        recall_at_k(case["retrieved"], case["relevant"]),
        round(precision_at_k(case["retrieved"], case["relevant"]), 3),
        reciprocal_rank(case["retrieved"], case["relevant"]),
        round(faithfulness(case["answer"], case["contexts"]), 2),
    ))

for row in rows:
    print(row)

print("mean recall@3:", round(sum(r[1] for r in rows) / len(rows), 3))
print("mrr:", round(sum(r[3] for r in rows) / len(rows), 3))
print("mean faithfulness:", round(sum(r[4] for r in rows) / len(rows), 3))''',
        line_by_line=[
            "Each case stores what the system retrieved, what was truly relevant, and the generated answer with its cited contexts.",
            "Recall counts relevant ids that made the top k, divided by all relevant ids.",
            "Precision counts how many of the returned k were relevant.",
            "Reciprocal rank uses the position of the first relevant result.",
            "The faithfulness check measures answer-word support in the cited contexts — a crude but useful proxy.",
            "The loop runs the same metrics over every case.",
            "Per-case rows expose failures, not just averages.",
            "Mean recall and MRR summarise retrieval; mean faithfulness summarises grounding.",
        ],
        output='''('reset password', 1.0, 0.667, 1.0, 1.0)
('account lockout', 1.0, 0.333, 0.5, 1.0)
('refund timing', 0.5, 0.333, 1.0, 1.0)
mean recall@3: 0.833
mrr: 0.833
mean faithfulness: 1.0''',
        example_note=(
            "The refund case exposes a retrieval gap: one relevant chunk was never retrieved, so recall is 0.5 despite a faithful answer. "
            "Token-overlap faithfulness is optimistic — a real evaluator checks entailment, often with a calibrated judge plus human review."
        ),
        mistakes=[
            ("Reporting only an average", "Averages hide cases where recall is zero or citations are fabricated.", "Report per-case results, the distribution and worst cases alongside the mean."),
            ("Using a golden set written after seeing the answers", "The set is biased toward what the system already does.", "Create questions from real user language before tuning, and keep a held-out subset."),
            ("Treating the judge model as ground truth", "Judges have position bias, verbosity bias and blind spots.", "Calibrate against human labels and audit a sample regularly."),
            ("Monitoring only latency", "A fast system that has stopped citing sources looks healthy while being untrustworthy.", "Monitor refusal rate, citation coverage, faithfulness samples and user feedback too."),
        ],
        debug=(
            '''retrieved = search(question, k=3)
answer = generate(question, retrieved)
print("accuracy: 1.0")''',
            "accuracy: 1.0 — yet users report unsupported answers and missing documents.",
            "The script reports a single fabricated number: there is no labelled data, no definition of accuracy, no retrieval check and no faithfulness check. "
            "It cannot detect regressions because nothing is measured.",
            "Build a golden set with relevant ids and reference answers, compute recall@k and MRR, sample faithfulness and citation validity, and track these "
            "metrics per release with thresholds that fail the build.",
        ),
        practice=(
            "Expand the golden set to eight cases, including two unanswerable questions. Add citation validity (every cited id must be in the retrieved set) "
            "and refusal correctness. Produce a table with per-case pass/fail and an overall release decision.",
            '''def citation_valid(answer_citations, retrieved_ids):
    ...

def refusal_correct(answer, expected_answerable):
    ...
''',
            [
                "An unanswerable case passes only if the system refuses.",
                "An answerable case passes if recall@3 is 1 and citations are valid.",
                "Report the failing case ids explicitly.",
                "A release gate needs thresholds agreed before looking at results.",
            ],
            "A pass/fail table, two identified failures, and a clear ship/no-ship recommendation with reasons.",
        ),
        summary=[
            "Evaluate retrieval with recall@k, precision@k and MRR.",
            "Evaluate generation with faithfulness, relevance and citation validity.",
            "Use a golden set of real questions, including unanswerable ones.",
            "Calibrate any judge model against human labels.",
            "Gate releases on metrics and monitor production behaviour.",
        ],
        assignment=(
            "Create an evaluation report for your RAG service: 30 questions, retrieval metrics, faithfulness samples, latency p50/p95 and cost per answer. "
            "Include three failure analyses and a prioritised improvement plan. Add a CI script that fails when recall@5 drops below 0.85 or citation validity below 1.0."
        ),
        questions=[
            Q("mcq", "What does recall@5 measure?", options=["How many answers are correct", "The fraction of relevant chunks present in the top five", "The model's speed", "The number of citations"], correct=1, explanation="Recall@k is the share of all relevant chunks that appear in the top k retrieved results.", concept="retrieval metrics", anchor=1),
            Q("predict_output", "Retrieved ids are [4, 9, 2] and relevant ids are [2, 9]. What is MRR?", options=["1.0", "0.5", "0.667", "0.333"], correct=1, explanation="The first relevant id is 9 at position 2, so reciprocal rank = 1/2 = 0.5.", concept="mrr", anchor=4),
            Q("short_answer", "What does faithfulness mean for a RAG answer?", accept=["every claim is supported by the cited context", "the answer is entailed by the retrieved evidence", "no unsupported statements"], keywords=["supported", "evidence"], explanation="Faithfulness checks that claims can be traced to the supplied context rather than the model's priors.", concept="faithfulness", anchor=3, difficulty="medium"),
            Q("find_error", "A team evaluates only questions they wrote after testing the system. What is the risk?", options=["Nothing", "the golden set is biased toward known successes and overstates quality", "latency increases", "embeddings degrade"], correct=1, explanation="Post-hoc questions leak which cases already work, inflating measured quality.", concept="evaluation bias", anchor=2),
            Q("true_false", "A drop in refusal rate is always an improvement.", options=["True", "False"], correct=1, explanation="It may mean the system became more willing to answer without evidence; inspect faithfulness alongside it.", concept="monitoring", anchor=8),
        ],
        skills=EVAL,
    ),
    L(
        day=45,
        week=8,
        title="Agents, tool use and the enterprise capstone",
        goal="Design a bounded agent and ship the complete document-intelligence platform.",
        objectives=[
            "Explain the observe-plan-act loop",
            "Define safe tool schemas and execution limits",
            "Handle tool errors and require approval for destructive actions",
            "Complete the capstone with tests, evaluation and documentation",
        ],
        concept=(
            "An **agent** is a language model placed in a loop with tools. The model receives a goal and a list of tool schemas, chooses a tool call, the runtime "
            "executes it and returns an observation, and the loop repeats until the model produces a final answer or a limit is reached. "
            "Reliable agents are **bounded** and **observable**: maximum steps, token and time budgets, an allowlist of tools, validated arguments, timeouts, "
            "and a trace of every decision. Tools are the security boundary — a search tool can read private data, a shell tool can destroy a machine. "
            "High-impact actions require explicit human approval. Prefer a deterministic workflow when the steps are known; an agent adds value only when the "
            "path must be decided at runtime."
        ),
        why=(
            "Agents are where LLM errors become actions. An unbounded loop can burn budget; a prompt-injected tool result can redirect the plan; an "
            "over-privileged tool can delete data. Interviewers and production incidents both focus on these failure modes. The capstone proves you can "
            "combine retrieval, tools, auth and evaluation into one system that is useful and contained."
        ),
        real_world=(
            "A document analyst agent searches the user's corpus, summarises a contract, compares two policies and drafts a memo with citations. "
            "A support agent looks up an order, checks policy and drafts a reply without sending it. A coding agent proposes a patch but requires approval "
            "before writing files. The capstone is the document analyst, with the mentor as a second, read-only agent."
        ),
        analogy=(
            "A junior analyst with a keycard. They can enter the archive (search), use a calculator, and draft documents, but they cannot approve payments or "
            "leave the building with files. Their manager reviews the plan after three steps and signs off before anything destructive. Every action is written "
            "in a log, so a bad outcome can be traced to a specific decision."
        ),
        mechanics=[
            "Define tools with name, description, JSON schema and a strict executor.",
            "Give the model the goal, constraints and available tools.",
            "Parse a tool call; validate arguments against the schema.",
            "Authorise the call for the current user and enforce a timeout.",
            "Return the observation, including structured errors, to the model.",
            "Stop at a final answer, max steps, budget exhaustion or repeated failure.",
            "Log a trace of calls, durations and outcomes for audit and evaluation.",
            "Require confirmation for writes, deletions or external side effects.",
        ],
        syntax='''TOOLS = {
    "search_documents": {
        "description": "Search the user's documents. Read-only.",
        "schema": {"query": "str", "top_k": "int"},
        "run": search_documents,
    },
    "calculator": {
        "description": "Evaluate arithmetic.",
        "schema": {"expression": "str"},
        "run": safe_calculate,
    },
}

for step in range(MAX_STEPS):
    action = model.next_action(goal, history, list(TOOLS))
    if action.kind == "final":
        return action.answer
    observation = execute(TOOLS[action.name], action.arguments)
    history.append((action, observation))''',
        syntax_note=(
            "The model proposes; your runtime disposes. Never pass raw model output to `eval`, a shell or SQL. Validate types, lengths and allowed values, "
            "and resolve permissions from the authenticated user, not from the model's argument. Cap steps and total tokens, and make the trace "
            "human-readable so failures can be diagnosed."
        ),
        example_title="a bounded agent with a scripted policy and a safe tool allowlist",
        example_code='''import ast
import operator

DOCS = [
    {"id": "d1", "text": "The Standard plan costs 49 dollars per seat per month."},
    {"id": "d2", "text": "The Enterprise plan costs 99 dollars per seat per month and includes SSO."},
]

def search_documents(query: str, top_k: int = 2) -> list[dict]:
    terms = set(query.lower().split())
    scored = [
        (len(terms & set(doc["text"].lower().split())), doc)
        for doc in DOCS
    ]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [doc for score, doc in scored[:top_k] if score > 0]

OPS = {ast.Add: operator.add, ast.Mult: operator.mul, ast.Sub: operator.sub}

def safe_calculate(expression: str) -> float:
    def evaluate(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](evaluate(node.left), evaluate(node.right))
        raise ValueError("unsupported expression")
    return evaluate(ast.parse(expression, mode="eval").body)

TOOLS = {"search_documents": search_documents, "safe_calculate": safe_calculate}

SCRIPT = [
    ("search_documents", {"query": "enterprise plan price"}),
    ("safe_calculate", {"expression": "99 * 12"}),
    ("final", {"answer": "Enterprise costs 99 per seat per month, or 1188 per seat per year."}),
]

def run_agent(goal: str, max_steps: int = 4) -> dict:
    trace = []
    for step, (name, arguments) in enumerate(SCRIPT[:max_steps], start=1):
        if name == "final":
            trace.append((step, "final", arguments["answer"]))
            return {"answer": arguments["answer"], "steps": step, "trace": trace}
        if name not in TOOLS:
            trace.append((step, name, "blocked: tool not allowed"))
            continue
        try:
            observation = TOOLS[name](**arguments)
            trace.append((step, name, observation))
        except (ValueError, TypeError) as error:
            trace.append((step, name, f"tool error: {error}"))
    return {"answer": "Stopped: step limit reached", "steps": max_steps, "trace": trace}

result = run_agent("Compare enterprise pricing and annualise it")
for entry in result["trace"]:
    print(entry)
print("answer:", result["answer"])
print("blocked test:", run_agent("x", max_steps=1)["answer"])''',
        line_by_line=[
            "Tool implementations are ordinary Python functions with narrow, typed responsibilities.",
            "Search returns only matching documents and never mutates state.",
            "The calculator parses with `ast` and allows only add, subtract and multiply — never `eval` on raw text.",
            "The allowlist maps names to callables; anything absent cannot run.",
            "The scripted policy stands in for a model's tool choices so the example is deterministic.",
            "The loop enforces `max_steps`, the primary protection against runaway agents.",
            "Unknown tools are blocked and recorded rather than executed.",
            "Tool exceptions become observations the policy can react to, not crashes.",
            "Exhausting the limit returns a clear stop message with the trace.",
            "The short-budget test demonstrates the step guard in isolation.",
        ],
        output='''(1, 'search_documents', [{'id': 'd2', 'text': 'The Enterprise plan costs 99 dollars per seat per month and includes SSO.'}, {'id': 'd1', 'text': 'The Standard plan costs 49 dollars per seat per month.'}])
(2, 'safe_calculate', 1188)
(3, 'final', 'Enterprise costs 99 per seat per month, or 1188 per seat per year.')
answer: Enterprise costs 99 per seat per month, or 1188 per seat per year.
blocked test: Stopped: step limit reached''',
        example_note=(
            "A real agent replaces the script with model tool-calling, but the runtime rules are identical: allowlist, validate arguments, bound steps, "
            "catch tool errors, trace every call, and require approval before any write. The model is the planner, never the authority."
        ),
        mistakes=[
            ("Unbounded agent loops", "A confused model repeats tools until the budget is gone.", "Set max steps, max tokens and a wall-clock deadline, and return a partial result with the trace."),
            ("Using `eval` for a calculator", "Model or user text can execute arbitrary Python.", "Parse a restricted AST or use a dedicated expression library."),
            ("Passing the raw prompt to tools", "Prompt injection in a document can trigger privileged actions.", "Treat tool output and arguments as data; authorise every call against the real user and allowlist."),
            ("Auto-executing destructive actions", "A wrong plan deletes files or sends emails.", "Require explicit human confirmation and support undo where possible."),
        ],
        debug=(
            '''for step in range(100):
    action = model.next_action(goal, history)
    result = TOOLS[action.name](**action.arguments)
    history.append(result)
    if "done" in result.lower():
        break
print(result)''',
            "After 100 steps the loop ends, having made 100 searches; token cost is enormous and the final result is unrelated to the goal.",
            "There is no step budget tied to the task, no final-answer protocol, no argument validation and no loop detection. "
            "The string check `'done' in result` is an unreliable stop condition.",
            "Give the model an explicit `final` action, cap steps and tokens, validate arguments, detect repeated identical calls, and return a clear "
            "stopped status with the trace when a limit is hit.",
        ),
        practice=(
            "Add a `compare_documents` tool and a `draft_memo` tool that only writes to a sandbox dictionary. Give the agent a budget of five steps, "
            "record a trace, and require an approval token before `draft_memo` executes. Test an unknown tool, a tool exception and budget exhaustion.",
            '''def draft_memo(title: str, body: str, approved: bool = False):
    if not approved:
        raise PermissionError("approval required")
    ...
''',
            [
                "Approval should be a runtime check, not a prompt instruction.",
                "Record every attempted call, including blocked ones.",
                "A tool error must not crash the loop.",
                "Budget exhaustion should return a structured status.",
            ],
            "A five-entry trace with one blocked call, one approval denial and a structured stop on the sixth step.",
        ),
        summary=[
            "An agent is a model in a bounded tool-use loop.",
            "Tools are the security boundary; allowlist and validate them.",
            "Cap steps, tokens and time, and trace every decision.",
            "Require approval for destructive or external actions.",
            "Prefer deterministic workflows when the path is known.",
        ],
        assignment=(
            "Capstone: ship the Document Intelligence Platform. Requirements: JWT auth with per-user isolation; document upload and parsing; chunking with "
            "metadata; embeddings stored in PostgreSQL with pgvector; RAG answers with validated citations and refusals; an agent with search, compare and "
            "draft tools plus approvals; an evaluation set of at least 30 questions with recall@5, faithfulness and latency reported; admin CRUD; "
            "a responsive UI; Docker Compose; and a README with architecture, setup, test commands and known limitations."
        ),
        questions=[
            Q("mcq", "What is the core loop of an agent?", options=["Train, evaluate, deploy", "Observe, choose a tool, act, observe the result", "Embed, index, retrieve", "Hash, sign, verify"], correct=1, explanation="The model observes state, selects an action or final answer, the runtime executes it, and the observation feeds the next step.", concept="agent loop", anchor=0),
            Q("mcq", "Which control most directly prevents runaway cost?", options=["A longer system prompt", "A maximum step and token budget enforced by the runtime", "Higher temperature", "More tools"], correct=1, explanation="Runtime limits cap the number of model and tool calls regardless of model behavior.", concept="budgets", anchor=3),
            Q("short_answer", "Why is `eval(expression)` unacceptable for an agent calculator?", accept=["it can execute arbitrary code", "model or user input becomes executable Python", "it is a remote code execution risk"], keywords=["arbitrary code", "execute"], explanation="`eval` runs any Python expression, so untrusted input becomes code execution.", concept="tool safety", anchor=2, difficulty="medium"),
            Q("find_error", "An agent may send emails as soon as the model requests it. What is missing?", options=["A larger context window", "human approval and an authorization check for destructive actions", "More embeddings", "A lower temperature"], correct=1, explanation="External side effects require explicit confirmation and user-scoped authorization.", concept="approvals", anchor=6),
            Q("true_false", "An agent should be used even when a fixed sequence of steps solves the task.", options=["True", "False"], correct=1, explanation="A deterministic workflow is cheaper, faster and easier to test; agents are for runtime path decisions.", concept="agent design", anchor=8),
        ],
        skills=AGENTS,
    ),
]
