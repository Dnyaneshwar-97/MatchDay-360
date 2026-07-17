# MatchDay 360 — AI Match Day Companion

> Your AI-powered companion for the FIFA World Cup 2026 stadium experience.

MatchDay 360 is a full-stack Streamlit application that combines Generative AI, real-time data, and intelligent navigation to deliver a seamless match day experience for football fans. Built with openrouter ai, Google Maps, football-data.org, and ChromaDB RAG pipeline.

## Features

| Feature | Description |
|---------|-------------|
| **AI Assistant** | RAG-powered chatbot trained on stadium FAQs with personalized, context-aware responses |
| **Smart Navigation** | Google Maps integration for real-time directions, ETA, traffic, and alternate routes |
| **Indoor Navigation** | Dijkstra shortest-path routing through 13 stadium zones with Plotly visualization |
| **Find My Seat** | Interactive seat map with nearest amenity discovery (food, restrooms, exits, medical) |
| **Crowd Management** | Real-time crowd density heatmaps, bar charts, and AI gate recommendations |
| **Live Tournament** | Live fixtures, standings, top scorers from football-data.org with auto-refresh caching |
| **Smart Transport** | Parking availability, shuttle schedules, traffic analysis, and AI transport plans |
| **Accessibility** | Wheelchair-accessible routes avoiding stairs, ramp-first navigation |
| **Multilingual AI** | AI responses in English, Spanish, French, German, and Arabic |
| **Match Day Summary** | MatchDay 360 AI-powered aggregated summary of crowd, transport, weather, and tournament data |

## Architecture

```
app.py                        ← Main entry point (routing, session, sidebar)
pages/
  landing.py                  ← Public landing page (hero, features, auth)
  dashboard.py                ← KPI dashboard with AI recommendations
  assistant.py                ← RAG-powered AI chat interface
  route_to_stadium.py         ← Google Maps directions + traffic
  indoor_navigation.py        ← NetworkX graph + Plotly visualization
  seat_finder.py              ← Seat map with amenity discovery
  crowd.py                    ← Crowd heatmaps, charts, progress bars
  transport.py                ← Parking + shuttle + traffic
  tournament.py               ← Live matches, standings, scorers
  accessibility.py            ← Wheelchair mode + accessible routes
  stadium_guide.py            ← Rules, facilities, map, sustainability
  profile.py                  ← User profile management
services/
  gemini_service.py           ← Openrouter via LangChain
  rag_service.py              ← ChromaDB RAG pipeline (PDF → vectors → QA)
  football_service.py         ← football-data.org API client (rate-limited)
  maps_service.py             ← Google Maps Directions API
  navigation_service.py       ← NetworkX indoor graph (Dijkstra)
  seat_service.py             ← Seat data and logic
  crowd_service.py            ← Crowd simulation
  auth_service.py             ← Authentication (bcrypt + Google OAuth)
  database.py                 ← SQLite user persistence
utils/
  config.py                   ← Environment variable loader
  constants.py                ← App-wide constants and FIFA colors
  styles.py                   ← Tailwind CSS + custom style injection
  ui_components.py            ← Reusable Tailwind-styled HTML components
  helpers.py                  ← Shared utility functions
  cache.py                    ← Rate limiter and caching utilities
data/
  stadium_layout.json         ← NetworkX graph (13 nodes, weighted edges)
  seats.json                  ← Seat map with coordinates
  parking.json                ← Parking lots with capacity/GPS
  crowd.json                  ← Crowd density percentages
  restaurants.json            ← Food court vendors
  quotes.json                 ← Football quotes
  facts.json                  ← FIFA facts
  faq.pdf                     ← Stadium FAQ for RAG pipeline
```

## Tech Stack

- **Frontend**: Streamlit + Tailwind CSS (CDN) + Plotly
- **AI**: Openrouter AI via LangChain
- **RAG**: PyPDFLoader → RecursiveCharacterTextSplitter → GoogleGenerativeAIEmbeddings → ChromaDB → RetrievalQA
- **Data**: football-data.org API (rate-limited, cached)
- **Maps**: Google Maps Directions + Embed API
- **Navigation**: NetworkX (Dijkstra shortest path)
- **Auth**: bcrypt password hashing + Google OAuth 2.0
- **Database**: SQLite
- **Visualization**: Plotly (bar charts, heatmaps, graph plots, seat maps)

## Installation

### Prerequisites

- Python 3.11+
- pip

### Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd MatchDay-360
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # .venv\Scripts\activate   # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your API keys:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   GOOGLE_MAPS_API_KEY=your_google_maps_api_key
   FOOTBALL_API_KEY=your_football_data_api_key
   ```

5. **Run the application**:
   ```bash
   streamlit run app.py
   ```

   The app will open at `http://localhost:8501`.

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Optional | Google Gemini API key for AI features |
| `GOOGLE_MAPS_API_KEY` | Optional | Google Maps API key for directions |
| `FOOTBALL_API_KEY` | Optional | football-data.org API key for tournament data |
| `GOOGLE_CLIENT_ID` | Optional | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Optional | Google OAuth client secret |
| `GOOGLE_REDIRECT_URI` | Optional | OAuth redirect URI (default: `http://localhost:8501`) |

> **Note**: The app runs fully in **demo mode** without any API keys configured. All features work with realistic simulated data and fallback responses.

## Demo Mode

When API keys are not configured, the app automatically falls back to:

