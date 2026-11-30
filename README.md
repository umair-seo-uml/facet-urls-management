# Universal Motors — URL & Facet Control

Internal Streamlit app for the two SEO reports:

1. **International SEO, GEO & URL Strategy** — URL Builder.
2. **Index, Crawl Management & Facet URL Control** — Facet Decision Engine,
   Registry, Quality Approval and Reserved Slugs.

Built for GitHub + Streamlit Community Cloud (free tier). No database required:
records persist in a Google Sheet via a service account.

---

## 1. Create the Google Sheet

1. Create a new Google Sheet.
2. Name it e.g. `Universal Motors SEO Control`.
3. Copy the URL. The app will create two worksheets automatically:
   - `URL Registry`
   - `Reserved Slugs`

You do **not** need to create headers; the app does that on first run.

---

## 2. Create a Google Cloud service account

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a project.
3. Enable **Google Sheets API** and **Google Drive API**.
4. Go to **IAM & Admin → Service Accounts → Create service account**.
5. Give it a name, e.g. `universal-motors-sheets`.
6. Create a **JSON key** and download it.
7. Open the JSON. Copy `client_email`.
8. Share the Google Sheet with that email as **Editor**.

---

## 3. Local setup

```bash
git clone <your-repo-url>
cd universal-motors-url-control
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml