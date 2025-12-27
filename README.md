🛒 E-commerce Scraper

A Python GUI web scraper for Amazon and eBay with anti-detection features, built using Tkinter, BeautifulSoup, and Requests.

Features

🌐 Multi-Platform Support – Scrapes Amazon (multiple domains) and eBay

🛡️ Anti-Detection – Random user agents, realistic delays, and domain rotation

🔍 Smart Parsing – Multiple CSS selector fallback strategies

💾 CSV Export – Save scraped data with timestamps

🖱️ Interactive UI – Double-click products to open URLs in browser

⏱️ Real-time Progress – Progress bar and live status updates

📊 Product Details – Name, price, rating, reviews, condition, ASIN, URLs

Requirements

bash
pip install requests beautifulsoup4
How to Run
bash
python web_scraping.py
GUI Controls
Control	Description
Website Dropdown	Choose Amazon or eBay
Search Box	Enter product to search
Pages Spinner	Number of pages to scrape (1-5)
▶ Start Scraping	Begin scraping process
💾 Save CSV	Export results to CSV file
🗑️ Clear	Clear all results

Scraped Data Fields
Amazon:
Product Name

Price

Rating (out of 5)

Number of Reviews

ASIN (Amazon Standard Identification Number)

URL

Timestamp

eBay:
Product Name

Price

Shipping Cost

Item Condition

URL

Timestamp

Anti-Detection Features
Rotating User Agents – 3 different browser signatures

Random Delays – 2-6 seconds between requests

Multiple Amazon Domains – .com, .co.uk, .de rotation

Realistic Headers – Full HTTP header simulation

503 Error Handling – Automatic domain switching

File Output
CSV files named products_YYYYMMDD_HHMMSS.csv

UTF-8 encoding

Includes all scraped fields

Automatic directory creation

Usage Tips
Start Simple – Use 1 page initially to test

Use Specific Queries – "gaming laptop" vs just "laptop"

Check Connection – Ensure stable internet connection

Respect Rate Limits – Too many requests may trigger blocks

Double-Click Products – Opens product page in default browser

Files

web_scraping.py – Main application file

products_*.csv – Exported data files

License
