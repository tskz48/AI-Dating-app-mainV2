# AI Conversational Companion

A full-stack AI companion prototype built with **React Native / Expo**, **FastAPI**, and locally executed generative models. The application combines a fine-tuned **Qwen2.5** language model for conversational responses, **retrieval-augmented generation (RAG)** for relevant personal memories, and **Stable Diffusion** for anime-style image generation. **MySQL** persists chat messages and generated images.

> **Project status:** Local development prototype. The repository is not a production-ready multi-user service. The interface includes account-related screens, but production authentication, user isolation, and comprehensive privacy controls are not implemented in the reviewed backend.

## Features

- **Conversational AI:** Text generation using `mlx-community/Qwen2.5-1.5B-Instruct-4bit` and a locally loaded emotion-focused LoRA adapter.
- **Context-aware responses:** Recent user/assistant messages accompany new requests to preserve short-term dialogue context.
- **Personalised memory (RAG):** An unadapted Qwen model extracts explicitly stated personal facts, preferences, and interests. Selected memories are saved to JSON and retrieved using sentence embeddings and cosine similarity.
- **AI image generation:** Anime-style images produced using `kamillaova/MeinaMix` through Hugging Face Diffusers / PyTorch.
- **Persistent chat:** A MySQL database stores text and image bytes so the frontend can reload previous conversations.
- **Chat management:** Settings offers a saved-chat deletion action plus Privacy Policy and Terms and Conditions pages.
- **Fine-tuning workflow (experimental):** A GitHub Actions workflow is configured for self-hosted Apple Silicon runners; see [Fine-tuning and automation](#fine-tuning-and-automation).

## Technology stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Frontend | React Native, Expo, React Navigation | Cross-platform interface, tabs and settings screens |
| Client HTTP | Axios | Requests to the FastAPI backend |
| Backend | Python, FastAPI, Uvicorn | Model inference and message APIs |
| Conversational model | Qwen2.5-1.5B-Instruct 4-bit, MLX-LM | Local text inference on Apple Silicon |
| Adaptation | LoRA adapter with a quantised Qwen base | Emotion-oriented conversational behaviour |
| Memory retrieval | Sentence Transformers (`all-MiniLM-L6-v2`), NumPy, JSON | Semantic similarity and personal memory storage |
| Image generation | MeinaMix, Diffusers, PyTorch | Local 512×512 anime-image generation |
| Persistence | MySQL, MySQL Connector/Python | Stored text messages and image BLOBs |
| Automation | GitHub Actions | Self-hosted fine-tuning/deployment workflow definition |

## Architecture

```text
React Native / Expo (frontend)
    |
    | Axios HTTP requests
    v
FastAPI (backend/Main.py)
    |-- POST (conversation endpoint; route defined in Main.py)
    |     |-- Retrieve up to 3 relevant personal memories (RAG.py)
    |     |-- Qwen2.5 + emotion adapter -> reply
    |     `-- Extract/store a new memory when applicable
    |
    |-- POST /generate-image
    |     `-- MeinaMix / Stable Diffusion -> PNG + MySQL image BLOB
    |
    |-- POST /save-message ------> MySQL messages table
    |-- GET  /get-messages/ <----- MySQL messages table
    `-- DELETE /delete-messages/ -> MySQL messages table

Long-term personal memories: backend/data/memories.json (JSON, not MySQL)
```

**Two distinct memory mechanisms:** The frontend supplies a recent window of conversation messages to Qwen. Separately, RAG loads stored personal memories, computes semantic similarity, and inserts selected facts into the model prompt. Storing chat records in MySQL alone does not make the model aware of them unless the frontend/backend supplies them as context.

### RAG retrieval details

1. `extract_memory()` prompts the original Qwen model to extract at most one explicitly stated user fact, preference, or interest as structured JSON (or `NONE`).
2. `store_memory()` saves non-duplicate extracted text in `backend/data/memories.json`.
3. `retrieve_memories(query, top_k=3)` loads valid memories, encodes the query and memory texts with `all-MiniLM-L6-v2`, and L2-normalises the embeddings.
4. It computes `memory_embeddings @ query_embedding`. Since both sides are normalised, the resulting dot products equal **cosine similarity** (subject to floating-point precision).
5. The highest-ranked memories are formatted and added to the conversational system prompt.

This implementation performs semantic retrieval over a **JSON memory store**; it does **not** use a dedicated vector database or persist an indexed vector collection. Memory embeddings are recomputed during retrieval.

## Repository layout

```text
AI-Dating-app-mainV2/
├── .github/workflows/finetune.yml   # Experimental self-hosted workflow
├── DataBase/                       # Database-related project files
├── backend/
│   ├── Main.py                     # FastAPI endpoints and model orchestration
│   ├── RAG.py                      # Memory extraction, storage and retrieval
│   ├── Models/
│   │   ├── qwen_model.py           # Base Qwen + adapter-loaded Qwen
│   │   └── image_model.py          # MeinaMix Stable Diffusion pipeline
│   ├── adapters/                  # Conversation adapter directories
│   ├── data/memories.json          # Local personal memory store (when created)
│   ├── finetune.py                 # MLX-LM adapter fine-tuning script
│   ├── deploy.py                   # Deployment script (requires configuration fixes)
│   └── requirements.txt
├── frontend/
│   ├── App.jsx                     # Root navigation
│   ├── package.json
│   └── Navigation/Screens/
│       ├── Chat.jsx                # Messaging, images, history restoration
│       ├── Hub.jsx                 # Chat / Settings tabs
│       ├── Settings.jsx            # Settings stack and chat deletion
│       ├── PrivacyPolicy.jsx
│       └── TermsAndConditions.jsx
├── LICENSE.md
└── README.md
```

The tree highlights principal files; other supporting assets and scripts may also be present.

## Getting started (local development)

### Prerequisites

- An **Apple Silicon Mac** for the MLX-LM inference path used by this codebase.
- A compatible Python environment (Python **3.11** is a reasonable starting point for the pinned backend packages), Node.js/npm, and a working Expo development environment.
- A running **MySQL server**; SQLTools in VS Code is an optional database client, not the database server.
- Sufficient memory and disk space for Qwen, its adapters and the Stable Diffusion model; running both model families locally can be resource-intensive.
- Network access for initial model downloads from Hugging Face.

### 1. Clone the repository

```bash
 git clone https://github.com/tskz48/AI-Dating-app-mainV2.git
 cd AI-Dating-app-mainV2
```

### 2. Configure MySQL

Create the local database and a `messages` table. Run this through MySQL CLI, MySQL Workbench, or SQLTools:

```sql
CREATE DATABASE IF NOT EXISTS chatappv2;
USE chatappv2;

CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender VARCHAR(50) NOT NULL,
    text TEXT NULL,
    image_data LONGBLOB NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Use a **dedicated least-privilege MySQL account**, not `root`. For example, grant that application account only the table privileges it needs (such as `SELECT`, `INSERT`, and `DELETE`).

**Before running:** `backend/Main.py` currently contains a hard-coded MySQL password. Replace its `get_db_connection()` settings with environment variables, e.g.:

```python
return mysql.connector.connect(
    host=os.getenv("MYSQL_HOST", "localhost"),
    user=os.environ["MYSQL_USER"],
    password=os.environ["MYSQL_PASSWORD"],
    database="chatappv2"
)
```

Keep the actual credentials in a local `backend/.env` file ignored by Git:

```dotenv
MYSQL_HOST=localhost
MYSQL_USER=your_local_mysql_user
MYSQL_PASSWORD=your_local_mysql_password
HF_TOKEN=your_optional_hugging_face_token
```

The checked-in `Main.py` **currently refuses to start without `HF_TOKEN`**. If you use it unchanged, set a valid token; alternatively, make the Hub login optional for public models. Never commit `.env` or other credentials.

### 3. Install backend dependencies

From the repository root:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Dependency-file caveat:** The reviewed `requirements.txt` does not explicitly list several imports used by the current source, including `mlx-lm`, `sentence-transformers`, and `python-dotenv` (and `peft`). Install missing compatible packages in the same environment, for example:

```bash
python -m pip install mlx-lm sentence-transformers python-dotenv peft
```

The pinned requirements are not verified as a fully reproducible environment. Resolve package/version conflicts as necessary for your Mac/Python version.

### 4. Verify the model adapter and memory directory

`backend/Models/qwen_model.py` loads both:

- The base `mlx-community/Qwen2.5-1.5B-Instruct-4bit` model for RAG extraction.
- The same base with a conversation adapter loaded from the directory configured in `backend/Models/qwen_model.py`.

Make sure the adapter directory contains the MLX-LM adapter files required by `load(..., adapter_path=...)`, including the adapter weights. The app will not start successfully if the configured adapter is missing or incompatible.

Ensure `backend/data/` exists and is writable so the RAG code can create/update `memories.json`. Personal memories should be treated as private user data and should not be committed.

### 5. Start FastAPI

From `backend/`, with the virtual environment active:

```bash
uvicorn Main:app --host 0.0.0.0 --port 8000
```

For development on the same computer, API docs are normally at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Model initialisation can take time, and the first run may download model weights. `--host 0.0.0.0` permits LAN access; use firewall rules and do not expose this development service publicly.

### 6. Start the Expo frontend

In a **separate terminal**, from the repository root:

```bash
cd frontend
npm install
npx expo start
```

For the browser-based frontend:

```bash
npx expo start --web
```

Use the Expo development options for your intended device. Native and web environments may require different dependencies and platform configuration.

**Network configuration required:** The current frontend source contains a hard-coded LAN address for FastAPI. Replace it in `frontend/Navigation/Screens/Chat.jsx` and `Settings.jsx` with your computer's reachable backend address. Also update `allow_origins` in `backend/Main.py` to permit the frontend's actual **web origin** when using Expo Web. Native-device networking depends on the device reaching the backend; `localhost` on a phone means the phone, not your Mac.

## API reference

The code currently exposes the following endpoints:

| Method | Endpoint | Request | Result |
| --- | --- | --- | --- |
| `POST` | Conversation route (see `backend/Main.py`) | `{ "message": "Hello!", "history": [] }` | `{ "reply": "..." }` |
| `POST` | `/save-message` | `{ "sender": "User", "text": "Hello" }` | Saves a text message to MySQL |
| `GET` | `/get-messages/` | None | Ordered message records, with stored images converted to Base64 strings |
| `DELETE` | `/delete-messages/` | None | Deletes **all rows** from the `messages` table |
| `POST` | `/generate-image` | No input currently used | `{ "image_base64": "..." }`; saves generated image bytes in MySQL |

### Example conversation request

The conversation POST route is registered in `backend/Main.py`. Send it a JSON body such as:

```json
{ "message": "Hello!", "history": [] }
```

Use the route defined in the source when constructing the HTTP request.

### Example saved-message request

```bash
curl -X POST http://127.0.0.1:8000/save-message \
  -H 'Content-Type: application/json' \
  -d '{"sender":"User","text":"Hello!"}'
```

The current implementation uses synchronous model/database operations in parts of the API. It is primarily a **single-user local prototype**, not a hardened production service. Some endpoints also print or swallow errors rather than returning robust HTTP error responses.

## Fine-tuning and automation

The repository includes:

- The adapter directory configured in `backend/Models/qwen_model.py` — used for conversational inference.
- `backend/finetune.py` — an MLX-LM LoRA invocation that resumes an existing adapter, trains/tests for 100 iterations using `backend/data/emotions_training`, and writes an updated, versioned adapter under `backend/adapters/`.
- `.github/workflows/finetune.yml` — manual (`workflow_dispatch`) and repository-dispatch (`new_training_data`) triggers on a **self-hosted macOS ARM64 runner**. The workflow calls fine-tuning, an adapter-promotion step, and deployment.

**Current workflow limitations:** This is an experimental configuration, not a verified end-to-end CI/CD deployment. At the time of review, the workflow references `backend/promote_adapter.py`, which was not accessible at that expected location; `deploy.py` and `finetune.py` refer to different versioned adapter directories; and `deploy.py` checks `/health`, which is not defined in the reviewed `Main.py`. The workflow also requires an appropriately configured self-hosted runner, local model/data files, launchd service, and validated evaluation/promotion criteria.

## Data handling and security

- **MySQL:** Stores saved chat text and image bytes (`LONGBLOB`). The `DELETE` endpoint currently removes **every record** from the table; it does not identify or authorise individual users.
- **RAG memories:** Stored independently in `backend/data/memories.json`. Deleting MySQL messages **does not** delete these personal memories.
- **Images:** The reviewed image endpoint also writes `test_image.png` to backend disk in addition to saving the bytes in MySQL.
- **Network:** Development requests use HTTP and hard-coded LAN addresses. Use HTTPS and authenticated endpoints before public deployment.
- **Secrets:** Do not commit tokens, passwords, memory files, databases, or user conversation exports. A password was present in the reviewed public backend code: **rotate it, remove it from source, and address the exposed Git history**.
- **Other limitations:** The application needs proper privacy-request handling, authorisation, validation, user isolation, retention/deletion policies, and security testing before supporting external users.

The in-app Privacy Policy and Terms and Conditions are **development drafts** and should be reviewed and updated before publishing the application.

## Known limitations / next steps

- Replace hard-coded secrets and LAN IP addresses with secure configuration.
- Fix frontend imports/configuration and verify a clean installation and startup on target devices.
- Improve API validation, error handling, connection cleanup, authentication, and per-user database queries.
- Add explicit memory review/deletion functionality; coordinate clearing frontend chat state after database deletion.
- Paginate messages and avoid returning every stored Base64 image in a single JSON response.
- Cache memory embeddings or adopt a vector index if the memory collection grows.
- Complete and test the self-hosted fine-tuning, evaluation, promotion, deployment and health-check workflow.

## License

See [LICENSE.md](LICENSE.md) for the **tskz48 Non-Commercial Software License**. The repository permits specified personal, educational, academic and other non-commercial uses subject to its terms; commercial use requires separate permission. External models, datasets, libraries and assets remain subject to their own licenses.

---

**Repository:** https://github.com/tskz48/AI-Dating-app-mainV2
