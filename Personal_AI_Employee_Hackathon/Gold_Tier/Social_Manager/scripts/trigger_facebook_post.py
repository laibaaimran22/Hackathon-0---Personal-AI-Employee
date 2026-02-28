#!/usr/bin/env python3
"""
Trigger Facebook Post - Auto Post AI
Generates sample Facebook post and saves to Pending_Approval/
"""

from datetime import datetime
from pathlib import Path
import random


def generate_facebook_post():
    """Generate sample Facebook post"""
    
    templates = [
        {
            'title': 'Project Update',
            'content': """Hey friends! 👋

Just launched my AI Employee project!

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

Completed my Personal AI Employee Hackathon!

Features:
• Autonomous operation
• Smart decision making
• Social media integration
• Real-time monitoring

Hard work pays off! 💪

#Achievement #AI #Programming #Success"""
        }
    ]
    
    template = random.choice(templates)
    timestamp = datetime.now()
    
    # Create markdown with YAML metadata
    markdown = f"""---
type: social_media_post
platform: facebook
title: {template['title']}
generated: {timestamp.isoformat()}
status: pending_approval
---

# {template['title']}

**Platform**: Facebook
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
    """Generate and save Facebook post"""
    print("=" * 70)
    print("📝 Trigger Facebook Post - Auto Post AI")
    print("=" * 70)
    
    # Generate post
    markdown = generate_facebook_post()
    
    # Save to Pending_Approval/
    pending_dir = Path(__file__).resolve().parent.parent / "Pending_Approval"
    pending_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{timestamp}_facebook_post.md"
    filepath = pending_dir / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(markdown)
    
    print(f"\n[OK] Generated Facebook post: {filename}")
    print(f"     Location: {filepath}")
    print(f"     Status: Pending Approval")
    print("\n[INFO] Next steps:")
    print("   1. Review post in Pending_Approval/")
    print("   2. Move to Approved/ to approve")
    print("   3. AI will auto-post!")
    print("=" * 70)


if __name__ == "__main__":
    main()