- **AI Assistant**: Keyword-based FAQ responses covering stadium rules, gates, food, parking, medical, accessibility
- **Tournament Data**: Simulated FIFA World Cup 2026 fixtures, standings, and top scorers
- **Maps**: Embedded Google Maps iframe (no directions API) with demo route data
- **Google Auth**: Demo Google Sign-In that creates a pre-configured demo user

## Key Technical Decisions

- **Tailwind CSS via CDN**: Full control over layout, typography, colors, and responsive design without raw CSS files — all via `st.markdown(unsafe_allow_html=True)`
- **Glassmorphism UI**: `backdrop-blur`, semi-transparent backgrounds, gradient borders for a modern SaaS look
- **Session State**: All user context (auth, preferences, chat history, wheelchair mode) persisted in `st.session_state`
- **Rate Limiting**: Token-bucket rate limiter for football-data.org (10 req/min)
- **Caching**: `@st.cache_data(ttl=300)` for API responses, `@st.cache_resource` for singletons
- **Error Handling**: Every API call wrapped in try/except with graceful fallback data

## Deployment

### Google Cloud Run (recommended)

Streamlit needs a long-running Python server with WebSockets, so **Cloud Run** is the right fit (Firebase Hosting alone cannot run this app).

#### One-time Google Cloud setup

Prerequisites:
- Google account with **billing enabled**
- [`gcloud` CLI](https://cloud.google.com/sdk/docs/install) installed and logged in

```bash
# Set your project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com

# Create Artifact Registry repo (once)
gcloud artifacts repositories create matchday360 \
  --repository-format=docker --location=asia-south1

# Configure Docker auth for Artifact Registry
gcloud auth configure-docker asia-south1-docker.pkg.dev
```

Pick a region close to your users (e.g. `asia-south1` for India).

#### Create secrets (recommended)

Store API keys in Secret Manager — never bake them into the Docker image:

```bash
echo -n "your-openrouter-key" | gcloud secrets create OPENROUTER_API_KEY --data-file=-
echo -n "your-client-id" | gcloud secrets create GOOGLE_CLIENT_ID --data-file=-
echo -n "your-client-secret" | gcloud secrets create GOOGLE_CLIENT_SECRET --data-file=-
echo -n "your-maps-key" | gcloud secrets create GOOGLE_MAPS_API_KEY --data-file=-
```

#### Build and deploy

From the project root:

```bash
# Build and push image via Cloud Build
gcloud builds submit --tag asia-south1-docker.pkg.dev/YOUR_PROJECT_ID/matchday360/app:latest

# Deploy to Cloud Run
gcloud run deploy matchday360 \
  --image asia-south1-docker.pkg.dev/YOUR_PROJECT_ID/matchday360/app:latest \
  --region asia-south1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --set-env-vars "OPENROUTER_MODEL=tencent/hy3:free,OPENROUTER_EMBEDDING_MODEL=openai/text-embedding-3-small,GOOGLE_REDIRECT_URI=https://YOUR-SERVICE-URL" \
  --set-secrets "OPENROUTER_API_KEY=OPENROUTER_API_KEY:latest,GOOGLE_CLIENT_ID=GOOGLE_CLIENT_ID:latest,GOOGLE_CLIENT_SECRET=GOOGLE_CLIENT_SECRET:latest,GOOGLE_MAPS_API_KEY=GOOGLE_MAPS_API_KEY:latest"
```

After the first deploy, Cloud Run prints a URL like `https://matchday360-xxxxx.asia-south1.run.app`. Update:

1. **`GOOGLE_REDIRECT_URI`** env var on the Cloud Run service to that URL
2. **Google Cloud Console → OAuth client → Authorized redirect URIs** to the same URL

Redeploy or update env vars:

```bash
gcloud run services update matchday360 \
  --region asia-south1 \
  --set-env-vars "GOOGLE_REDIRECT_URI=https://matchday360-xxxxx.asia-south1.run.app"
```

#### Production notes

| Topic | Impact |
|-------|--------|
| **SQLite** (`matchday360.db`) | Ephemeral on Cloud Run — user accounts reset on redeploy/cold start unless you add persistent storage or migrate to Cloud SQL/Firestore |
| **ChromaDB** (`chroma_db/`) | Rebuilt on first RAG use; acceptable for demo |
| **Memory** | Recommend **2 GiB** minimum (ChromaDB + Streamlit + LangChain) |
| **OAuth** | Must use the production Cloud Run URL, not `localhost:8501` |
| **Secrets** | Use Secret Manager; `.env` is excluded from the Docker image via `.dockerignore` |

#### Verification

After deploy:

1. Open the `*.run.app` URL — landing page loads
2. Register/login with email/password works (creates a fresh SQLite DB)
3. Google Sign-In redirects to Google and returns logged-in (after redirect URI update)
4. AI Assistant and Tournament Hub load without errors
5. Check logs: `gcloud run services logs read matchday360 --region asia-south1`

### Streamlit Community Cloud

1. Push to GitHub
2. Connect at [share.streamlit.io](https://share.streamlit.io)
3. Set environment variables in the Streamlit Cloud dashboard
4. Deploy

### Docker (local)

The repo includes a production [`Dockerfile`](Dockerfile) bound to port **8080** (Cloud Run default):

```bash
docker build -t matchday360 .
docker run -p 8080:8080 --env-file .env -e PORT=8080 matchday360
```

Open `http://localhost:8080`.

## License

This project is for educational and demonstration purposes.

---

Built with Streamlit, openrouter AI, and a passion for football.
