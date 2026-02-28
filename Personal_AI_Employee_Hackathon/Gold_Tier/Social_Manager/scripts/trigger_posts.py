#!/usr/bin/env python3
"""
Trigger Posts v2 - Sample Post Generator
Creates sample social media posts with YAML metadata for testing

Usage:
    python trigger_posts.py [linkedin|facebook|both]

Creates posts in Pending_Approval/ folder for human review
"""

import os
import sys
from datetime import datetime
from pathlib import Path
import random


class PostGenerator:
    """Generate sample social media posts"""
    
    def __init__(self, base_dir=None):
        """Initialize generator"""
        if base_dir is None:
            base_dir = Path(__file__).resolve().parent.parent
        
        self.base_dir = Path(base_dir)
        self.pending_dir = self.base_dir / "Pending_Approval"
        
        # Ensure directory exists
        self.pending_dir.mkdir(exist_ok=True)
        
        # Sample content templates
        self.templates = {
            'linkedin': [
                {
                    'title': 'AI Project Launch',
                    'content': """🚀 Excited to announce my latest AI project!

I've built a fully autonomous AI Employee system that:
✅ Auto-processes files and tasks
✅ Auto-posts to social media
✅ Auto-generates CEO briefings
✅ Works 24/7 without manual intervention

Built with Python, Playwright, and Claude AI.

#AI #Automation #Python #MachineLearning #Innovation"""
                },
                {
                    'title': 'Hackathon Submission',
                    'content': """🏆 Just submitted my project to Panaversity Hackathon 0!

My Personal AI Employee features:
• Fully autonomous operation
• Human-in-the-loop approval system
• Multi-platform social media posting
• Real-time CEO briefings
• Self-evolving capabilities

Wish me luck! 🤞

#Hackathon #AI #Panaversity #Coding #Tech"""
                },
                {
                    'title': 'Learning Journey',
                    'content': """📚 My AI learning journey has been incredible!

From zero to building autonomous AI agents in just weeks. Key learnings:

1. Start small, iterate fast
2. Human-in-the-loop is crucial
3. Testing is everything
4. Community support matters

What's your AI learning story?

#Learning #AI #GrowthMindset #Tech #Career"""
                }
            ],
            'facebook': [
                {
                    'title': 'Project Update',
                    'content': """Hey friends! 👋

Just wanted to share my latest project - an AI Employee that works autonomously!

It can:
✨ Post to social media automatically
✨ Generate reports and briefings
✨ Process files and tasks
✨ Learn and improve over time

Technology is amazing! 🤖

#AI #Technology #Innovation #Coding"""
                },
                {
                    'title': 'Achievement Unlocked',
                    'content': """🎉 Milestone achieved!

Completed my Personal AI Employee Hackathon project!

Features:
• Autonomous operation
• Smart decision making
• Social media integration
• Real-time monitoring

Hard work pays off! 💪

#Achievement #AI #Programming #Success"""
                }
            ]
        }
    
    def generate_post(self, platform='linkedin', custom_content=None):
        """Generate a single post"""
        timestamp = datetime.now()
        
        if custom_content:
            template = {
                'title': 'Custom Post',
                'content': custom_content
            }
        else:
            # Select random template
            templates = self.templates.get(platform, self.templates['linkedin'])
            template = random.choice(templates)
        
        # Create filename
        filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{platform}_post.md"
        filepath = self.pending_dir / filename
        
        # Create markdown content with YAML metadata
        markdown_content = f"""---
type: social_media_post
platform: {platform}
title: {template['title']}
generated: {timestamp.isoformat()}
status: pending_approval
---

# {template['title']}

**Platform**: {platform.title()}
**Generated**: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}
**Status**: Pending Human Approval

---

{template['content']}

---

## Instructions for Human Reviewer

1. Review the content above
2. If approved, move this file to `Approved/` folder
3. If rejected, delete or edit and save
4. AI will auto-post once approved!

**AI Social Media Manager v2**
"""
        
        # Save file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        print(f"[OK] Generated post: {filename}")
        print(f"     Location: {filepath}")
        print(f"     Platform: {platform}")
        print(f"     Status: Pending Approval")
        
        return filepath
    
    def generate_multiple(self, count=3, platform='linkedin'):
        """Generate multiple posts"""
        print(f"\nGenerating {count} {platform} posts...\n")
        
        files = []
        for i in range(count):
            filepath = self.generate_post(platform)
            files.append(filepath)
            print()
        
        print(f"[OK] Generated {len(files)} posts in Pending_Approval/")
        return files


def main():
    """Main entry point"""
    print("=" * 70)
    print("[POST] Trigger Posts v2 - Sample Post Generator")
    print("=" * 70)
    
    generator = PostGenerator()
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        platform = sys.argv[1].lower()
        if platform not in ['linkedin', 'facebook', 'both']:
            platform = 'linkedin'
    else:
        platform = 'linkedin'
    
    if platform == 'both':
        # Generate for both platforms
        print("\n[LINKEDIN] Generating LinkedIn posts...")
        generator.generate_multiple(count=2, platform='linkedin')
        
        print("\n[FACEBOOK] Generating Facebook posts...")
        generator.generate_multiple(count=2, platform='facebook')
    else:
        # Generate for single platform
        generator.generate_multiple(count=3, platform=platform)
    
    print("\n" + "=" * 70)
    print("[OK] Next Steps:")
    print("   1. Check Pending_Approval/ folder")
    print("   2. Review generated posts")
    print("   3. Move approved posts to Approved/ folder")
    print("   4. Orchestrator will auto-post!")
    print("=" * 70)


if __name__ == "__main__":
    main()
