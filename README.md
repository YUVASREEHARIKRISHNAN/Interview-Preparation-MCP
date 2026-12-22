# Interview Preparation MCP

A small, database-backed Model Context Protocol (MCP) server for building a technical interview question bank and tracking practice attempts.

This project is designed as a practical individual MCP assignment. It exposes four MCP tools, validates inputs, stores data in SQLite, and can be tested with MCP Inspector.

## 1. Problem statement and use case

Students preparing for technical interviews often need to organize questions by subject and difficulty, practise answers, and review their progress. This MCP server gives an MCP-compatible AI client a standard way to access those functions.

The question bank is intentionally **not pre-filled with fixed questions**. Add your own questions through the `add_interview_question` tool. The information is stored locally in SQLite.

## 2. Features and MCP tools

| Tool | Purpose | Important inputs |
|---|---|---|
| `add_interview_question` | Add a question to the question bank | topic, question, expected_answer, difficulty, tags |
| `search_interview_questions` | Search by topic and/or difficulty | topic, difficulty, limit |
| `record_practice_attempt` | Save a practice answer and self-rating | question_id, answer, self_rating, notes |
| `get_preparation_summary` | View overall and topic-wise practice statistics | None |

Difficulty must be `beginner`, `intermediate`, or `advanced`. Self-rating must be an integer from 1 to 5.

## 3. Architecture

```text
+------------------------------+
| User                         |
+---------------+--------------+
                |
                v
+------------------------------+
| MCP Host                     |
| AI application / MCP Inspector|
+---------------+--------------+
                |
                v
+------------------------------+
| MCP Client                   |
| Connects and sends requests  |
+---------------+--------------+
                |
          MCP over stdio
                |
                v
+------------------------------+
| Interview Preparation MCP    |
| Server                       |
| - add_interview_question     |
| - search_interview_questions |
| - record_practice_attempt    |
| - get_preparation_summary    |
+---------------+--------------+
                |
                v
+------------------------------+
| SQLite database              |
| Questions and practice data  |
+------------------------------+
```

## 4. Requirements

- Python 3.10 or newer
- Visual Studio Code
- Internet connection for the initial package installation
- Node.js and `npx` (only if using MCP Inspector through `npx`)

Check Python:

```bash
python --version
```

On some Windows installations, use:

```powershell
py --version
```

## 5. Setup in VS Code

### Step 1 — Extract and open

1. Extract the downloaded ZIP file.
2. Open VS Code.
3. Select **File → Open Folder**.
4. Select the extracted `interview_preparation_mcp` folder.
5. Open **Terminal → New Terminal**.

### Step 2 — Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3 — Install the project

Run from the project root:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### Step 4 — Select the Python interpreter

In VS Code:

1. Press `Ctrl + Shift + P`.
2. Search for **Python: Select Interpreter**.
3. Choose the interpreter inside `.venv`.

### Step 5 — Configure the database (optional)

The default database is created automatically at `data/interview_prep.sqlite3`.

To use a different location, set `MCP_DATABASE_PATH`.

PowerShell:

```powershell
$env:MCP_DATABASE_PATH = "data/my_interview_data.sqlite3"
```

Command Prompt:

```cmd
set MCP_DATABASE_PATH=data\my_interview_data.sqlite3
```

macOS / Linux:

```bash
export MCP_DATABASE_PATH=data/my_interview_data.sqlite3
```

The database and tables are created automatically when the server starts.

## 6. Run the MCP server

From the project root, with the virtual environment activated:

```bash
python -m interview_mcp.server
```

The server uses **stdio transport**. It waits for an MCP client to communicate with it; it is not intended to display a normal web page or terminal menu.

To stop a manually started server, press `Ctrl + C`.

## 7. Test with MCP Inspector

MCP Inspector is an interactive developer tool for connecting to and testing MCP servers.

Keep the project terminal available. Open a second VS Code terminal, activate the same virtual environment, and run:

```bash
npx -y @modelcontextprotocol/inspector
```

