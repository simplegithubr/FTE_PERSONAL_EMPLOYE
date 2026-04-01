"""
Skills Package
Modular AI Employee Skills System
"""
try:
    from skills.base_skill import BaseSkill
    from skills.registry import SkillRegistry
    from skills.image_generation_skill import ImageGenerationSkill
    from skills.social_post_skill import SocialPostSkill
    from skills.invoice_skill import InvoiceSkill
    from skills.reply_skill import ReplySkill
    from skills.summary_skill import SummarySkill
    from skills.audit_skill import AuditSkill
    from skills.ceo_briefing_skill import CEOBriefingSkill
    from skills.classification_skill import ClassificationSkill
    from skills.gmail_watcher_skill import GmailWatcherSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill
    from registry import SkillRegistry
    from image_generation_skill import ImageGenerationSkill
    from social_post_skill import SocialPostSkill
    from invoice_skill import InvoiceSkill
    from reply_skill import ReplySkill
    from summary_skill import SummarySkill
    from audit_skill import AuditSkill
    from ceo_briefing_skill import CEOBriefingSkill
    from classification_skill import ClassificationSkill
    from gmail_watcher_skill import GmailWatcherSkill

__version__ = "1.0.0"
__all__ = [
    'BaseSkill',
    'SkillRegistry',
    'ImageGenerationSkill',
    'SocialPostSkill',
    'InvoiceSkill',
    'ReplySkill',
    'SummarySkill',
    'AuditSkill',
    'CEOBriefingSkill',
    'ClassificationSkill',
    'GmailWatcherSkill'
]
