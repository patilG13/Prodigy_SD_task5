import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import webbrowser
from urllib.parse import quote
from datetime import datetime

class AdvancedEcommerceScraper:
    """Advanced scraper with anti-detection and fallback mechanisms"""
    
    def __init__(self):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        # Multiple Amazon domains to rotate
        self.amazon_domains = [
            'https://www.amazon.com',
            'https://www.amazon.co.uk',
            'https://www.amazon.de'
        ]
    
    def get_headers(self):
        """Get realistic headers to bypass bot detection"""
        return {
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
            'DNT': '1'
        }
    
    def scrape_amazon(self, search_query, pages=1):
        """Advanced Amazon scraper with domain rotation"""
        all_products = []
        base_url = random.choice(self.amazon_domains)
        
        for page in range(1, pages + 1):
            try:
                # Build URL with encoded query
                url = f"{base_url}/s?k={quote(search_query)}&page={page}"
                
                # Add realistic delay
                time.sleep(random.uniform(3, 6))
                
                # Make request with advanced headers
                response = requests.get(url, headers=self.get_headers(), timeout=15)
                
                if response.status_code == 200:
                    products = self._parse_amazon_page(response.text, base_url)
                    all_products.extend(products)
                    print(f"✓ Page {page}: Found {len(products)} products")
                else:
                    print(f"✗ Page {page}: Status {response.status_code}")
                    # Try alternative domain
                    base_url = random.choice([d for d in self.amazon_domains if d != base_url])
                    
            except Exception as e:
                print(f"✗ Page {page}: Error - {e}")
                continue
        
        return all_products
    
    def _parse_amazon_page(self, html, base_url):
        """Parse Amazon search results with multiple selector strategies"""
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        # Try multiple selectors
        selectors = [
            'div[data-component-type="s-search-result"]',
            'div.s-result-item[data-asin]',
            '[data-asin]:not([data-asin=""])'
        ]
        
        for selector in selectors:
            items = soup.select(selector)
            if items:
                break
        
        if not items:
            items = soup.find_all('div', class_=lambda x: x and 's-result-item' in x)
        
        for item in items:
            try:
                # Extract data
                name = self._extract_text(item, ['span.a-text-normal', 'h2 a span', '.a-size-medium'])
                price = self._extract_text(item, ['span.a-price-whole', 'span.a-offscreen'])
                rating = self._extract_text(item, ['span.a-icon-alt'])
                rating = rating.split()[0] if rating and 'out of' in rating else rating
                
                reviews = self._extract_text(item, ['span.a-size-base.s-underline-text'])
                asin = item.get('data-asin', 'N/A')
                
                # Get URL
                link = item.select_one('a[href*="/dp/"], a[href*="/gp/"]')
                url = base_url + link['href'] if link and link.get('href') else 'N/A'
                
                if name and name != 'N/A':
                    products.append({
                        'name': name[:150],
                        'price': price or 'N/A',
                        'rating': rating or 'N/A',
                        'reviews': reviews or '0',
                        'asin': asin,
                        'url': url,
                        'source': 'Amazon',
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    
            except Exception as e:
                continue
        
        return products
    
    def _extract_text(self, element, selectors):
        """Extract text using multiple selectors"""
        for selector in selectors:
            elem = element.select_one(selector)
            if elem and elem.text.strip():
                return elem.text.strip()
        return 'N/A'
    
    def scrape_ebay(self, search_query, pages=1):
        """Scrape eBay products"""
        all_products = []
        base_url = "https://www.ebay.com"
        
        for page in range(1, pages + 1):
            try:
                url = f"{base_url}/sch/i.html?_nkw={quote(search_query)}&_pgn={page}"
                time.sleep(random.uniform(2, 4))
                
                response = requests.get(url, headers=self.get_headers(), timeout=15)
                
                if response.status_code == 200:
                    products = self._parse_ebay_page(response.text, base_url)
                    all_products.extend(products)
                    print(f"✓ eBay Page {page}: Found {len(products)} products")
                    
            except Exception as e:
                print(f"✗ eBay Page {page}: Error - {e}")
                continue
        
        return all_products
    
    def _parse_ebay_page(self, html, base_url):
        """Parse eBay search results"""
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        items = soup.find_all('li', class_='s-item')[1:]  # Skip first header item
        
        for item in items:
            try:
                name = self._extract_text(item, ['.s-item__title', 'h3'])
                price = self._extract_text(item, ['.s-item__price'])
                shipping = self._extract_text(item, ['.s-item__shipping'])
                condition = self._extract_text(item, ['.s-item__condition', '.SECONDARY_INFO'])
                
                link = item.select_one('a.s-item__link')
                url = link['href'] if link and link.get('href') else 'N/A'
                
                if name and not name.startswith('New Listing'):
                    products.append({
                        'name': name[:150],
                        'price': price or 'N/A',
                        'shipping': shipping or 'N/A',
                        'condition': condition or 'N/A',
                        'url': url,
                        'source': 'eBay',
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    
            except Exception as e:
                continue
        
        return products
    
    def save_to_csv(self, products, filename):
        """Save products to CSV"""
        if not products:
            return False
        
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = products[0].keys() if products else []
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(products)
        
        return True

class CompactScraperGUI:
    """Compact GUI for the scraper"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced E-commerce Scraper")
        self.root.geometry("1000x650")
        
        self.scraper = AdvancedEcommerceScraper()
        self.products = []
        self.scraping = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Create the user interface"""
        # Title
        tk.Label(self.root, text="🛒 Advanced E-commerce Scraper", 
                font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Control Frame
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10, fill='x', padx=20)
        
        # Website selection
        tk.Label(control_frame, text="Website:").grid(row=0, column=0, padx=5, pady=5)
        self.site_var = tk.StringVar(value="Amazon")
        site_menu = ttk.Combobox(control_frame, textvariable=self.site_var, 
                                values=["Amazon", "eBay"], state="readonly", width=10)
        site_menu.grid(row=0, column=1, padx=5, pady=5)
        
        # Search query
        tk.Label(control_frame, text="Search:").grid(row=0, column=2, padx=20, pady=5)
        self.search_var = tk.StringVar(value="laptop")
        tk.Entry(control_frame, textvariable=self.search_var, width=30).grid(row=0, column=3, padx=5, pady=5)
        
        # Pages
        tk.Label(control_frame, text="Pages:").grid(row=0, column=4, padx=20, pady=5)
        self.pages_var = tk.IntVar(value=1)
        ttk.Spinbox(control_frame, from_=1, to=5, textvariable=self.pages_var, width=5).grid(row=0, column=5, padx=5, pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        self.start_btn = tk.Button(btn_frame, text="▶ Start Scraping", command=self.start_scraping,
                                  bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'), width=15)
        self.start_btn.pack(side='left', padx=5)
        
        self.save_btn = tk.Button(btn_frame, text="💾 Save CSV", command=self.save_csv,
                                 state='disabled', width=12)
        self.save_btn.pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="🗑️ Clear", command=self.clear_results, width=10).pack(side='left', padx=5)
        
        # Progress
        self.progress = ttk.Progressbar(self.root, length=400, mode='determinate')
        self.progress.pack(pady=5)
        
        # Status
        self.status_var = tk.StringVar(value="Ready to scrape")
        tk.Label(self.root, textvariable=self.status_var).pack()
        
        # Results Treeview
        tree_frame = tk.Frame(self.root)
        tree_frame.pack(pady=10, fill='both', expand=True, padx=20)
        
        columns = ('#', 'Name', 'Price', 'Rating', 'Source')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100 if col != 'Name' else 400)
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click
        self.tree.bind('<Double-1>', self.open_url)
        
        # Product count
        self.count_var = tk.StringVar(value="Products: 0")
        tk.Label(self.root, textvariable=self.count_var, font=('Arial', 10, 'bold')).pack(pady=5)
    
    def start_scraping(self):
        """Start scraping process"""
        if self.scraping:
            return
            
        query = self.search_var.get().strip()
        if not query:
            messagebox.showwarning("Error", "Please enter a search query")
            return
        
        # Reset UI
        self.scraping = True
        self.start_btn.config(state='disabled', text="⏳ Scraping...")
        self.save_btn.config(state='disabled')
        self.status_var.set(f"Scraping {self.site_var.get()} for '{query}'...")
        self.progress['value'] = 0
        
        # Clear previous results
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Start thread
        thread = threading.Thread(target=self.scrape_thread, daemon=True)
        thread.start()
    
    def scrape_thread(self):
        """Scraping thread"""
        try:
            query = self.search_var.get()
            pages = self.pages_var.get()
            site = self.site_var.get()
            
            # Scrape based on site
            if site == "Amazon":
                self.products = self.scraper.scrape_amazon(query, pages)
            else:  # eBay
                self.products = self.scraper.scrape_ebay(query, pages)
            
            # Update UI
            self.root.after(0, self.update_results)
            
            if self.products:
                self.root.after(0, lambda: self.status_var.set(
                    f"✓ Found {len(self.products)} products from {site}"))
                self.root.after(0, lambda: self.save_btn.config(state='normal'))
            else:
                self.root.after(0, lambda: self.status_var.set("No products found"))
                
        except Exception as e:
            self.root.after(0, lambda: self.status_var.set(f"Error: {str(e)}"))
            messagebox.showerror("Error", f"Scraping failed: {str(e)}")
        finally:
            self.root.after(0, self.finish_scraping)
            self.progress['value'] = 100
    
    def update_results(self):
        """Update treeview with results"""
        for i, product in enumerate(self.products, 1):
            self.tree.insert('', 'end', values=(
                i,
                product['name'][:80] + ('...' if len(product['name']) > 80 else ''),
                product.get('price', 'N/A'),
                product.get('rating', product.get('condition', 'N/A')),
                product['source']
            ))
            
            # Update progress
            if self.products:
                progress = (i / len(self.products)) * 100
                self.progress['value'] = progress
                self.root.update_idletasks()
        
        self.count_var.set(f"Products: {len(self.products)}")
    
    def finish_scraping(self):
        """Finish scraping process"""
        self.scraping = False
        self.start_btn.config(state='normal', text="▶ Start Scraping")
    
    def save_csv(self):
        """Save results to CSV"""
        if not self.products:
            messagebox.showwarning("No Data", "No products to save")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if filename:
            try:
                if self.scraper.save_to_csv(self.products, filename):
                    messagebox.showinfo("Success", f"Saved {len(self.products)} products")
                    self.status_var.set(f"Saved to {os.path.basename(filename)}")
                else:
                    messagebox.showerror("Error", "Failed to save file")
            except Exception as e:
                messagebox.showerror("Error", f"Save failed: {str(e)}")
    
    def clear_results(self):
        """Clear all results"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.products = []
        self.save_btn.config(state='disabled')
        self.status_var.set("Ready to scrape")
        self.progress['value'] = 0
        self.count_var.set("Products: 0")
    
    def open_url(self, event):
        """Open selected product URL"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            idx = item['values'][0] - 1
            
            if 0 <= idx < len(self.products):
                url = self.products[idx].get('url')
                if url and url != 'N/A':
                    webbrowser.open(url)
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

# Run the application
if __name__ == "__main__":
    print("Advanced E-commerce Scraper")
    print("=" * 30)
    print("Features:")
    print("- Solves 503 errors with domain rotation")
    print("- Realistic headers to bypass bot detection")
    print("- Supports Amazon and eBay")
    print("- CSV export with timestamps")
    print("- Double-click to open product URLs")
    print("=" * 30)
    
    app = CompactScraperGUI()
    app.run()