# AI Conversational Companion

A full-stack AI companion application built with **React Native (Expo)** and **FastAPI**. It runs a locally hosted, emotion-adapted **Qwen2.5** language model, uses **retrieval-augmented generation (RAG)** to recall relevant personal information, and generates anime-style images with **Stable Diffusion**.

## Features

- **AI chat:** Qwen2.5-1.5B-Instruct (4-bit) with an emotion-focused LoRA adapter, running locally via MLX-LM.
- **Conversation context:** Recent messages are supplied to the model for follow-up responses.
- **Long-term memory:** Extracted personal facts are stored in JSON and retrieved using Sentence Transformers and cosine similarity.
- **Image generation:** MeinaMix Stable Diffusion generates anime-style images locally.
- **Persistent chat:** MySQL stores text messages and generated PNG image data; the app can reload or delete saved chats.

## Technology stack

- **Frontend:** React Native, Expo, React Navigation, Axios
- **Backend:** Python, FastAPI, Uvicorn
- **AI:** Qwen2.5, MLX-LM, LoRA, Sentence Transformers, PyTorch, Diffusers
- **Storage:** MySQL for conversations and images; JSON for RAG memories

## Run locally

### Requirements

- **macOS on Apple Silicon** for the MLX-LM inference setup
- Python 3.11, Node.js/npm and a working Expo development environment
- A running MySQL server
- Sufficient RAM/storage for the language and image-generation models

### 1. Clone the repository

```bash
git clone https://github.com/tskz48/AI-Dating-app-mainV2.git
cd AI-Dating-app-mainV2
```

### 2. Create the MySQL database

Run the following in MySQL (or through SQLTools in VS Code):

```sql
CREATE DATABASE IF NOT EXISTS chatappv2;
USE chatappv2;

CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender VARCHAR(50) NOT NULL,
    text TEXT NOT NULL,
    image_data LONGBLOB NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Create a MySQL account with access to this database for the application. Avoid using the database's administrative account in a deployed application.

### 3. Configure environment variables

Create `backend/.env`:

```dotenv
MY_SQL_PASSWORD="your_database_password"
HF_TOKEN="your_hugging_face_token"
```

Set the username and database name in `get_db_connection()` in `backend/Main.py` to match your local MySQL setup. Ensure its password comes from the environment, for example:

```python
password=os.environ["MY_SQL_PASSWORD"]
```

The currently published backend still contains a hard-coded database password; **remove it, rotate the exposed password, and address its Git history before sharing or deploying the project**. The current backend also requires `HF_TOKEN` at startup. Never commit `.env` or personal data.

### 4. Start the backend

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install mlx-lm sentence-transformers python-dotenv peft
mkdir -p data
uvicorn Main:app --host 0.0.0.0 --port 8000
```

The extra installation command covers imports not explicitly listed in the current `requirements.txt`; dependency compatibility may require adjustment.

The backend loads Qwen automatically from Hugging Face. Before starting, ensure the **LoRA adapter files** exist at the location configured in `backend/Models/qwen_model.py`. Initial model downloads and loading can take time.

API documentation: `http://127.0.0.1:8000/docs`.

### 5. Start the frontend

Open another terminal from the repository root:

```bash
cd frontend
npm install
npx expo start
```

For the web version, run `npx expo start --web`.

**Network setup:** Update the hard-coded backend IP address used in the frontend Chat and Settings screens to an address reachable from your device. For Expo Web, also configure the correct origin in FastAPI's CORS settings. `localhost` on a physical phone refers to the phone, not your computer.

## Backend API

| Method | Route | Purpose |
| --- | --- | --- |
| `POST` | Conversation route in `backend/Main.py` | Generate a contextual AI reply |
| `POST` | `/generate-image` | Generate and save an image |
| `POST` | `/save-message` | Save a text message |
| `GET` | `/get-messages/` | Retrieve saved text and images |
| `DELETE` | `/delete-messages/` | Delete saved chat records |

## Notes

- RAG memories are stored separately in `backend/data/memories.json`; deleting MySQL chats does **not** delete those memories.
- This is a **local development prototype**, not a production-ready multi-user service. The delete route currently removes all chat records, and authentication/user isolation are not implemented.
- The repository includes an **experimental GitHub Actions fine-tuning workflow**, which requires additional local configuration and validation.
- See [LICENSE.md](LICENSE.md) for the project's non-commercial licence terms. Third-party models and libraries have their own licences.

