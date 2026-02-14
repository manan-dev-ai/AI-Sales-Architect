# 🤖 AI Sales Architect

**Automated B2B Lead Generation & Outreach System**

AI Sales Architect is a fault-tolerant Python automation tool designed for freelancers and agencies. It streamlines the sales process by scraping business data from Google Maps, analyzing digital presence (rating, reviews, website) using Google's **Gemini 1.5 Flash** AI, and automatically generating high-conversion cold emails for every lead.

## 🚀 Key Features

* **📍 Intelligent Scraping:** Bypasses search bars and extracts Name, Rating, Reviews, and Website data directly from Google Maps results using `Playwright`.
* **🧠 AI Qualification:** Uses Gemini AI to categorize leads as "High Chance" or "Low Chance" based on digital gaps (e.g., missing website, low rating, or low review count).
* **✉️ Auto-Drafting:** Instantly writes a 40-word personalized cold email tailored to the business's specific weakness (SEO, Web Design, or Reputation Management).
* **🛡️ Duplicate Guard:** Automatically detects and skips businesses you have already scraped to prevent spamming.
* **💾 Fault-Tolerant Saving:** Includes a "Safe Save" loop that prevents crashes if the Excel file is currently open, ensuring zero data loss.
* **🔐 Secure Design:** Uses a "Bring Your Own Key" (BYOK) model, so no API keys are hardcoded.

## 🛠️ Tech Stack

* **Python 3.10+**
* **Playwright** (Browser Automation)
* **Pandas** (Data Management)
* **Google Gemini API** (AI Logic)
* **OpenPyXL** (Excel Handling)

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yourusername/AI-Sales-Architect.git](https://github.com/yourusername/AI-Sales-Architect.git)
    cd AI-Sales-Architect
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    playwright install
    ```

## 🏃‍♂️ Usage

1.  Run the script:
    ```bash
    python AI_Sales_Architect.py
    ```

2.  **Enter your API Key:**
    The tool will ask for your Google Gemini API Key.
    *(You can get a free key here: https://aistudio.google.com/)*

3.  **Watch it work:**
    The bot will launch a browser, scrape the data, and save a report to `Master_Lead_Database.xlsx`.

## 📊 Output Format

The tool generates an Excel file with the following columns:
* **Business Name**
* **Rating** & **Reviews**
* **Website** (URL or N/A)
* **Assistance_Area** (e.g., "Web Design", "SEO")
* **AI_Drafted_Email** (Ready-to-send sales copy)

## ⚠️ Disclaimer

This tool is for educational and portfolio purposes only. Please respect Google Maps' Terms of Service and use scraping responsibly.

---
*Created by [Manan]*
