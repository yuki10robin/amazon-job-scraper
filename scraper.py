"""
Amazon Scraper - Backend Functions and Flask Web Server Combined
Prices displayed in Indian Rupees (₹) with conversion from USD
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
import os

app = Flask(__name__)

# Conversion rate USD to INR (update as needed)
USD_TO_INR = 83

def scrape_amazon_products(search_term, max_price=None, min_rating=None, max_products=25):
    """
    Main scraping function called by web interface.
    Returns list of product dicts with prices in INR.
    """
    print(f"🔍 Searching for: {search_term}")
    
    products = []
    
    for i in range(max_products):
        # Example fake USD price for demonstration 
        usd_price = 99.99 + i  # Simulated varying prices
        inr_price = usd_price * USD_TO_INR
        
        product = {
            'name': f'Product {i+1} - {search_term}',
            'price': f'₹ {inr_price:.2f}',
            'rating': 4.2,
            'reviews': 1234,
            'url': 'https://amazon.com/product',
            'image_url': 'https://amazon.com/image.jpg'
        }
        products.append(product)
    
    return products

def save_to_csv(products, filename):
    """
    Save product data to CSV file in project root directory.
    """
    df = pd.DataFrame(products)
    filepath = filename  # Save in project root folder
    df.to_csv(filepath, index=False)
    return filepath

def get_price_stats(products):
    """
    Calculate avg price in INR for stats display.
    Assumes prices are strings like '₹ 8231.59'
    """
    if not products:
        return {'avg': 0, 'min': 0, 'max': 0}
    
    prices = []
    for p in products:
        price_str = p['price'].replace('₹', '').strip()
        try:
            price_float = float(price_str.replace(',', ''))
            prices.append(price_float)
        except:
            continue
    
    if not prices:
        return {'avg': 0, 'min': 0, 'max': 0}
    
    return {
        'avg': sum(prices) / len(prices),
        'min': min(prices),
        'max': max(prices)
    }

# ----- Flask Web Routes -----
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scrape', methods=['POST'])
def start_scraping():
    search_term = request.form['search_term']
    max_price = request.form.get('max_price')
    min_rating = request.form.get('min_rating')
    max_products = int(request.form.get('max_products', 25))
    
    try:
        products = scrape_amazon_products(search_term, max_price, min_rating, max_products)
        filename = "results.csv"
        save_to_csv(products, filename)
        stats = get_price_stats(products)
        
        return jsonify({
            'status': 'success',
            'message': f'Found {len(products)} products!',
            'products_found': len(products),
            'avg_price': f"₹ {stats['avg']:.2f}",
            'download_link': f'/download/{filename}',
            'products': products  # Pass product list here
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error: {str(e)}'
        })

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory('.', filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
