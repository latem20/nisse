# 📊 Nisse - Sentiment Monitor

A local, privacy-focused system for monitoring public conversation on social media (Instagram and Facebook). Profiles are processed as anonymized hashes — **SHA-256** for usernames — and the database (`social_listening.db`) is native plain-text **SQLite**.

Privacy is handled through identity anonymization and 100% local processing.

The pipeline scrapes comments, processes the text through a local **Llama 3.1** model via **Ollama** to categorize sentiments, emotions, and PDOT thematic axes, and displays the results in an interactive **Streamlit** dashboard focused on macro-segmentation for targeted advertising (*Dark Posts*).

---

## 🛠️ Prerequisites

* **Python 3.10+**
* **Ollama** installed locally with the Llama 3.1 model loaded (`ollama run llama3.1`).
* An **Apify** account and API token.

---

## ⚙️ Local Configuration Files

For security and privacy reasons, databases, credentials, and source-extraction files **are not included in this repository** and must be created manually in the project root before running the automations.

### 1. Environment Variables (`.env`)

Create a file named `.env` in the project root with the following structure:

```env
APIFY_TOKEN=your_apify_token_here
```

### 2. Source Files (`.txt`)

Create the following text files in the project root to define which pages and posts to monitor:

#### `fuentes_ig.txt`
Contains the direct URLs of the Instagram posts from which comments will be extracted.

Example content:
```
https://www.instagram.com/p/C_EXAMPLE1/
https://www.instagram.com/p/C_EXAMPLE2/
```

#### `fuentes_fb_perfiles.txt`
Contains the URLs of the main Facebook pages or profiles to be scanned for recent posts with engagement.

Example content:
```
https://www.facebook.com/profile_or_page_public
```

#### `fuentes_fb.txt`
Contains the URLs of the specific Facebook posts to extract. This file can be filled in manually or is automatically generated/updated when running the post search from the system.

Example content:
```
https://www.facebook.com/profile_or_page_public/posts/pfbid02...
```

---

## 🚀 Execution Flow

### Launch the Dashboard

```powershell
streamlit run app/dashboard.py
```

### Workflow from the Dashboard

1. **Data extraction**
   - **1a. Extract Instagram:** Reads `fuentes_ig.txt` and injects comments into the database tagged `IG`.
   - **1b. Search FB Posts:** Scans `fuentes_fb_perfiles.txt`, detects posts with comments, and saves the URLs to `fuentes_fb.txt`.
   - **1c. Extract Facebook:** Reads `fuentes_fb.txt` and injects comments into the database tagged `FB`.
2. **Analyze with Ollama:** Runs sentiment and PDOT classification using the local LLM.d
3. **Generate Metrics:** Updates the matrix and metrics for decision-making on the dashboard.