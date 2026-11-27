# 🚀 Rocket News

A clean, dark-themed news website built with **Flask** and the **NewsAPI**. It shows top headlines in a rotating hero carousel, a dashboard of featured stories, a searchable Latest News feed, and a For You page with category filters. No sign-up is required.

![Rocket News dashboard](docs/Screenshot.png)

---

## ✨ Features

- **Auto-rotating hero carousel** on the dashboard, with arrows, dots, keyboard arrows, and swipe support. It pauses on hover and respects the reduced-motion setting.
- **Dashboard layout** with featured cards, a wide feature card, and a list of the latest stories.
- **Latest News page** with keyword search and Previous/Next paging.
- **For You page** with category filters: business, entertainment, general, health, science, sports, and technology.
- **Smart fallback:** if the headlines endpoint returns too few stories, the app automatically uses NewsAPI's `everything` endpoint so pages stay full.
- **In-memory caching** (15 minutes by default) to protect the free-tier request quota.
- **Friendly error messages** when the API key is missing, the quota is reached, or the network is down.
- **Responsive design** for desktop, tablet, and phone. The sidebar becomes a slide-in menu on smaller screens.
- **No accounts or sign-up.** Everyone sees the same public news feed.

---

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask, Requests, python-dotenv
- **Frontend:** Jinja2 templates, vanilla CSS, vanilla JavaScript
- **Data:** [NewsAPI.org](https://newsapi.org) (`top-headlines` and `everything` endpoints)
- **Font:** Nunito (Google Fonts)

---

## 📁 Project Structure

```
rocket-news/
├── app.py                  # Flask routes, NewsAPI calls, caching
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment file
├── .env                    # Your private settings (not committed)
├── templates/
│   ├── _macros.html        # Reusable news card and empty-state macros
│   ├── base.html           # Shared layout: sidebar, tabs, scripts
│   ├── index.html          # Dashboard with hero carousel
│   └── feed.html           # Latest News and For You pages
└── static/
    ├── css/
    │   └── style.css       # All styling
    └── js/
        └── app.js          # Sidebar menu and carousel behavior
```

---

## ✅ Prerequisites

- Python 3.9 or newer
- A free API key from [newsapi.org](https://newsapi.org/register)
- Internet access

---

## 🚀 Getting Started

### 1. Clone or download the project

```bash
git clone https://github.com/your-username/rocket-news.git
cd rocket-news
```

Or download the folder and open a terminal inside it.

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your NewsAPI key

Copy the example file and rename it to `.env`:

```bash
cp .env.example .env        # macOS / Linux
copy .env.example .env      # Windows
```

Open `.env` and add your key:

```
NEWS_API_KEY=your_actual_key_here
CACHE_TTL=900
```

> ⚠️ Never share your `.env` file or commit it to GitHub. Add `.env` to your `.gitignore`.

### 5. Run the app

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

---

## ⚙️ Configuration

All settings are read from the `.env` file.

| Variable      | Required | Default | Description                                                  |
|---------------|----------|---------|--------------------------------------------------------------|
| `NEWS_API_KEY`| Yes      | —       | Your NewsAPI key                                             |
| `CACHE_TTL`   | No       | `900`   | How long (in seconds) to keep API results in memory          |
| `FLASK_DEBUG` | No       | `0`     | Set to `1` to enable Flask debug mode during development     |

To change the topic shown on the dashboard, edit `DEFAULT_QUERY` in `app.py`. To change the number of stories per page, edit `PAGE_SIZE`.

---

## 🔌 How It Works

| Page        | Route        | NewsAPI endpoint                                      |
|-------------|--------------|-------------------------------------------------------|
| Dashboard   | `/`          | `top-headlines` for `DEFAULT_QUERY`, with fallback    |
| Latest News | `/latest`    | `top-headlines` for the search term, with fallback    |
| For You     | `/for-you`   | `top-headlines` for the chosen category, with fallback|

**Fallback logic:** NewsAPI's `top-headlines` endpoint often returns only a few articles for a single keyword. When fewer than 6 are returned, the app calls `everything` instead and uses whichever result is larger.

**Caching:** Each unique request is stored in memory for `CACHE_TTL` seconds. Repeat visits within that window don't use your API quota. The cache resets when the server restarts.

---

## 🧭 Pages

- **Dashboard:** A rotating carousel of the top five stories, followed by featured cards, a wide feature card, and a list of remaining stories.
- **Latest News:** Search for any topic. Results are paged 12 at a time.
- **For You:** Pick a category chip to browse that topic.

---

## 🖥️ Deployment Notes

The built-in Flask server is for development only. For a public site, run it with a production server such as Gunicorn (Linux/macOS) or Waitress (Windows):

```bash
# Linux / macOS
pip install gunicorn
gunicorn -w 2 -b 0.0.0.0:8000 app:app

# Windows
pip install waitress
waitress-serve --listen=0.0.0.0:8000 app:app
```

Set `NEWS_API_KEY` as an environment variable on your hosting platform rather than uploading a `.env` file.

**Important:** NewsAPI's free plan is intended for development and personal testing. Their terms don't allow it on a public production site, so you'll need a paid plan or another news source before launching publicly. Check [newsapi.org/pricing](https://newsapi.org/pricing) for current terms.

---

## 🩹 Troubleshooting

| Problem | Solution |
|---------|----------|
| `NEWS_API_KEY is missing` | Make sure `.env` exists in the project folder (not `.env.txt`) and contains `NEWS_API_KEY=...`. Restart the server. |
| Only one or two stories appear | The fallback should fill the page. Try a broader topic in `DEFAULT_QUERY`, such as `tech` or `AI`. |
| Images don't show | Some publishers don't provide images. Cards without a picture display text only. |
| Old styles still showing | Hard-refresh the page with **Ctrl+F5** (Windows) or **Cmd+Shift+R** (Mac). |
| `rateLimited` or `apiKeyExhausted` error | You've reached the free-tier daily limit. Wait for it to reset or upgrade your plan. |
| Page loads slowly | The first load calls NewsAPI; later loads within `CACHE_TTL` are served from memory. |

---

## 🗺️ Roadmap

- [ ] Notifications panel
- [ ] Save articles to a reading list (browser-local)
- [ ] Dark/light theme toggle
- [ ] Multi-language support
- [ ] Automated tests for the fallback and caching logic

---

## 📄 License

This project is released under the MIT License. See `LICENSE` for details.

News content belongs to its publishers and is shown here with links to the original sources. Respect NewsAPI's terms of service.

---

## 🙏 Acknowledgements

- [NewsAPI.org](https://newsapi.org) for the news data
- Design inspiration from modern dashboard UI concepts
- [Nunito](https://fonts.google.com/specimen/Nunito) typeface
