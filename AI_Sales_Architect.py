"""
AI Sales Architect
Author: Manan (Smart Freelancer)
Description: Automated B2B Lead Generation & AI Email Drafting Tool.
"""

import os
import time
import json
import pandas as pd
import google.generativeai as genai
from playwright.sync_api import sync_playwright

# ==========================================
# 🔐 CONFIGURATION
# ==========================================
# TODO: Replace with your actual Gemini API Key
def get_api_key():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print("🔐 Security Check: No API Key found in code.")
        key = input("👉 Please paste your Google Gemini API Key: ").strip()
    return key
GEMINI_API_KEY = get_api_key()  
SEARCH_QUERY = "Interior Designers in India"
LEAD_LIMIT = 10  # Target number of leads to scrape
OUTPUT_FILE = "Master_Lead_Database.xlsx"

# Initialize AI
genai.configure(api_key=GEMINI_API_KEY)

class LeadBot:
    def __init__(self):
        self.new_leads = []

    def get_existing_leads(self):
        """Loads existing Excel file to prevent duplicates."""
        if os.path.exists(OUTPUT_FILE):
            try:
                df = pd.read_excel(OUTPUT_FILE)
                return set(df['Business Name'].astype(str).str.strip())
            except:
                return set()
        return set()

    def scrape_data(self):
        """Main scraping logic using Playwright."""
        existing_names = self.get_existing_leads()
        print(f"📂 Database Loaded. Ignoring {len(existing_names)} previous leads.")

        with sync_playwright() as p:
            # Launch Browser (Headless=False for demo purposes)
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(viewport={'width': 1920, 'height': 1080})
            page = context.new_page()

            print(f"🚀 Launching Search: {SEARCH_QUERY}")
            # Direct navigation to avoid search bar issues
            page.goto(f"https://www.google.com/maps/search/{SEARCH_QUERY.replace(' ', '+')}", timeout=60000)

            # Handle 'Accept Cookies' if present
            try:
                page.get_by_role("button", name="Accept all").click(timeout=3000)
            except:
                pass

            # Wait for results to load
            try:
                page.wait_for_selector('div[role="feed"]', timeout=20000)
            except:
                print("❌ Error: Results list did not load.")
                browser.close()
                return

            print("🔄 Scrolling through the list...")
            
            # --- SCROLL LOGIC ---
            previous_count = 0
            stuck_counter = 0

            while True:
                page.mouse.wheel(0, 3000)
                time.sleep(2) 
                
                cards = page.locator('div.Nv2PK').all()
                current_count = len(cards)

                # End Detection: Google Message
                if page.locator("span.HlvSq").is_visible() or page.get_by_text("You've reached the end of the list").is_visible():
                    print("\n🛑 END DETECTED: Reached end of list.")
                    break

                # End Detection: Stuck Counter
                if current_count == previous_count:
                    stuck_counter += 1
                    if stuck_counter >= 3:
                        print(f"\n🛑 END DETECTED: No new businesses loading.")
                        break
                else:
                    stuck_counter = 0
                
                previous_count = current_count
                
                # End Detection: User Limit
                if current_count >= LEAD_LIMIT:
                    print(f"\n🎯 Target Limit Reached ({current_count} leads). Stopping.")
                    break
                
                print(f"   Values loaded: {current_count}...")

            # --- EXTRACTION ---
            print(f"\n🕵️  Extracting data from {len(cards)} businesses...")
            
            for card in cards:
                try:
                    if card.locator(".qBF1Pd").count() == 0: continue
                    name = card.locator(".qBF1Pd").first.inner_text().strip()

                    # Skip duplicates
                    if name in existing_names: continue 

                    # Safe extraction
                    rating = card.locator(".MW4etd").first.inner_text() if card.locator(".MW4etd").count() > 0 else "0.0"
                    reviews = card.locator(".UY7F9").first.inner_text().strip("()") if card.locator(".UY7F9").count() > 0 else "0"
                    
                    website = "N/A"
                    if card.locator("a.hfpxzc").count() > 0:
                        website = card.locator("a.hfpxzc").first.get_attribute("href")

                    self.new_leads.append({
                        "Business Name": name,
                        "Rating": rating,
                        "Reviews": reviews,
                        "Website": website,
                        "Scraped_Date": time.strftime("%Y-%m-%d")
                    })
                    existing_names.add(name)
                    print(f"   ✅ Captured: {name}")

                except:
                    continue
            
            browser.close()

    def analyze_and_save(self):
        """Runs AI analysis and saves data safely."""
        if not self.new_leads:
            print("\n🤷 No new leads were found to save.")
            return

        print(f"\n🤖 AI Agent analyzing {len(self.new_leads)} NEW leads...")
        model = genai.GenerativeModel('gemini-1.5-flash')

        for lead in self.new_leads:
            try:
                # --- INTELLIGENT PROMPT ---
                prompt = f"""
                Analyze this business for a digital agency.
                Name: {lead['Business Name']}
                Rating: {lead['Rating']}
                Website: {lead['Website']}
                
                Task:
                1. Identify 'Assistance Area' (Web Design, Reputation Mgmt, or SEO).
                2. Categorize chance of sale (High/Low).
                3. Write a 40-word cold email.

                Return JSON: 
                {{
                    "Assistance_Area": "...", 
                    "category": "High/Low", 
                    "email_subject": "...", 
                    "email_body": "..."
                }}
                """
                response = model.generate_content(prompt)
                ai_data = json.loads(response.text.replace("```json", "").replace("```", "").strip())
                lead.update(ai_data)
                print(f"   🧠 Analyzed: {lead['Business Name']} -> {ai_data['Assistance_Area']}")
                time.sleep(0.5) 
            except:
                lead.update({"Assistance_Area": "Manual Check", "category": "Error"})

        # --- SAFE SAVING LOGIC ---
        new_df = pd.DataFrame(self.new_leads)
        
        # Load existing if available
        if os.path.exists(OUTPUT_FILE):
            try:
                old_df = pd.read_excel(OUTPUT_FILE)
                combined_df = pd.concat([old_df, new_df], ignore_index=True)
            except:
                combined_df = new_df
        else:
            combined_df = new_df

        # Retry loop for Permission Errors (Fixes 'File Open' crash)
        while True:
            try:
                combined_df.to_excel(OUTPUT_FILE, index=False)
                print(f"\n💾 MISSION COMPLETE: Saved {len(self.new_leads)} new leads to {OUTPUT_FILE}")
                print(f"   (Total Database Size: {len(combined_df)})")
                break 
            except PermissionError:
                print(f"\n⚠️ ERROR: {OUTPUT_FILE} is OPEN in Excel!")
                input("👉 Please CLOSE the Excel file and press Enter to retry...")
            except Exception as e:
                print(f"❌ Unexpected Error: {e}")
                break

if __name__ == "__main__":
    bot = LeadBot()
    bot.scrape_data()
    bot.analyze_and_save()