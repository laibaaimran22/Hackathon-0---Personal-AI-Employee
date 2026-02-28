#!/usr/bin/env python3
"""
Trigger LinkedIn Post - Auto Post AI
Generates sample LinkedIn post and saves to Pending_Approval/
"""

from datetime import datetime
from pathlib import Path
import random


def generate_linkedin_post():
    """Generate sample LinkedIn post"""
    
    templates = [
        {
            'title': 'AI Project Launch',
            'content': """🚀 Excited to announce my Personal AI Employee project!

This autonomous AI system can:
✅ Auto-process files and emails
✅ Auto-post to social media
✅ Auto-generate CEO briefings
✅ Audit bank transactions via Odoo

Built with Python, Playwright, and Claude AI.

#AI #Automation #Python #MachineLearning #Innovation"""
        },
        {
            'title': 'Hackathon Submission',
            'content': """🏆 Just submitted to Panaversity Hackathon 0!

My Personal AI Employee features:
• Fully autonomous operation
• Human-in-the-loop approval
• Multi-platform social posting
• Real-time CEO briefings
• Self-evolving capabilities

Built in record time! 🚀

#Hackathon #AI #Panaversity #Coding"""
        },
        {
            'title': 'Learning Journey',
            'content': """📚 My AI learning journey has been amazing!

From zero to building autonomous AI agents in weeks.

Key learnings:
1. Start small, iterate fast
2. Human-in-the-loop is crucial
3. Testing is everything
4. Community matters

What's your AI story?

#Learning #AI #GrowthMindset #Tech"""
        }
    ]
    
    template = random.choice(templates)
    timestamp = datetime.now()
    
    # Create markdown with YAML metadata
    markdown = f"""---
type: social_media_post
platform: linkedin
title: {template['title']}
generated: {timestamp.isoformat()}
status: pending_approval
---

# {template['title']}

**Platform**: LinkedIn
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
    
    return markdown


def main():
    """Generate and save LinkedIn post"""
    print("=" * 70)
    print("[POST] Trigger LinkedIn Post - Auto Post AI")
    print("=" * 70)
    
    # Generate post
    markdown = generate_linkedin_post()
    
    # Save to Pending_Approval/
    pending_dir = Path(__file__).resolve().parent.parent / "Pending_Approval"
    pending_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{timestamp}_linkedin_post.md"
    filepath = pending_dir / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(markdown)
    
    print(f"\n[OK] Generated LinkedIn post: {filename}")
    print(f"     Location: {filepath}")
    print(f"     Status: Pending Approval")
    print("\n[INFO] Next steps:")
    print("   1. Review post in Pending_Approval/")
    print("   2. Move to Approved/ to approve")
    print("   3. AI will auto-post!")
    print("=" * 70)


if __name__ == "__main__":
    main()