Open the local Inspector URL printed in that terminal. In the Inspector connection settings:

1. Choose **STDIO** transport.
2. Set the command to the full path of the Python executable in this project's `.venv`.
3. Set the arguments to `-m` and `interview_mcp.server`.
4. Set the working directory to the extracted project folder.
5. Connect.
6. Open **Tools** and select **List Tools**.

Example Windows Python executable path:

```text
C:\path\to\interview_preparation_mcp\.venv\Scripts\python.exe
```

Example macOS / Linux Python executable path:

```text
/path/to/interview_preparation_mcp/.venv/bin/python
```

If Inspector asks for a single command field instead of separate fields, use the Python executable path and the arguments in their respective fields. Do not add shell activation commands to the server command.

### Suggested tool test sequence

Use the following values as test inputs in Inspector. These are test data entered by you, not hardcoded into the application.

**A. Add a question**

Tool: `add_interview_question`

```json
{
  "topic": "Python",
  "question": "What is a Python list?",
  "expected_answer": "A list is an ordered, mutable collection of items.",
  "difficulty": "beginner",
  "tags": "python,collections"
}
```

Note the returned question ID.

**B. Search for the question**

Tool: `search_interview_questions`

```json
{
  "topic": "Python",
  "difficulty": "beginner",
  "limit": 10
}
```

**C. Record a practice attempt**

Replace `question_id` with the ID returned by the add tool.

```json
{
  "question_id": 1,
  "answer": "A list stores items in order and can be changed.",
  "self_rating": 4,
  "notes": "Revise list methods."
}
```

**D. Get the preparation summary**

Tool: `get_preparation_summary`

No input arguments are required.

Capture screenshots of:
- The four discovered tools.
- A successful `add_interview_question` call.
- A successful `search_interview_questions` call.
- A successful `record_practice_attempt` call.
- The preparation summary.

## 8. Project structure

```text
interview_preparation_mcp/
├── src/
│   └── interview_mcp/
│       ├── __init__.py
│       ├── config.py
│       ├── database.py
│       └── server.py
├── tests/
│   └── test_database.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## 9. Run tests

```bash
python -m pytest
```

The tests use a temporary SQLite database and do not modify your actual practice database.

## 10. How MCP communication works in this project

1. The user enters a request in an MCP-compatible Host.
2. The Host's MCP Client connects to this server using stdio.
3. The client discovers tools exposed by the server.
4. The AI application selects an appropriate tool based on the user's request.
5. The client sends a tool call with structured arguments.
6. The server validates the inputs and performs the database operation.
7. The server returns a structured result to the client.
8. The AI application presents the result to the user.

## 11. Assignment theory: short answers

**What is MCP?**  
MCP (Model Context Protocol) is an open protocol that standardizes how AI applications connect to external tools, resources, and data.

**What are Host, Client, and Server?**  
The Host is the AI application. The Client manages the connection to an MCP Server. The Server exposes capabilities such as tools, resources, and prompts.

**What are Tools, Resources, and Prompts?**  
Tools are callable functions; Resources provide data or context; Prompts are reusable prompt templates.

**How does the client communicate with the server?**  
They exchange MCP messages over a supported transport. This project uses stdio transport.

**How is MCP different from traditional API integration?**  
Traditional integrations often require application-specific API handling. MCP provides a common protocol and capability-discovery model for compatible AI applications and servers.

## 12. Notes and limitations

- This is a local, single-user demonstration project. It does not implement user accounts or multi-user access control.
- The AI Host is responsible for deciding when to call a tool. The MCP server provides the tools and executes their operations.
- The project does not call an external LLM API and does not claim to generate AI answers by itself.
- The reference answer is stored for practice review; the server does not automatically grade answer correctness.
- Add real question-bank entries through the MCP tool before searching for them.
- Do not commit private data or the local SQLite database to GitHub.

## 13. Official references

- MCP documentation: https://modelcontextprotocol.io/
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- MCP Inspector: https://github.com/modelcontextprotocol/inspector
