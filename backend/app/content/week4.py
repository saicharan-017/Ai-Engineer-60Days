from .schema import L, Q

PY = ["Python"]
OOP = ["Python", "Backend"]
SQL = ["SQL"]

DAYS = [
    L(
        day=19,
        week=4,
        title="Object-oriented programming: modelling real things",
        goal="Create classes with attributes and methods, and explain why OOP exists.",
        objectives=["Define classes and create objects", "Write __init__ and methods", "Use self correctly", "Model a real domain object"],
        concept=(
            "A **class** is a blueprint for objects. An **object** (instance) bundles data (**attributes**) with behaviour (**methods**). "
            "`__init__` initialises a new instance, and `self` refers to that specific object. OOP lets you model a domain as types "
            "rather than loose dictionaries and functions."
        ),
        why=(
            "As systems grow, related data and rules must stay together. A `Document` should know its pages and how to summarise itself. "
            "Classes make contracts explicit, support reuse through inheritance, and keep validation close to the data it protects."
        ),
        real_world=(
            "FastAPI uses classes for request and response models. SQLAlchemy models are classes mapped to tables. An AI agent may be an object "
            "holding tools, memory and a model client. SDKs are almost entirely classes."
        ),
        analogy=(
            "A class is a cookie cutter, and objects are cookies. The cutter defines the shape, but each cookie can have its own icing. "
            "`self` means 'this particular cookie', not the cutter or another cookie."
        ),
        mechanics=[
            "Define a class with `class Name:` using PascalCase.",
            "`__init__(self, ...)` runs automatically when you call `Name(...)`.",
            "Assign attributes with `self.attribute = value` so each object keeps its own data.",
            "Methods are functions whose first parameter is `self`.",
            "`__str__` provides a readable string representation for print().",
        ],
        syntax='''class StudySession:
    def __init__(self, day, minutes):
        self.day = day
        self.minutes = minutes

    def is_focused(self):
        return self.minutes >= 60

    def __str__(self):
        return f"Day {self.day}: {self.minutes} minutes"

session = StudySession(19, 95)
print(session)
print(session.is_focused())''',
        syntax_note=(
            "Attributes are accessed with dot notation. A method call such as `session.is_focused()` automatically passes `session` as `self`. "
            "You rarely pass self explicitly."
        ),
        example_title="modelling expenses as objects",
        example_code='''class Expense:
    def __init__(self, title, amount, category="general"):
        self.title = title
        self.amount = amount
        self.category = category

    def summary(self):
        return f"{self.title} — ₹{self.amount:.2f} ({self.category})"

expenses = [
    Expense("Course", 499),
    Expense("Book", 250, "study"),
    Expense("Lunch", 120, "food"),
]
total = sum(expense.amount for expense in expenses)
for expense in expenses:
    print(expense.summary())
print(f"Total: ₹{total:.2f}")''',
        line_by_line=[
            "The class defines the blueprint for an expense.",
            "`__init__` stores three attributes on each new instance; the optional category defaults to general.",
            "`summary` is a method that reads the instance's own attributes.",
            "Three instances are created with different data.",
            "The generator expression sums the amount attribute across objects.",
            "Each object formats itself through its method, then the total is printed.",
        ],
        output="""Course — ₹499.00 (general)
Book — ₹250.00 (study)
Lunch — ₹120.00 (food)
Total: ₹869.00""",
        mistakes=[
            ("class expense:", "Class names should be PascalCase by convention; lowercase is legal but misleading.", "Use `class Expense:`."),
            ("def __init__(self):\n    title = title", "Without self, the value is a local variable and disappears.", "Use `self.title = title`."),
            ("def summary():", "Instance methods need self as the first parameter.", "Define `def summary(self):`."),
            ("Expense()  # missing arguments", "Required constructor arguments were not supplied.", "Provide them, or give defaults in `__init__`."),
        ],
        debug=(
            'class Expense:\n    def __init__(self, title):\n        title = title\n\nexpense = Expense("Course")\nprint(expense.title)',
            'Traceback (most recent call last):\n  File "main.py", line 6, in <module>\n    print(expense.title)\nAttributeError: \'Expense\' object has no attribute \'title\'',
            "`title = title` assigns to a local parameter inside __init__ and then discards it. No attribute was ever attached to the object.",
            "Use `self.title = title`. Whenever an attribute is missing, check that it was assigned on `self` in the constructor or a method.",
        ),
        practice=(
            "Create a `Lesson` class with day, title, minutes and skills. Add `summary()` and `is_long()`. "
            "Create three lessons, print each summary, and print how many are longer than 90 minutes.",
            "class Lesson:\n    def __init__(self, day, title, minutes, skills):\n        ...\n",
            ["Store every value on self.", "Use a method for the summary string.", "Use a generator or loop to count long lessons."],
            "Three summaries and a count of lessons over 90 minutes.",
        ),
        summary=[
            "Classes combine data and behaviour.",
            "`__init__` initialises each instance; `self` is that instance.",
            "Methods read and update object state.",
            "Objects model domain concepts better than loose dicts once rules appear.",
        ],
        assignment=(
            "Model the Expense Tracker with an `Expense` class and an `ExpenseBook` class that holds a list, adds validated expenses, "
            "filters by category and computes totals. Save/load the book as JSON. Keep the CLI separate."
        ),
        questions=[
            Q("mcq", "What does `self` refer to inside an instance method?", options=["The class itself", "The current object", "The first argument passed by the caller", "A global variable"], correct=1, explanation="`self` is the specific instance on which the method was called.", concept="objects", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nclass Counter:\n    def __init__(self):\n        self.value = 0\n    def add(self, n):\n        self.value += n\n\nc = Counter()\nc.add(3)\nc.add(4)\nprint(c.value)\n```", options=["3", "4", "7", "0"], correct=2, explanation="Each call mutates the same instance's value, accumulating to 7.", concept="object state", anchor=2),
            Q("find_error", "Why does accessing `expense.title` raise AttributeError?\n\n```python\nclass Expense:\n    def __init__(self, title):\n        title = title\n```", options=["title is private", "the attribute was never assigned to self", "init cannot take arguments", "print is missing"], correct=1, explanation="The local parameter was reassigned but no `self.title` attribute exists.", concept="attributes", anchor=4),
            Q("short_answer", "Why is a class often better than a dictionary for a domain object?", accept=["it keeps data and behaviour together", "it can validate and encapsulate rules", "it provides methods and a clear contract", "it is more structured than a dict"], keywords=["behaviour", "method"], explanation="A class binds data to the rules and behaviour that operate on it, producing a clearer and safer contract than a loose dictionary.", concept="OOP purpose", anchor=5, difficulty="medium"),
            Q("true_false", "Each object created from a class has its own attribute values.", options=["True", "False"], correct=0, explanation="Attributes assigned to self are per-instance, even though methods are shared by the class.", concept="instances", anchor=8),
        ],
        skills=OOP,
    ),
    L(
        day=20,
        week=4,
        title="Inheritance and polymorphism",
        goal="Reuse behaviour with inheritance and write code that works across related types.",
        objectives=["Create subclasses with super()", "Override methods", "Use isinstance safely", "Recognise when composition is better"],
        concept=(
            "**Inheritance** lets a subclass reuse and extend a parent class. **Polymorphism** means different classes can respond to the same method call "
            "in their own way. The caller asks for behaviour, not for a specific class. `super()` calls the parent implementation."
        ),
        why=(
            "Shared behaviour should live in one place. Different document types may all support `.summarise()`, and an AI pipeline can process "
            "PDF, text and web documents through the same interface. This reduces conditionals and makes new types easy to add."
        ),
        real_world=(
            "Embedding providers (Gemini, OpenAI) share an interface with different internals. Database repositories expose the same methods. "
            "FastAPI's exception classes inherit from HTTPException and customise status codes."
        ),
        analogy=(
            "A parent class is a general recipe for soup. Subclasses are tomato soup and lentil soup: they inherit the basic method, "
            "then override one step. A diner asking for 'soup' does not care which recipe runs — the bowl arrives either way."
        ),
        mechanics=[
            "Declare `class Child(Parent):`.",
            "Call `super().__init__(...)` to initialise parent state.",
            "Override a method by defining the same name in the child.",
            "Calling the method dispatches to the most specific implementation.",
            "Use composition (holding another object) when the relationship is 'has a', not 'is a'.",
        ],
        syntax='''class Document:
    def __init__(self, title):
        self.title = title

    def kind(self):
        return "document"

class PDFDocument(Document):
    def kind(self):
        return "pdf"

doc = PDFDocument("Policy")
print(doc.kind(), isinstance(doc, Document))''',
        syntax_note=(
            "Prefer shallow hierarchies. If a subclass would need to ignore most inherited behaviour, composition is probably a better fit. "
            "`isinstance` is useful at boundaries, but excessive type-checking usually means polymorphism was not used well."
        ),
        example_title="one pipeline, several document types",
        example_code='''class Document:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

    def chunks(self):
        return self.pages

class PDFDocument(Document):
    def chunks(self):
        return [f"[{self.title} p{i + 1}] {page}" for i, page in enumerate(self.pages)]

class TextDocument(Document):
    def chunks(self):
        return [page.strip() for page in self.pages if page.strip()]

documents = [
    PDFDocument("Policy", ["Leave rules", "Security rules"]),
    TextDocument("Notes", ["  RAG basics  ", ""]),
]
for document in documents:
    print(document.title, "->", document.chunks())''',
        line_by_line=[
            "The base class holds shared title and page data.",
            "Its default chunks method simply returns the pages.",
            "PDFDocument overrides chunks to add page citations.",
            "TextDocument overrides chunks to clean whitespace and drop empties.",
            "Both subclasses are treated uniformly in one list.",
            "The loop calls chunks without checking the concrete type — that is polymorphism.",
        ],
        output="""Policy -> ['[Policy p1] Leave rules', '[Policy p2] Security rules']
Notes -> ['RAG basics']""",
        mistakes=[
            ("super()  # without .__init__", "Just calling super() does not initialise the parent.", "Use `super().__init__(...)`."),
            ("Forgetting super().__init__ in a subclass with extra attributes", "Parent attributes may be missing, causing AttributeError later.", "Initialise the parent first, then add child state."),
            ("class PDF(Document):\n    def __init__(self, title):\n        self.title = title", "Duplicating parent initialisation invites drift.", "Call `super().__init__(title)`."),
            ("Using inheritance for a has-a relationship", "A car has an engine; it is not an engine.", "Use composition: `self.engine = Engine()`."),
        ],
        debug=(
            'class Document:\n    def __init__(self, title):\n        self.title = title\n\nclass PDF(Document):\n    def __init__(self, title, pages):\n        self.pages = pages\n\npdf = PDF("Policy", ["page"])\nprint(pdf.title)',
            'Traceback (most recent call last):\n  File "main.py", line 9, in <module>\n    print(pdf.title)\nAttributeError: \'PDF\' object has no attribute \'title\'',
            "The subclass defines its own __init__ and therefore replaces the parent constructor. It never calls the parent, so title is never assigned.",
            "Add `super().__init__(title)` as the first line of PDF.__init__, then assign pages. Explicitly calling the parent is the contract.",
        ),
        practice=(
            "Create a base `EmbeddingProvider` with a `name` and an `embed(text)` method that raises NotImplementedError. "
            "Subclass it twice with fake vectors of different lengths, store both in a list, and call embed on each through the same interface.",
            "class EmbeddingProvider:\n    def __init__(self, name):\n        self.name = name\n    def embed(self, text):\n        raise NotImplementedError\n",
            ["Call super().__init__(name) in each subclass.", "Return a deterministic fake list such as [0.1] * n.", "Iterate over the list without checking types."],
            "Two provider names printed with vectors of different dimensions.",
        ),
        summary=[
            "Inheritance shares behaviour from a parent.",
            "Overriding customises a method; polymorphism lets callers stay generic.",
            "`super().__init__` preserves parent state.",
            "Composition is often better than deep inheritance.",
        ],
        assignment=(
            "Refactor the Expense Tracker's output layer: a base `Exporter` with `export(expenses)`, plus `JSONExporter` and `CSVExporter`. "
            "Select the exporter through one variable and export the same data through both interfaces."
        ),
        questions=[
            Q("mcq", "What does `super().__init__(...)` do?", options=["Creates a new subclass", "Calls the parent constructor", "Deletes the parent", "Makes an attribute private"], correct=1, explanation="It invokes the parent class's initialiser so inherited state is set up correctly.", concept="inheritance", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nclass A:\n    def label(self):\n        return \"A\"\n\nclass B(A):\n    def label(self):\n        return \"B\"\n\nprint(B().label())\n```", options=["A", "B", "AB", "Error"], correct=1, explanation="B overrides label, so the most specific implementation runs.", concept="polymorphism", anchor=2),
            Q("find_error", "Why may an inherited attribute be missing after defining a child __init__?", options=["Python deletes parent attributes", "the child constructor replaced the parent without calling super", "attributes are always private", "the parent class is abstract"], correct=1, explanation="A child __init__ overrides the parent constructor. Without super().__init__, parent state is never created.", concept="constructor inheritance", anchor=4, difficulty="medium"),
            Q("short_answer", "What does polymorphism allow a caller to do?", accept=["call the same method on different types", "treat different objects through one interface", "use different types without type checks"], keywords=["same", "interface"], explanation="The caller invokes a shared method name and each type supplies its own implementation.", concept="polymorphism", anchor=5, difficulty="medium"),
            Q("true_false", "Inheritance is the right choice whenever one class contains another object.", options=["True", "False"], correct=1, explanation="Containment is a has-a relationship and should use composition, not inheritance.", concept="composition", anchor=8),
        ],
        skills=OOP,
    ),
    L(
        day=21,
        week=4,
        title="Encapsulation, abstraction and dataclasses",
        goal="Protect invariants with properties and express data classes concisely.",
        objectives=["Apply naming conventions for internal state", "Use @property for validation", "Define abstract interfaces with ABC", "Use dataclasses for records"],
        concept=(
            "**Encapsulation** keeps an object's state consistent by controlling how it is changed. **Abstraction** exposes a simple interface while hiding "
            "implementation detail. Python signals internal attributes with a leading underscore and uses `@property` for validated access. "
            "`@dataclass` generates boilerplate for data-holding classes."
        ),
        why=(
            "If any code can set `account.balance = -999`, your business rules are meaningless. Properties enforce invariants. "
            "Abstract base classes make interfaces explicit, and dataclasses remove repetitive constructor code for pure data."
        ),
        real_world=(
            "A user account must never have a negative XP total. An API response model should be immutable once built. "
            "Payment, storage and model-provider interfaces are defined abstractly so implementations can be swapped."
        ),
        analogy=(
            "A car's dashboard exposes a speedometer and pedals — an abstraction. The engine's internal wiring is hidden. "
            "The fuel gauge refuses impossible values; that is encapsulation protecting state."
        ),
        mechanics=[
            "Prefix internal attributes with `_` as a social contract, not a hard lock.",
            "Use `@property` for a computed or validated read.",
            "Use `@name.setter` to validate before assigning.",
            "Use `ABC` and `@abstractmethod` to require subclasses to implement behaviour.",
            "Use `@dataclass` for simple records with generated init, repr and equality.",
        ],
        syntax='''from dataclasses import dataclass

@dataclass
class Skill:
    name: str
    mastery: float = 0.0

    def is_strong(self) -> bool:
        return self.mastery >= 0.75

print(Skill("Python", 0.8))
print(Skill("Python", 0.8).is_strong())''',
        syntax_note=(
            "Dataclass field order matters. Use `field(default_factory=list)` for mutable defaults. "
            "Properties look like attributes to the caller but run code, so validation cannot be bypassed accidentally."
        ),
        example_title="a validated mastery score",
        example_code='''from dataclasses import dataclass

@dataclass
class Mastery:
    skill: str
    _score: float = 0.0

    @property
    def score(self) -> float:
        return self._score

    @score.setter
    def score(self, value: float) -> None:
        if not 0 <= value <= 1:
            raise ValueError("Mastery must be between 0 and 1")
        self._score = value

    @property
    def label(self) -> str:
        return "strong" if self._score >= 0.75 else "developing"

m = Mastery("RAG", 0.4)
print(m.label)
m.score = 0.8
print(m.label, m.score)
try:
    m.score = 1.5
except ValueError as error:
    print("Rejected:", error)''',
        line_by_line=[
            "The dataclass generates an initialiser accepting skill and an internal score.",
            "The property exposes a read-only-looking interface backed by _score.",
            "The setter validates the range before mutating state.",
            "The label property derives a human-readable status from the score.",
            "Assigning through `m.score` invokes the setter, so validation runs.",
            "An invalid assignment raises ValueError and leaves the previous value intact.",
        ],
        output="""developing
strong 0.8
Rejected: Mastery must be between 0 and 1""",
        mistakes=[
            ("Using a leading underscore and claiming it is truly private", "Python has no enforced private attributes; `_x` is a convention.", "Protect invariants with properties and clear APIs."),
            ("Defining a property without a setter then assigning to it", "Assignment raises AttributeError because no setter exists.", "Add a setter or make the value read-only intentionally."),
            ("A property setter that does not validate", "It provides no protection and adds complexity.", "Validate every invariant in the setter."),
            ("@dataclass with `items: list = []`", "Mutable defaults are shared and raise an error in modern dataclasses.", "Use `field(default_factory=list)`."),
        ],
        debug=(
            'from dataclasses import dataclass\n\n@dataclass\nclass Student:\n    name: str\n    skills: list = []\n\ns = Student("Ada")',
            'ValueError: mutable default <class \'list\'> for field skills is not allowed: use default_factory',
            "A shared mutable default would be created once and reused by every Student. Dataclasses reject it to prevent aliasing bugs.",
            "Import field and use `skills: list = field(default_factory=list)`. This creates a fresh list for each instance.",
        ),
        practice=(
            "Build a `StudyGoal` dataclass with target_hours and completed_hours. Add a validated `progress` property (0–100), "
            "a `log(minutes)` method that cannot exceed 100%, and test valid and invalid input.",
            "from dataclasses import dataclass\n\n@dataclass\nclass StudyGoal:\n    target_hours: float\n    completed_hours: float = 0.0\n",
            ["Guard against a zero target.", "Clamp or reject values that exceed the target.", "Use round(..., 1) for display."],
            "A progress value between 0 and 100 that updates as minutes are logged, with invalid input rejected.",
        ),
        summary=[
            "Encapsulation protects invariants; abstraction hides implementation detail.",
            "Properties let attribute syntax run validation.",
            "ABCs define explicit interfaces.",
            "Dataclasses remove record boilerplate; use default_factory for mutable fields.",
        ],
        assignment=(
            "Refactor the Expense class to protect `amount` with a property, reject negative values, and add a read-only `is_large` property. "
            "Add a `Project` dataclass with a milestone list and a progress property, then serialise both to JSON."
        ),
        questions=[
            Q("mcq", "What is the main purpose of a property setter?", options=["To make code longer", "To validate or transform before assigning", "To hide the class", "To create a subclass"], correct=1, explanation="A setter runs code on assignment, which is the right place to enforce invariants.", concept="encapsulation", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nfrom dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: int\n    y: int\n\nprint(Point(1, 2))\n```", options=["(1, 2)", "Point(x=1, y=2)", "{'x': 1, 'y': 2}", "Error"], correct=1, explanation="Dataclasses generate a readable repr showing field names and values.", concept="dataclasses", anchor=2),
            Q("find_error", "Why is a mutable list default invalid in a dataclass?", options=["lists are not allowed", "it would be shared across instances", "dataclasses need tuples", "the type hint is wrong"], correct=1, explanation="A single default list would be reused by every instance, causing aliasing. Use default_factory.", concept="dataclass fields", anchor=4, difficulty="medium"),
            Q("short_answer", "What is the difference between encapsulation and abstraction?", accept=["encapsulation protects state", "abstraction hides implementation behind an interface", "encapsulation controls access, abstraction simplifies usage"], keywords=["state", "hide"], explanation="Encapsulation protects and controls state; abstraction exposes a simple interface while hiding implementation details.", concept="OOP principles", anchor=5, difficulty="medium"),
            Q("true_false", "A single underscore makes an attribute truly inaccessible from outside the class.", options=["True", "False"], correct=1, explanation="It is a convention only. Python still allows access; properties provide real control over mutation.", concept="encapsulation", anchor=8),
        ],
        skills=OOP,
    ),
    L(
        day=22,
        week=4,
        title="Git and GitHub: version control you can trust",
        goal="Track changes, branch safely and collaborate through pull requests.",
        objectives=["Initialise and inspect a repository", "Stage, commit and review changes", "Use branches and merges", "Write a useful README and .gitignore"],
        concept=(
            "**Git** records snapshots of a project. Each commit is a labelled point you can inspect or return to. "
            "A **branch** is a movable line of work; **GitHub** hosts repositories and adds collaboration through pull requests, issues and reviews. "
            "Version control is how professional teams make change reversible."
        ),
        why=(
            "Without version control, 'final_v3_fixed.py' becomes the source of truth. Git lets you experiment on a branch, review a diff, "
            "revert a bad change, and show employers a real history of your work. Every project in this course must be committed."
        ),
        real_world=(
            "A team works on feature branches, opens a pull request, runs automated tests, and merges after review. "
            "Deployments are tied to commits so an incident can be traced to the exact change that caused it."
        ),
        analogy=(
            "Git is a save-game system with named checkpoints and parallel timelines. A branch is a save slot where you can experiment. "
            "A merge is choosing which timeline becomes the main story, with conflicts when both changed the same paragraph."
        ),
        mechanics=[
            "`git init` creates a repository; `git status` shows what changed.",
            "`git add <file>` stages a change; `git commit -m \"message\"` records the snapshot.",
            "`git log --oneline` shows history; `git diff` shows unstaged changes.",
            "`git switch -c feature/name` creates a branch; `git switch main` moves back.",
            "A pull request proposes merging a branch and provides a place for review.",
        ],
        syntax='''git init
git add .
git commit -m "feat: add expense tracker core"
git switch -c feature/json-storage
# edit files
git add storage.py
git commit -m "feat: persist expenses as JSON"
git switch main
git merge feature/json-storage''',
        syntax_note=(
            "Commit messages describe intent, not file names: `fix: reject negative amounts`, not `update file`. "
            "Commit small, working increments. A `.gitignore` should exclude `.env`, virtual environments, caches and local databases."
        ),
        example_title="a clean project history",
        example_code='''git init
git add .
git commit -m "chore: scaffold expense tracker"
git switch -c feature/validation
git add expenses.py tests/test_expenses.py
git commit -m "feat: validate expense amounts"
git push -u origin feature/validation''',
        line_by_line=[
            "Initialise version control in the project folder.",
            "Stage the initial files (respecting .gitignore).",
            "Record the first working snapshot.",
            "Create an isolated branch for one feature.",
            "Stage only the files that belong to this change.",
            "Commit with a message that explains the behaviour added.",
            "Push the branch and open a pull request on GitHub.",
        ],
        output="""[main 4a1c9d2] chore: scaffold expense tracker
 3 files changed, 84 insertions(+)
[feature/validation 9f3b7e1] feat: validate expense amounts
 2 files changed, 31 insertions(+), 2 deletions(-)""",
        example_note="The exact hashes differ per repository. Never commit `.env`, API keys, virtual environments or generated databases.",
        mistakes=[
            ("git add .env", "Secrets are staged and may be pushed to a public repository.", "Add `.env` to .gitignore before the first commit."),
            ('git commit -m "changes"', "The message does not explain what changed or why.", "Use a specific imperative message: `fix: handle empty expense list`."),
            ("Committing directly to main for every experiment", "History becomes noisy and risky to deploy.", "Use short-lived feature branches and pull requests."),
            ("git push --force on a shared branch", "It can erase teammates' commits.", "Avoid force-push on shared branches; use `--force-with-lease` only when necessary."),
        ],
        debug=(
            'git merge feature/storage',
            'Auto-merging storage.py\nCONFLICT (content): Merge conflict in storage.py\nAutomatic merge failed; fix conflicts and then commit the result.',
            "Both branches changed the same lines of storage.py. Git cannot decide which version should win, so it marks both versions in the file.",
            "Open the file, find `<<<<<<<`, `=======` and `>>>>>>>`, choose or combine the correct logic, remove the markers, run the tests, then `git add storage.py` and `git commit`. Never commit conflict markers.",
        ),
        practice=(
            "Create a repository for the Expense Tracker. Make three meaningful commits, create a feature branch that adds category filtering, "
            "push it to GitHub, and open a pull request with a description of the change and how you tested it.",
            "git init\n# create .gitignore first\ngit add .\ngit commit -m \"feat: initial expense tracker\"\n",
            ["Ignore .env, .venv and *.db.", "Commit in logical units.", "Write a README with setup and a sample run.", "Add a screenshot or output block to the pull request."],
            "A GitHub repository with at least three commits, a branch, and a merged pull request.",
        ),
        summary=[
            "Commits are labelled snapshots; branches isolate work.",
            "Stage deliberately; never commit secrets.",
            "Commit messages explain intent.",
            "Pull requests make review and history visible.",
        ],
        assignment=(
            "Publish Project 2 (Student Management System) on GitHub with a strong README: problem, features, architecture, setup, usage, "
            "sample output, and one debugging story. Add a .gitignore and at least five meaningful commits."
        ),
        questions=[
            Q("mcq", "What does `git add file.py` do?", options=["Commits the file", "Stages the file for the next commit", "Pushes it to GitHub", "Deletes it from history"], correct=1, explanation="add moves changes into the staging area; commit records them.", concept="git staging", anchor=1),
            Q("predict_output", "What does `git status` help you see?", options=["The deployed URL", "Changed, staged and untracked files", "The Python version", "Database rows"], correct=1, explanation="status reports the working tree and staging state, helping you avoid accidental commits.", concept="git workflow", anchor=2),
            Q("find_error", "A teammate cannot pull because you force-pushed main. What was the mistake?", options=["using branches", "rewriting shared history", "committing too often", "writing a README"], correct=1, explanation="Force-pushing a shared branch rewrites history others depend on, causing divergence.", concept="git safety", anchor=4, difficulty="medium"),
            Q("short_answer", "What belongs in a .gitignore for this course's projects?", accept=["env files", "virtual environments", "database files", "secrets and caches", "api keys"], keywords=["env", "venv"], explanation="Ignore secrets, virtual environments, local databases, caches and generated artefacts — commit code, config examples and documentation.", concept="git hygiene", anchor=5),
            Q("true_false", "A pull request is a good place to explain what changed and how it was tested.", options=["True", "False"], correct=0, explanation="Pull requests provide review context, testing notes and a record of decisions.", concept="collaboration", anchor=8),
        ],
        skills=["Backend"],
        language="bash",
    ),
    L(
        day=23,
        week=4,
        title="SQL foundations: asking questions of data",
        goal="Write SELECT queries with filters, ordering and null handling.",
        objectives=["Explain tables, rows and columns", "Write SELECT with WHERE and ORDER BY", "Handle NULL correctly", "Run SQL against SQLite from Python"],
        concept=(
            "A **relational database** stores data in tables made of rows and columns. **SQL** is the language for querying and changing that data. "
            "`SELECT` chooses columns, `FROM` names the table, `WHERE` filters rows, `ORDER BY` sorts, and `LIMIT` caps the result. "
            "`NULL` means unknown, not zero or an empty string."
        ),
        why=(
            "Applications need durable, queryable data. SQL lets you answer precise questions — which students passed, which lessons are hardest, "
            "which documents are stale — without loading everything into Python. It is a core interview skill for AI and backend roles."
        ),
        real_world=(
            "PostgreSQL stores users, lessons, submissions and embeddings metadata. A RAG system filters chunks by document and page. "
            "Analytics dashboards are SQL aggregations. Every FastAPI app you build later will sit on a database."
        ),
        analogy=(
            "A table is a spreadsheet with strict column rules. `SELECT` chooses which columns to look at, `WHERE` is a filter on rows, "
            "and `ORDER BY` sorts the remaining rows. `NULL` is a blank cell that means 'we do not know', not 'zero'."
        ),
        mechanics=[
            "Tables define columns with types and constraints.",
            "`SELECT columns FROM table` produces a result set.",
            "`WHERE condition` keeps matching rows; text values use single quotes.",
            "`IS NULL` and `IS NOT NULL` test unknown values — `= NULL` never matches.",
            "`ORDER BY column DESC` sorts; `LIMIT n` returns the first n rows.",
        ],
        syntax='''SELECT name, score
FROM students
WHERE score >= 75
ORDER BY score DESC
LIMIT 3;''',
        syntax_note=(
            "SQL keywords are case-insensitive by convention written in uppercase. Strings use single quotes. "
            "Use parameter placeholders (`?` in SQLite, `%s` in psycopg) instead of f-strings to prevent SQL injection."
        ),
        example_title="querying an in-memory SQLite database from Python",
        example_code='''import sqlite3

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()
cursor.execute("CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, score INTEGER, city TEXT)")
cursor.executemany(
    "INSERT INTO students (name, score, city) VALUES (?, ?, ?)",
    [("Ada", 92, "London"), ("Ravi", 68, "Pune"), ("Mina", 81, "Pune"), ("Sam", None, "Delhi")],
)
cursor.execute("SELECT name, score FROM students WHERE score >= 75 ORDER BY score DESC")
for row in cursor.fetchall():
    print(row)
cursor.execute("SELECT name FROM students WHERE city = ?", ("Pune",))
print("Pune:", cursor.fetchall())
connection.close()''',
        line_by_line=[
            "An in-memory SQLite database is created for a reproducible example.",
            "The table schema defines a primary key and typed columns.",
            "`executemany` inserts several rows using parameter placeholders.",
            "The query filters scores of at least 75 and sorts descending.",
            "`fetchall()` returns a list of tuples.",
            "The second query uses a parameter instead of string interpolation.",
            "The connection is closed, releasing resources.",
        ],
        output="""('Ada', 92)
('Mina', 81)
Pune: [('Ravi',), ('Mina',)]""",
        mistakes=[
            ("SELECT * FROM students WHERE score = NULL", "NULL is unknown; equality cannot match it.", "Use `WHERE score IS NULL`."),
            ("SELECT name WHERE score > 75", "The FROM clause is missing.", "Write `SELECT name FROM students WHERE score > 75`."),
            ('query = f"SELECT * FROM users WHERE email = \'{email}\'"', "String interpolation enables SQL injection.", "Use parameterised queries with placeholders."),
            ("Using double quotes for string values", "In standard SQL, double quotes usually mean identifiers, not strings.", "Use single quotes for literals."),
        ],
        debug=(
            'SELECT name, score\nFROM students\nWHERE score > 75\nORDER score DESC;',
            'OperationalError: near "score": syntax error',
            "The ORDER BY clause is missing the keyword BY. SQL expects `ORDER BY column`; without it the parser fails at the column name.",
            "Write `ORDER BY score DESC`. When a SQL error points near a keyword, check the clause grammar: SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT.",
        ),
        practice=(
            "Using SQLite in memory, create an `expenses` table (id, title, amount, category, created_at). Insert five rows, "
            "then query: expenses above 100 ordered by amount descending, distinct categories, and rows where category is NULL.",
            "import sqlite3\nconnection = sqlite3.connect(\":memory:\")\ncursor = connection.cursor()\n# create, insert, query\n",
            ["Use parameter placeholders for inserted values.", "REMEMBER single quotes for text in SQL.", "Use IS NULL for missing categories."],
            "Three correct result sets printed from the queries.",
        ),
        summary=[
            "Tables hold typed rows; SQL queries them declaratively.",
            "SELECT, FROM, WHERE, ORDER BY and LIMIT form the basic query.",
            "NULL requires IS NULL / IS NOT NULL.",
            "Always parameterise queries to prevent injection.",
        ],
        assignment=(
            "Design a three-table schema for the Student Management System: students, courses, enrollments. "
            "Write the CREATE TABLE statements with primary keys, foreign keys and sensible types, then seed and query them with SQLite."
        ),
        questions=[
            Q("mcq", "Which clause filters rows before grouping?", options=["ORDER BY", "WHERE", "LIMIT", "SELECT"], correct=1, explanation="WHERE filters individual rows before any grouping or aggregation.", concept="SQL clauses", anchor=1),
            Q("predict_output", "Which rows are returned?\n\n```sql\nSELECT name FROM students\nWHERE score >= 80\nORDER BY score DESC;\n```\nScores: Ada 92, Ravi 68, Mina 81, Sam NULL", options=["Ada only", "Ada and Mina", "Ada, Mina, Sam", "All rows"], correct=1, explanation="Ada (92) and Mina (81) meet the threshold. NULL is unknown and does not satisfy the comparison.", concept="SQL filtering", anchor=2),
            Q("find_error", "Why does `WHERE score = NULL` return no rows?", options=["NULL equals 0", "NULL is unknown and not equal to anything", "the syntax is invalid", "score is text"], correct=1, explanation="SQL's three-valued logic means comparisons with NULL are unknown. Use IS NULL.", concept="NULL handling", anchor=4, difficulty="medium"),
            Q("short_answer", "Why should queries use placeholders instead of f-strings?", accept=["to prevent sql injection", "parameters are escaped safely", "user input cannot change the query structure"], keywords=["injection", "safe"], explanation="Parameter placeholders separate code from data, so untrusted input cannot alter the SQL structure.", concept="SQL safety", anchor=5),
            Q("true_false", "`LIMIT 5` returns at most five rows.", options=["True", "False"], correct=0, explanation="LIMIT caps the number of rows in the result, up to the available matching rows.", concept="SQL limits", anchor=8),
        ],
        skills=SQL,
    ),
    L(
        day=24,
        week=4,
        title="SQL aggregation and the Student Management System",
        goal="Summarise data with GROUP BY and build a Python + SQLite management system.",
        objectives=["Use COUNT, SUM, AVG, MIN and MAX", "Group rows with GROUP BY", "Filter groups with HAVING", "Build a small CRUD + reporting app"],
        concept=(
            "**Aggregate functions** collapse many rows into one value: count, sum, average, minimum and maximum. "
            "`GROUP BY` creates one result row per group. `HAVING` filters groups after aggregation, unlike `WHERE`, which filters rows before it. "
            "This is how raw records become insight."
        ),
        why=(
            "Dashboards, analytics and adaptive learning depend on aggregation: average score per topic, submissions per student, "
            "retrieval hit rate per document. Understanding row-level versus group-level filtering prevents incorrect reports."
        ),
        real_world=(
            "A learning platform computes completion per week, average assessment score per skill, and the hardest questions by failure rate. "
            "A RAG dashboard groups queries by document to find poorly indexed sources."
        ),
        analogy=(
            "Aggregation is a room full of exam papers. `WHERE` removes papers that do not belong to the class before counting. "
            "`GROUP BY` sorts the remaining papers into subject piles. `HAVING` removes whole piles that are too small. "
            "`COUNT` then reports how many papers are in each final pile."
        ),
        mechanics=[
            "`COUNT(*)` counts rows; `COUNT(column)` ignores NULLs.",
            "`SUM`, `AVG`, `MIN` and `MAX` compute over numeric or comparable values.",
            "`GROUP BY column` produces one row per distinct value.",
            "`HAVING aggregate_condition` filters groups after aggregation.",
            "Select only grouped columns or aggregates in a grouped query.",
        ],
        syntax='''SELECT category, COUNT(*) AS count, SUM(amount) AS total
FROM expenses
GROUP BY category
HAVING SUM(amount) > 100
ORDER BY total DESC;''',
        syntax_note=(
            "Aliases with `AS` make results readable. Use `WHERE` for row filters and `HAVING` for aggregate filters. "
            "Most databases require every non-aggregated selected column to appear in GROUP BY."
        ),
        example_title="student performance report from SQLite",
        example_code='''import sqlite3

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()
cursor.execute("CREATE TABLE submissions (student TEXT, topic TEXT, score INTEGER)")
cursor.executemany(
    "INSERT INTO submissions VALUES (?, ?, ?)",
    [
        ("Ada", "Python", 90), ("Ada", "SQL", 84), ("Ada", "RAG", 88),
        ("Ravi", "Python", 62), ("Ravi", "SQL", 58),
        ("Mina", "Python", 76), ("Mina", "SQL", 92), ("Mina", "RAG", 81),
    ],
)
cursor.execute(
    """
    SELECT student, COUNT(*) AS attempts, ROUND(AVG(score), 1) AS avg_score
    FROM submissions
    GROUP BY student
    HAVING AVG(score) >= 75
    ORDER BY avg_score DESC
    """
)
for row in cursor.fetchall():
    print(row)
cursor.execute("SELECT topic, MAX(score) FROM submissions GROUP BY topic")
print(cursor.fetchall())
connection.close()''',
        line_by_line=[
            "A temporary database and submissions table make the example self-contained.",
            "Eight rows record student scores per topic.",
            "The query groups rows by student, producing one row per learner.",
            "COUNT(*) counts all attempts; AVG computes the mean per group.",
            "HAVING keeps only students whose group average is at least 75.",
            "ORDER BY sorts the surviving groups by their average.",
            "The second query finds the best score per topic.",
        ],
        output="""('Ada', 3, 87.3)
('Mina', 3, 83.0)
[('Python', 90), ('RAG', 88), ('SQL', 92)]""",
        example_note="Ravi is excluded by HAVING, not by WHERE: his individual rows are valid, but his group average is too low.",
        mistakes=[
            ("WHERE AVG(score) > 75", "Aggregates are not available at the row-filter stage.", "Use `HAVING AVG(score) > 75` after GROUP BY."),
            ("SELECT student, score, COUNT(*) ... GROUP BY student", "Score is neither grouped nor aggregated, so the result is ambiguous.", "Select grouped columns or aggregate the score."),
            ("COUNT(score) when NULLs matter", "COUNT(column) skips NULL values while COUNT(*) counts rows.", "Choose the count that matches the question."),
            ("Comparing AVG to 75 when scores are floats", "Floating point can produce 74.9999999.", "Round explicitly or use a small tolerance in application logic."),
        ],
        debug=(
            'SELECT student, AVG(score)\nFROM submissions\nWHERE AVG(score) > 75\nGROUP BY student;',
            'OperationalError: misuse of aggregate: AVG()',
            "The WHERE clause runs before grouping, so the average does not exist yet. SQL cannot filter rows by a group aggregate.",
            "Move the aggregate condition to HAVING: `GROUP BY student HAVING AVG(score) > 75`. Remember the logical order: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY.",
        ),
        practice=(
            "Extend the Student Management System schema with students, courses and enrollments. Insert sample data, "
            "then report: students per course, average enrollment score per course, and courses whose average is below 70. "
            "Add a Python CLI that lists students and adds a new enrollment.",
            "import sqlite3\nconnection = sqlite3.connect(\"students.db\")\ncursor = connection.cursor()\n# create tables, seed, report\n",
            ["Use JOIN to connect enrollments to courses.", "GROUP BY course title.", "HAVING AVG(score) < 70.", "Commit after INSERT."],
            "Three correct reports plus a working CLI that persists a new enrollment.",
        ),
        summary=[
            "Aggregates summarise rows; GROUP BY defines the groups.",
            "WHERE filters rows; HAVING filters groups.",
            "Alias aggregates for readable output.",
            "Combine SQL persistence with Python for real applications.",
        ],
        assignment=(
            "Complete Project 2: Student Management System. Tables for students, courses and enrollments; CLI commands to add, list and report; "
            "validation; parameterised queries; a README with screenshots and the SQL schema. Commit it to GitHub."
        ),
        questions=[
            Q("mcq", "Which clause filters groups after aggregation?", options=["WHERE", "HAVING", "ORDER BY", "LIMIT"], correct=1, explanation="HAVING runs after GROUP BY and can reference aggregate values.", concept="SQL aggregation", anchor=1),
            Q("predict_output", "What is the result of `SELECT COUNT(*) FROM students WHERE score IS NULL` when two students have NULL scores?", options=["0", "1", "2", "NULL"], correct=2, explanation="`IS NULL` matches the two rows, and COUNT(*) counts them.", concept="NULL and aggregates", anchor=2),
            Q("find_error", "Why does `SELECT student, score FROM submissions GROUP BY student` fail in strict SQL?", options=["student is not a column", "score is not grouped or aggregated", "GROUP BY needs HAVING", "score is NULL"], correct=1, explanation="Each selected non-aggregate must be in GROUP BY; score is neither grouped nor aggregated, making it ambiguous.", concept="GROUP BY rules", anchor=4, difficulty="medium"),
            Q("short_answer", "What is the difference between WHERE and HAVING?", accept=["where filters rows before grouping", "having filters groups after aggregation", "where is row level and having is group level"], keywords=["rows", "groups"], explanation="WHERE filters individual rows before grouping; HAVING filters aggregated groups afterwards.", concept="SQL filtering", anchor=5),
            Q("true_false", "COUNT(column) counts NULL values in that column.", options=["True", "False"], correct=1, explanation="COUNT(column) ignores NULLs. Use COUNT(*) to count all rows.", concept="aggregates", anchor=8),
        ],
        skills=SQL,
    ),
]
