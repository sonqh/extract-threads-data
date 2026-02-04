#!/usr/bin/env python3
"""
Image Converter and ImgBB Uploader with Duplicate Detection
Converts WebP images to JPG, detects duplicates, and uploads to ImgBB
"""

import json
import os
import sys
import time
import requests
import hashlib
from pathlib import Path
from PIL import Image
import concurrent.futures
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class ImageConverterWithDedup:
    def __init__(self, media_dir: str, imgbb_api_key: str = None):
        """Initialize converter"""
        self.media_dir = Path(media_dir)
        self.imgbb_api_key = imgbb_api_key
        self.converted_count = 0
        self.skipped_count = 0
        self.upload_count = 0
        self.duplicate_count = 0
        self.failed_uploads = []
        self.image_links = {}  # Maps filename to imgbb URL
        self.file_hashes = {}  # Maps file hash to imgbb URL
        self.hash_to_filenames = {}  # Maps hash to list of filenames with same content
        
    def _calculate_file_hash(self, file_path: Path, algorithm: str = 'md5') -> str:
        """Calculate file hash (MD5)"""
        hash_obj = hashlib.new(algorithm)
        
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            print(f"  ❌ Error hashing {file_path.name}: {e}")
            return None
    
    def _load_existing_hashes(self):
        """Load file hashes from previous uploads"""
        mapping_file = self.media_dir.parent / 'your_instagram_activity' / 'threads' / 'parsed_data' / 'imgbb_links_mapping.json'
        
        if mapping_file.exists():
            try:
                with open(mapping_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Load file hashes if available
                    if 'file_hashes' in data:
                        self.file_hashes = data['file_hashes']
                        print(f"\n✅ Loaded {len(self.file_hashes)} previous file hashes")
                        print(f"   Duplicates will be skipped to save upload time and quota!")
            except Exception as e:
                print(f"⚠️  Could not load previous hashes: {e}")
    
    def _is_duplicate(self, file_hash: str) -> tuple:
        """Check if file is duplicate (same content)
        Returns: (is_duplicate, original_filename, imgbb_url)
        """
        if file_hash in self.file_hashes:
            return (True, self.file_hashes[file_hash].get('filename'), 
                    self.file_hashes[file_hash].get('imgbb_url'))
        return (False, None, None)
    
    def convert_webp_to_jpg(self, quality: int = 85) -> dict:
        """Convert all WebP images to JPG"""
        print("\n" + "="*60)
        print("STEP 1: Converting WebP to JPG")
        print("="*60)
        
        webp_files = list(self.media_dir.glob("*.webp"))
        print(f"Found {len(webp_files)} WebP files to convert")
        
        for i, webp_file in enumerate(webp_files, 1):
            try:
                jpg_file = webp_file.with_suffix(".jpg")
                
                # Skip if already converted
                if jpg_file.exists():
                    self.skipped_count += 1
                    if i % 100 == 0:
                        print(f"  [{i}/{len(webp_files)}] Skipped {jpg_file.name} (already exists)")
                    continue
                
                # Convert WebP to JPG
                img = Image.open(webp_file)
                
                # Convert RGBA to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'RGBA':
                        rgb_img.paste(img, mask=img.split()[-1])
                    else:
                        rgb_img.paste(img)
                    rgb_img.save(jpg_file, 'JPEG', quality=quality, optimize=True)
                else:
                    img.save(jpg_file, 'JPEG', quality=quality, optimize=True)
                
                self.converted_count += 1
                
                if i % 100 == 0:
                    print(f"  [{i}/{len(webp_files)}] Converted {jpg_file.name}")
            
            except Exception as e:
                print(f"  ❌ Error converting {webp_file.name}: {str(e)}")
        
        print(f"\n✅ Conversion complete:")
        print(f"   Converted: {self.converted_count}")
        print(f"   Skipped: {self.skipped_count}")
        
        return {
            'converted': self.converted_count,
            'skipped': self.skipped_count,
            'total': len(webp_files)
        }
    
    def upload_to_imgbb(self, max_workers: int = 3) -> dict:
        """Upload all JPG images to ImgBB with duplicate detection"""
        print("\n" + "="*60)
        print("STEP 2: Uploading to ImgBB (with Duplicate Detection)")
        print("="*60)
        
        if not self.imgbb_api_key:
            print("\n⚠️  No ImgBB API key provided. Skipping upload.")
            print("   Get one free at: https://imgbb.com/api")
            return {'uploaded': 0, 'duplicates': 0, 'failed': 0}
        
        # Load existing upload history
        self._load_existing_hashes()
        
        jpg_files = list(self.media_dir.glob("*.jpg"))
        print(f"\nFound {len(jpg_files)} JPG files to process")
        print(f"Using {max_workers} parallel workers for upload\n")
        
        # First pass: Check for duplicates
        print("🔍 Scanning for duplicates...")
        to_upload = []
        duplicates_found = {}
        
        for i, jpg_file in enumerate(jpg_files, 1):
            file_hash = self._calculate_file_hash(jpg_file)
            
            if file_hash is None:
                continue
            
            is_dup, original_name, imgbb_url = self._is_duplicate(file_hash)
            
            if is_dup:
                self.duplicate_count += 1
                duplicates_found[jpg_file.name] = {
                    'original': original_name,
                    'imgbb_url': imgbb_url,
                    'hash': file_hash
                }
                if self.duplicate_count % 100 == 0:
                    print(f"  [{self.duplicate_count}] Duplicate found: {jpg_file.name} (same as {original_name})")
            else:
                to_upload.append((jpg_file, file_hash))
            
            if i % 500 == 0:
                print(f"  Scanned: {i}/{len(jpg_files)}")
        
        print(f"\n📊 Duplicate Detection Results:")
        print(f"   Total Files: {len(jpg_files)}")
        print(f"   Duplicates (skip): {self.duplicate_count}")
        print(f"   New Files (upload): {len(to_upload)}")
        
        if self.duplicate_count > 0:
            saved_uploads = self.duplicate_count
            estimated_saved_hours = (saved_uploads * 100) / (25 * 1024 * 1024)  # ~100KB per image, 25MB/hour
            print(f"\n💾 Time Saved by Skipping Duplicates:")
            print(f"   Uploads Skipped: {saved_uploads}")
            print(f"   Est. Time Saved: ~{estimated_saved_hours:.1f} hours (free tier)")
        
        # Upload new files
        if len(to_upload) == 0:
            print("\n✅ No new files to upload! All images are duplicates.")
            return {
                'uploaded': 0,
                'duplicates': self.duplicate_count,
                'failed': 0
            }
        
        print(f"\n⏳ Uploading {len(to_upload)} new images...")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self._upload_single_image, jpg_file, file_hash): jpg_file 
                for jpg_file, file_hash in to_upload
            }
            
            for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
                jpg_file = futures[future]
                try:
                    result = future.result()
                    if result:
                        self.upload_count += 1
                        if i % 50 == 0:
                            print(f"  ✅ [{i}/{len(to_upload)}] Uploaded {jpg_file.name}")
                except Exception as e:
                    self.failed_uploads.append((jpg_file.name, str(e)))
                    print(f"  ❌ [{i}/{len(to_upload)}] Error uploading {jpg_file.name}: {str(e)[:50]}")
        
        print(f"\n✅ Upload complete:")
        print(f"   New Uploads: {self.upload_count}")
        print(f"   Duplicates Skipped: {self.duplicate_count}")
        print(f"   Failed: {len(self.failed_uploads)}")
        
        return {
            'uploaded': self.upload_count,
            'duplicates': self.duplicate_count,
            'failed': len(self.failed_uploads),
            'total': len(jpg_files)
        }
    
    def _upload_single_image(self, jpg_file: Path, file_hash: str) -> bool:
        """Upload a single image to ImgBB"""
        try:
            url = "https://api.imgbb.com/1/upload"
            
            with open(jpg_file, "rb") as f:
                files = {"image": (jpg_file.name, f)}
                params = {"key": self.imgbb_api_key}
                
                response = requests.post(url, files=files, params=params, timeout=60)
                response.raise_for_status()
            
            data = response.json()
            if data.get('success'):
                img_data = data.get('data', {})
                imgbb_url = img_data.get('url')
                
                # Store in memory
                self.image_links[jpg_file.name] = imgbb_url
                
                # Store hash mapping for duplicate detection
                self.file_hashes[file_hash] = {
                    'filename': jpg_file.name,
                    'imgbb_url': imgbb_url,
                    'id': img_data.get('id')
                }
                
                return True
            else:
                error = data.get('error', 'Unknown error')
                self.failed_uploads.append((jpg_file.name, error))
                return False
        
        except requests.exceptions.Timeout:
            self.failed_uploads.append((jpg_file.name, "Upload timeout"))
            return False
        except Exception as e:
            self.failed_uploads.append((jpg_file.name, str(e)))
            return False
    
    def save_mapping(self, output_file: str):
        """Save upload results with hash tracking"""
        # Combine new uploads with duplicates
        combined_links = {}
        
        # Add new uploads
        combined_links.update(self.image_links)
        
        # Add duplicates (they already have URLs from previous uploads)
        # This is handled in the file_hashes which we save
        
        mapping = {
            'timestamp': datetime.now().isoformat(),
            'total_files': sum([self.upload_count + self.duplicate_count + len(self.failed_uploads)]),
            'uploaded': self.upload_count,
            'duplicates_skipped': self.duplicate_count,
            'failed': len(self.failed_uploads),
            'images': combined_links,
            'file_hashes': self.file_hashes,
            'failed_details': [
                {'filename': f, 'reason': r}
                for f, r in self.failed_uploads[:100]
            ]
        }
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(mapping, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Mapping saved to: {output_file}")
    
    def print_summary(self):
        """Print final summary"""
        print("\n" + "="*60)
        print("UPLOAD SUMMARY WITH DUPLICATE DETECTION")
        print("="*60)
        print(f"\n📊 Statistics:")
        print(f"   New Uploads: {self.upload_count}")
        print(f"   Duplicates Skipped: {self.duplicate_count}")
        print(f"   Upload Failed: {len(self.failed_uploads)}")
        
        if self.duplicate_count > 0:
            print(f"\n💡 Duplicate Impact:")
            # Assume ~100KB per image
            duplicate_size = self.duplicate_count * 0.1  # MB
            free_tier_hours = duplicate_size / 25  # 25MB/hour
            paid_tier_hours = duplicate_size / 750  # ~750MB/hour estimate
            
            print(f"   Size Saved: ~{duplicate_size:.0f} MB")
            print(f"   Time Saved (Free): ~{free_tier_hours:.1f} hours")
            print(f"   Time Saved (Paid): ~{paid_tier_hours:.1f} minutes")
        
        if self.failed_uploads:
            print(f"\n❌ Failed Uploads ({len(self.failed_uploads)}):")
            for filename, reason in self.failed_uploads[:5]:
                print(f"   - {filename}: {reason[:50]}")
            if len(self.failed_uploads) > 5:
                print(f"   ... and {len(self.failed_uploads) - 5} more")
        
        print("\n" + "="*60)


def main():
    """Main execution"""
    media_dir = '/Users/sonquach/Downloads/instagram-museinrose102-2026-01-22-YQWU4Y1Q/media'
    json_dir = '/Users/sonquach/Downloads/instagram-museinrose102-2026-01-22-YQWU4Y1Q/your_instagram_activity/threads/parsed_data'
    
    # Try to get API key from environment variables (from .env file)
    api_key = os.getenv('IMGBB_API_KEY')
    
    # If not in environment, prompt user
    if not api_key:
        print("\n🔑 ImgBB API Key not found in .env file")
        print("   Enter your API key (or press Enter to skip upload):")
        api_key = input("   API Key: ").strip()
        
        if not api_key:
            print("\n⚠️  No API key provided. Skipping upload.")
            print("   To set it permanently, create a .env file with:")
            print("   IMGBB_API_KEY=your_api_key_here")
            api_key = None
    else:
        print(f"✅ Loaded API key from .env file")
    
    # Initialize converter
    converter = ImageConverterWithDedup(media_dir, api_key if api_key else None)
    
    # Step 1: Convert WebP to JPG
    converter.convert_webp_to_jpg(quality=85)
    
    # Step 2: Upload to ImgBB with duplicate detection
    if api_key:
        print("\n⏳ Starting uploads with duplicate detection...")
        converter.upload_to_imgbb(max_workers=3)
        
        # Save mapping with hash tracking
        mapping_file = Path(json_dir) / 'imgbb_links_mapping.json'
        converter.save_mapping(str(mapping_file))
    else:
        print("\n⏭️  Skipping upload (no API key)")
    
    # Print summary
    converter.print_summary()


if __name__ == '__main__':
    main()
