# Instagram Threads Data Pipeline

## 1. Overview & Requirements

**Goal:** Transform raw Instagram Threads HTML exports into a structured, validated dataset ready for the Consumer App.

The system automates the following workflow:
1.  **Parsing**: Extracts posts, images, and timestamps from raw HTML.
2.  **Structuring**: Separates the main **Caption** (content) from **Promotional Links** (comments).
3.  **Grouping**: Intelligently merges split posts (e.g., an image post followed immediately by a link post).
4.  **Validation**: Enforces strict quality control before database insertion.

**Core Requirement (The "Complete Post" Rule):**
A post is only accepted into the main database if it contains **ALL** of the following:
*   ✅ **Image(s)**
*   ✅ **Caption Content**
*   ✅ **Shopee/Product Link**

*Incomplete posts are routed to a `pending_review` queue for manual fixing.*

---

## 2. Architecture Diagram

```mermaid
graph TD
    A[Raw HTML Export] -->|parse_threads.py| B(Structured JSON)
    B -->|import_data.py| C{Validation Engine}
    C -->|Complete| D[MongoDB: posts]
    C -->|Incomplete| E[MongoDB: pending_review]
    D -->|FastAPI| F[React Dashboard]
    D -->|Sync| G[Consumer App DB]
```

---

## 3. Technical & Quick Start

### Tech Stack
*   **Backend**: Python (FastAPI), MongoDB (Motor)
*   **Frontend**: React (Vite)
*   **Data Model**: Mapped to Consumer App's `Post.ts` (TypeScript) schema.

### How to Start

**Prerequisites:**
*   Python 3.8+
*   Node.js 18+
*   MongoDB running on `localhost:27017`

**Step 1: Backend & Data Pipeline**
```bash
# 1. Install Dependencies
pip3 install -r backend/requirements.txt
pip3 install beautifulsoup4

# 2. Setup Environment
cp .env.example .env

# 3. Run Pipeline (Parse -> Validate -> Import)
python3 parse_threads.py && python3 backend/app/services/import_data.py

# 4. Start API Server
cd backend
python3 main.py
# Server runs at: http://localhost:8000
```

**Step 2: Frontend Dashboard**
```bash
# Open a new terminal
cd frontend

# Install & Run
npm install
npm run dev
# Dashboard runs at: http://localhost:5173 (or 5175)
```
