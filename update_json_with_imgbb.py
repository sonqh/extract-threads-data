#!/usr/bin/env python3
"""
Update JSON files with ImgBB URLs
Adds imgbb_url field to all image references in the parsed JSON data
"""

import json
from pathlib import Path
from typing import Dict, Any


class JSONUpdater:
    def __init__(self, json_dir: str, mapping_file: str):
        """Initialize updater"""
        self.json_dir = Path(json_dir)
        self.mapping_file = Path(mapping_file)
        self.image_links = self._load_mapping()
        self.updated_count = 0
        
    def _load_mapping(self) -> Dict[str, str]:
        """Load imgbb links mapping"""
        if not self.mapping_file.exists():
            print(f"❌ Mapping file not found: {self.mapping_file}")
            print("   Make sure you run the upload script first!")
            return {}
        
        try:
            with open(self.mapping_file, 'r') as f:
                data = json.load(f)
                return data.get('images', {})
        except Exception as e:
            print(f"❌ Error loading mapping: {e}")
            return {}
    
    def update_all_json(self):
        """Update all JSON files with imgbb links"""
        print("\n" + "="*70)
        print("JSON UPDATER - Adding ImgBB URLs to JSON Files")
        print("="*70)
        
        if not self.image_links:
            print("\n❌ No image links found. Upload images first!")
            return
        
        print(f"\n📊 Loaded {len(self.image_links)} imgbb URLs from mapping")
        print(f"📁 Processing JSON files in: {self.json_dir}\n")
        
        json_files = [
            'image_caption_product_mapping.json',
            'posts_grouped_by_product.json',
            'posts_grouped_by_similarity.json'
        ]
        
        for json_file in json_files:
            file_path = self.json_dir / json_file
            if not file_path.exists():
                print(f"⏭️  {json_file} - Not found")
                continue
            
            self._update_json_file(file_path, json_file)
        
        self._print_summary()
    
    def _update_json_file(self, file_path: Path, filename: str):
        """Update a single JSON file"""
        try:
            print(f"📝 Updating {filename}...", end=' ')
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Detect structure and update accordingly
            updated = 0
            
            if 'posts' in data and isinstance(data['posts'], list):
                # image_caption_product_mapping.json structure
                for post in data['posts']:
                    updated += self._update_post_images(post)
            
            elif isinstance(data, dict):
                # posts_grouped_by_product.json or posts_grouped_by_similarity.json
                for key, posts in data.items():
                    if isinstance(posts, list):
                        for post in posts:
                            updated += self._update_post_images(post)
            
            # Save updated file
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.updated_count += updated
            print(f"✅ Updated {updated} image URLs")
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    def _update_post_images(self, post: dict) -> int:
        """Update images in a post"""
        updated = 0
        
        if 'images' in post and isinstance(post['images'], list):
            for img in post['images']:
                if isinstance(img, dict) and 'src' in img:
                    filename = Path(img['src']).name
                    
                    if filename in self.image_links:
                        img['imgbb_url'] = self.image_links[filename]
                        # Keep original src as backup
                        if 'original_src' not in img:
                            img['original_src'] = img['src']
                        updated += 1
        
        return updated
    
    def _print_summary(self):
        """Print summary"""
        print("\n" + "="*70)
        print("UPDATE SUMMARY")
        print("="*70)
        print(f"\n✅ Total image URLs added: {self.updated_count}")
        print(f"\n📁 Updated files are ready to use!")
        print(f"   - All images now have 'imgbb_url' field")
        print(f"   - Original paths preserved in 'original_src'")
        print(f"   - Use imgbb_url for web-safe shareable links")
        print("\n" + "="*70)
    
    def export_url_list(self, output_file: str):
        """Export just the URLs for easy reference"""
        urls = list(self.image_links.values())
        unique_urls = list(set(urls))
        
        with open(output_file, 'w') as f:
            f.write("# ImgBB Direct URLs\n")
            f.write(f"# Total: {len(urls)} images ({len(unique_urls)} unique)\n\n")
            for url in sorted(unique_urls):
                f.write(f"{url}\n")
        
        print(f"\n✅ Exported {len(unique_urls)} unique URLs to: {output_file}")


def main():
    """Main execution"""
    json_dir = '/Users/sonquach/Downloads/instagram-museinrose102-2026-01-22-YQWU4Y1Q/your_instagram_activity/threads/parsed_data'
    mapping_file = f'{json_dir}/imgbb_links_mapping.json'
    
    updater = JSONUpdater(json_dir, mapping_file)
    
    # Check if mapping file exists
    if not Path(mapping_file).exists():
        print(f"\n❌ Mapping file not found: {mapping_file}")
        print("\nTo create it, run the upload script first:")
        print("  python3 upload_images_imgbb.py")
        print("  OR")
        print("  IMGBB_API_KEY='your_key' python3 batch_imgbb_uploader.py")
        return
    
    # Update JSON files
    updater.update_all_json()
    
    # Export URL list
    url_list_file = f'{json_dir}/all_imgbb_urls.txt'
    updater.export_url_list(url_list_file)
    
    print(f"\n✨ Done! Your JSON files now include ImgBB URLs")


if __name__ == '__main__':
    main()
