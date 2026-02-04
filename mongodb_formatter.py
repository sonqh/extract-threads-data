#!/usr/bin/env python3
"""
MongoDB Document Formatter
Converts parsed Instagram data with ImgBB URLs into MongoDB-ready documents
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any


class MongoDBFormatter:
    def __init__(self, json_dir: str, mapping_file: str):
        """Initialize formatter"""
        self.json_dir = Path(json_dir)
        self.mapping_file = Path(mapping_file)
        self.image_links = {}
        self.posts = []
        
    def load_image_mapping(self) -> bool:
        """Load image URL mapping from ImgBB"""
        if not self.mapping_file.exists():
            print(f"❌ Mapping file not found: {self.mapping_file}")
            return False
        
        try:
            with open(self.mapping_file, 'r') as f:
                data = json.load(f)
                self.image_links = data.get('images', {})
                print(f"✅ Loaded {len(self.image_links)} image mappings")
                return True
        except Exception as e:
            print(f"❌ Error loading mapping: {e}")
            return False
    
    def load_parsed_data(self) -> bool:
        """Load parsed Instagram data"""
        mapping_file = self.json_dir / 'image_caption_product_mapping.json'
        
        if not mapping_file.exists():
            print(f"❌ Parsed data not found: {mapping_file}")
            return False
        
        try:
            with open(mapping_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.posts = data.get('posts', [])
                print(f"✅ Loaded {len(self.posts)} posts from parsed data")
                return True
        except Exception as e:
            print(f"❌ Error loading parsed data: {e}")
            return False
    
    def format_for_mongodb(self) -> List[Dict[str, Any]]:
        """Convert to MongoDB document format"""
        print("\n" + "="*70)
        print("MONGODB DOCUMENT FORMATTER")
        print("="*70)
        
        mongodb_docs = []
        
        for post in self.posts:
            doc = {
                '_id': f"instagram_post_{post['post_id']}",
                'source': 'instagram_threads',
                'post_id': post['post_id'],
                'content': {
                    'caption': post.get('caption'),
                    'timestamp': post.get('timestamp'),
                    'parsed_date': self._parse_timestamp(post.get('timestamp'))
                },
                'media': [],
                'products': [],
                'metadata': {
                    'created_at': datetime.utcnow().isoformat(),
                    'updated_at': datetime.utcnow().isoformat()
                }
            }
            
            # Process images
            if post.get('images'):
                for img in post['images']:
                    img_doc = {
                        'filename': Path(img.get('src', '')).name,
                        'local_path': img.get('src'),
                        'type': img.get('type', 'image'),
                        'alt_text': img.get('alt', '')
                    }
                    
                    # Add ImgBB URLs if available
                    filename = Path(img.get('src', '')).name
                    if filename in self.image_links:
                        imgbb_data = self.image_links[filename]
                        
                        # Handle both old format (string) and new format (dict)
                        if isinstance(imgbb_data, str):
                            img_doc['imgbb'] = {
                                'url': imgbb_data
                            }
                        else:
                            img_doc['imgbb'] = imgbb_data
                    
                    doc['media'].append(img_doc)
            
            # Process products
            if post.get('products'):
                for product in post['products']:
                    product_doc = {
                        'url': product.get('url'),
                        'source': product.get('source', ''),
                        'platform': product.get('platform', ''),
                        'product_code': product.get('product_code', '')
                    }
                    doc['products'].append(product_doc)
            
            # Add index for search
            doc['search_text'] = f"{post.get('caption', '')} {' '.join([p.get('product_code', '') for p in post.get('products', [])])}".lower()
            
            mongodb_docs.append(doc)
        
        return mongodb_docs
    
    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse Instagram timestamp to datetime"""
        try:
            # Example: "Jan 17, 2026 9:21 am"
            dt = datetime.strptime(timestamp_str, "%b %d, %Y %I:%M %p")
            return dt.isoformat()
        except:
            return None
    
    def save_mongodb_json(self, output_file: str):
        """Save MongoDB documents as JSON"""
        mongodb_docs = self.format_for_mongodb()
        
        output_path = Path(output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(mongodb_docs, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Saved {len(mongodb_docs)} MongoDB documents to: {output_file}")
        return mongodb_docs
    
    def save_mongodb_jsonl(self, output_file: str):
        """Save as JSONL format (one document per line - for bulk import)"""
        mongodb_docs = self.format_for_mongodb()
        
        output_path = Path(output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            for doc in mongodb_docs:
                f.write(json.dumps(doc, ensure_ascii=False) + '\n')
        
        print(f"✅ Saved {len(mongodb_docs)} documents (JSONL format) to: {output_file}")
        return mongodb_docs
    
    def generate_import_commands(self, output_file: str, collection_name: str = 'instagram_posts'):
        """Generate MongoDB import commands"""
        commands = {
            'mongoimport_json': f'mongoimport --db your_db --collection {collection_name} --file mongodb_documents.json --jsonArray',
            'mongoimport_jsonl': f'mongoimport --db your_db --collection {collection_name} --file mongodb_documents.jsonl',
            'mongosh_insert': f"db.{collection_name}.insertMany(documents, {{ordered: false}})",
            'mongosh_create_indexes': f"""
// Create indexes for better query performance
db.{collection_name}.createIndex({{"post_id": 1}})
db.{collection_name}.createIndex({{"content.timestamp": 1}})
db.{collection_name}.createIndex({{"products.url": 1}})
db.{collection_name}.createIndex({{"search_text": "text"}})
db.{collection_name}.createIndex({{"media.imgbb.id": 1}})
            """
        }
        
        output_path = Path(output_file)
        with open(output_path, 'w') as f:
            f.write("# MongoDB Import Commands\n\n")
            for cmd_name, cmd_content in commands.items():
                f.write(f"## {cmd_name}\n")
                f.write(f"```bash\n{cmd_content}\n```\n\n")
        
        print(f"✅ Generated MongoDB commands: {output_file}")
    
    def print_sample_document(self):
        """Print a sample MongoDB document"""
        mongodb_docs = self.format_for_mongodb()
        
        if not mongodb_docs:
            print("❌ No documents generated")
            return
        
        print("\n" + "="*70)
        print("SAMPLE MONGODB DOCUMENT")
        print("="*70)
        print(json.dumps(mongodb_docs[0], indent=2, ensure_ascii=False))


def main():
    """Main execution"""
    json_dir = '/Users/sonquach/Downloads/instagram-museinrose102-2026-01-22-YQWU4Y1Q/your_instagram_activity/threads/parsed_data'
    mapping_file = f'{json_dir}/imgbb_links_mapping.json'
    
    formatter = MongoDBFormatter(json_dir, mapping_file)
    
    print("\n" + "="*70)
    print("MONGODB DOCUMENT GENERATOR")
    print("="*70)
    
    # Check if mapping file exists
    if not Path(mapping_file).exists():
        print(f"\n⚠️  Mapping file not found: {mapping_file}")
        print("\nNote: You can generate MongoDB documents without ImgBB URLs")
        print("      Then add them after upload completes.\n")
    else:
        if not formatter.load_image_mapping():
            print("⚠️  Could not load image mappings, continuing without them...")
    
    # Load parsed data
    if not formatter.load_parsed_data():
        print("\n❌ Failed to load parsed data. Run parse_threads.py first!")
        return
    
    # Save outputs
    output_dir = Path(json_dir)
    
    # JSON format (for bulk operations)
    formatter.save_mongodb_json(str(output_dir / 'mongodb_documents.json'))
    
    # JSONL format (for mongoimport)
    formatter.save_mongodb_jsonl(str(output_dir / 'mongodb_documents.jsonl'))
    
    # Generate import commands
    formatter.generate_import_commands(str(output_dir / 'MONGODB_IMPORT_COMMANDS.md'))
    
    # Print sample
    formatter.print_sample_document()
    
    # Print instructions
    print("\n" + "="*70)
    print("NEXT STEPS - IMPORT TO MONGODB")
    print("="*70)
    print("""
Option 1: Using mongoimport (command line)
-------------------------------------------
mongoimport --db instagram_db --collection posts \\
  --file mongodb_documents.jsonl \\
  --uri "mongodb+srv://user:pass@cluster.mongodb.net/"

Option 2: Using mongosh (interactive)
--------------------------------------
mongosh "mongodb+srv://user:pass@cluster.mongodb.net/instagram_db"

// Then in mongosh:
db.posts.insertMany(db.posts_backup.find().toArray())

Option 3: Using Python + PyMongo
---------------------------------
from pymongo import MongoClient
client = MongoClient('mongodb+srv://user:pass@...')
db = client.instagram_db
with open('mongodb_documents.jsonl') as f:
    docs = [json.loads(line) for line in f]
    db.posts.insert_many(docs)

Option 4: Using MongoDB Atlas UI
---------------------------------
1. Go to Atlas Cluster
2. Collections → Create New Collection
3. Use Import/Export → Select JSONL file

Reference: See MONGODB_IMPORT_COMMANDS.md for detailed commands
    """)
    
    print("="*70)


if __name__ == '__main__':
    main()
