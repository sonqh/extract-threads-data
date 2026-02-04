#!/usr/bin/env python3
"""
Instagram Threads Parser
Extracts and groups posts by caption, images, and product information (URLs)
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
import urllib.parse


class ThreadsParser:
    def __init__(self, html_file_path: str):
        """Initialize parser with HTML file"""
        self.html_file = Path(html_file_path)
        self.posts = []
        
    def parse(self) -> List[Dict[str, Any]]:
        """Parse HTML file and extract all posts"""
        with open(self.html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        soup = BeautifulSoup(content, 'html.parser')
        
        # Find all post containers
        post_containers = soup.find_all('div', class_='pam _3-95 _2ph- _a6-g uiBoxWhite noborder')
        
        for container in post_containers:
            post = self._extract_post(container)
            if post:
                self.posts.append(post)
        
        return self.posts
    
    def _extract_post(self, container) -> Dict[str, Any]:
        """Extract post data from a container"""
        post = {
            'caption': None,
            'images': [],
            'videos': [],
            'product_urls': [],
            'timestamp': None,
            'is_reply': None,
            'reply_settings': None,
            'raw_html': str(container)
        }
        
        # Extract caption (h2 text)
        caption_elem = container.find('h2', class_='_3-95 _2pim _a6-h _a6-i')
        if caption_elem:
            post['caption'] = caption_elem.get_text(strip=True)
        
        # Extract is_reply status first (needed to determine if URLs should be extracted)
        table = container.find('table')
        if table:
            rows = table.find_all('tr')
            for row in rows:
                tds = row.find_all('td')
                if len(tds) >= 2:
                    key = tds[0].get_text(strip=True)
                    value = tds[1].get_text(strip=True)
                    
                    if 'Is reply' in key:
                        post['is_reply'] = value.lower() == 'true'
                    elif 'Who can reply' in key:
                        post['reply_settings'] = value
        
        # Only extract product URLs from main posts, not replies
        # Replies with Shopee links are comments/responses, not product posts
        if post['caption'] and not post['is_reply']:
            post['product_urls'] = self._extract_urls_from_text(post['caption'])
        
        # Extract images
        images = container.find_all('a', {'target': '_blank'})
        for img_link in images:
            img_tag = img_link.find('img')
            video_tag = img_link.find('video')
            
            if img_tag and img_tag.get('src'):
                # Convert .webp to .jpg since images have been converted
                img_src = img_tag.get('src')
                if img_src.endswith('.webp'):
                    img_src = img_src[:-5] + '.jpg'
                post['images'].append({
                    'src': img_src,
                    'alt': img_tag.get('alt', ''),
                    'type': 'image'
                })
            elif video_tag and video_tag.get('src'):
                post['videos'].append({
                    'src': video_tag.get('src'),
                    'type': 'video'
                })
        
        # Extract metadata (timestamp)
        timestamp_elem = container.find('div', class_='_3-94 _a6-o')
        if timestamp_elem:
            post['timestamp'] = timestamp_elem.get_text(strip=True)
        
        # Only return post if it has content
        if post['caption'] or post['images'] or post['videos']:
            return post
        
        return None
    
    def _extract_urls_from_text(self, text: str) -> List[str]:
        """Extract URLs from caption text"""
        # Find all URLs in text
        url_pattern = r'https?://[^\s\)]+'
        urls = re.findall(url_pattern, text)
        return urls
    
    def group_by_product(self) -> Dict[str, List[Dict[str, Any]]]:
        """Group posts by product URL"""
        grouped = {}
        
        for post in self.posts:
            if post['product_urls']:
                # Use first URL as key
                url = post['product_urls'][0]
                if url not in grouped:
                    grouped[url] = []
                grouped[url].append(post)
            else:
                # Group posts without URLs under 'no_product'
                if 'no_product' not in grouped:
                    grouped['no_product'] = []
                grouped['no_product'].append(post)
        
        return grouped
    
    def group_by_similarity(self, threshold: float = 0.5) -> Dict[int, List[Dict[str, Any]]]:
        """Group posts by caption/image similarity"""
        from difflib import SequenceMatcher
        
        grouped = {}
        group_id = 0
        used = set()
        
        for i, post1 in enumerate(self.posts):
            if i in used:
                continue
                
            group = [post1]
            used.add(i)
            
            for j, post2 in enumerate(self.posts[i+1:], start=i+1):
                if j in used:
                    continue
                
                # Calculate similarity between captions
                caption1 = post1['caption'] or ''
                caption2 = post2['caption'] or ''
                
                similarity = SequenceMatcher(None, caption1, caption2).ratio()
                
                # If similar enough or share product URL, group them
                if similarity >= threshold or (
                    post1['product_urls'] and post2['product_urls'] and
                    set(post1['product_urls']) & set(post2['product_urls'])
                ):
                    group.append(post2)
                    used.add(j)
            
            grouped[group_id] = group
            group_id += 1
        
        return grouped
    
    def export_json(self, output_file: str, grouped_by: str = 'product'):
        """Export grouped posts to JSON"""
        if grouped_by == 'product':
            data = self.group_by_product()
        elif grouped_by == 'similarity':
            data = self.group_by_similarity()
        else:
            data = {'posts': self.posts}
        
        # Convert to JSON-serializable format
        json_data = self._make_serializable(data)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        print(f"Exported {len(self.posts)} posts to {output_file}")
    
    def _make_serializable(self, obj):
        """Convert objects to JSON-serializable format"""
        if isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            return str(obj)
    
    def export_csv(self, output_file: str):
        """Export posts to CSV format"""
        import csv
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'ID', 'Caption', 'Image Count', 'Video Count', 
                'Product URLs', 'Timestamp', 'Is Reply', 'Reply Settings'
            ])
            
            # Rows
            for idx, post in enumerate(self.posts, 1):
                writer.writerow([
                    idx,
                    post['caption'] or '',
                    len(post['images']),
                    len(post['videos']),
                    ' | '.join(post['product_urls']),
                    post['timestamp'] or '',
                    post['is_reply'],
                    post['reply_settings'] or ''
                ])
        
        print(f"Exported {len(self.posts)} posts to {output_file}")
    
    def create_mapping(self) -> Dict[str, Any]:
        """Create a comprehensive mapping of images to captions and products"""
        mapping = {
            'total_posts': len(self.posts),
            'total_images': sum(len(p['images']) for p in self.posts),
            'total_videos': sum(len(p['videos']) for p in self.posts),
            'total_products': len(set(url for p in self.posts for url in p['product_urls'])),
            'posts': []
        }
        
        for idx, post in enumerate(self.posts, 1):
            post_mapping = {
                'post_id': idx,
                'caption': post['caption'],
                'timestamp': post['timestamp'],
                'images': post['images'],
                'videos': post['videos'],
                'products': []
            }
            
            # Map product URLs with extracted product info
            for url in post['product_urls']:
                product_info = self._parse_product_url(url)
                post_mapping['products'].append(product_info)
            
            mapping['posts'].append(post_mapping)
        
        return mapping
    
    def _parse_product_url(self, url: str) -> Dict[str, str]:
        """Parse product URL and extract useful info"""
        parsed = urllib.parse.urlparse(url)
        
        product = {
            'url': url,
            'source': parsed.netloc,
            'path': parsed.path,
            'query': parsed.query
        }
        
        # Try to extract product ID or code
        if 's.shopee.vn' in url:
            product['platform'] = 'Shopee'
            # Extract code from Shopee URL
            match = re.search(r'/([a-zA-Z0-9]+)/?(?:\?|$)', url)
            if match:
                product['product_code'] = match.group(1)
        
        return product
    
    def print_summary(self):
        """Print summary statistics"""
        print("\n" + "="*60)
        print("INSTAGRAM THREADS PARSER - SUMMARY")
        print("="*60)
        
        print(f"\nTotal Posts: {len(self.posts)}")
        print(f"Total Images: {sum(len(p['images']) for p in self.posts)}")
        print(f"Total Videos: {sum(len(p['videos']) for p in self.posts)}")
        
        # Count posts with product URLs
        posts_with_products = sum(1 for p in self.posts if p['product_urls'])
        print(f"Posts with Product URLs: {posts_with_products}")
        
        # Count unique products
        all_urls = set()
        for post in self.posts:
            all_urls.update(post['product_urls'])
        print(f"Unique Products: {len(all_urls)}")
        
        # Group by product
        grouped = self.group_by_product()
        print(f"Product Groups: {len(grouped) - (1 if 'no_product' in grouped else 0)}")
        
        print("\n" + "="*60)


def main():
    """Main execution"""
    # Path to the HTML file
    html_file = '/Users/sonquach/Downloads/instagram-museinrose102-2026-01-22-YQWU4Y1Q/your_instagram_activity/threads/threads_and_replies.html'
    
    # Create parser
    parser = ThreadsParser(html_file)
    
    # Parse HTML
    print("Parsing HTML file...")
    posts = parser.parse()
    print(f"Found {len(posts)} posts")
    
    # Print summary
    parser.print_summary()
    
    # Export to different formats
    output_dir = Path(html_file).parent / 'parsed_data'
    output_dir.mkdir(exist_ok=True)
    
    print("\nExporting data...")
    
    # Export grouped by product
    parser.export_json(
        str(output_dir / 'posts_grouped_by_product.json'),
        grouped_by='product'
    )
    
    # Export grouped by similarity
    parser.export_json(
        str(output_dir / 'posts_grouped_by_similarity.json'),
        grouped_by='similarity'
    )
    
    # Export to CSV
    parser.export_csv(str(output_dir / 'posts.csv'))
    
    # Create comprehensive mapping
    mapping = parser.create_mapping()
    with open(output_dir / 'image_caption_product_mapping.json', 'w', encoding='utf-8') as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)
    print(f"Exported mapping to image_caption_product_mapping.json")
    
    print(f"\n✅ All data exported to: {output_dir}")


if __name__ == '__main__':
    main()
