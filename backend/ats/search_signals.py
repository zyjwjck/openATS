"""简历 / 岗位保存时同步维护统一搜索索引。"""
from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver

from ats.models import Jd, Resume

_INDEX_ACTIONS = {'post_add', 'post_remove', 'post_clear'}


def _index_resume(instance, **kwargs):
    from agent.search_index_service import index_document
    index_document('resume', instance)


def _index_jd(instance, **kwargs):
    from agent.search_index_service import index_document
    index_document('jd', instance)


@receiver(post_save, sender=Resume)
def resume_saved(sender, instance, **kwargs):
    _index_resume(instance)


@receiver(m2m_changed, sender=Resume.labels.through)
def resume_labels_changed(sender, instance, action, **kwargs):
    if action in _INDEX_ACTIONS:
        _index_resume(instance)


@receiver(post_delete, sender=Resume)
def resume_deleted(sender, instance, **kwargs):
    from agent.search_index_service import remove_document
    remove_document('resume', instance.pk)


@receiver(post_save, sender=Jd)
def jd_saved(sender, instance, **kwargs):
    _index_jd(instance)


@receiver(m2m_changed, sender=Jd.labels.through)
def jd_labels_changed(sender, instance, action, **kwargs):
    if action in _INDEX_ACTIONS:
        _index_jd(instance)


@receiver(m2m_changed, sender=Jd.recruit_types.through)
def jd_recruit_types_changed(sender, instance, action, **kwargs):
    if action in _INDEX_ACTIONS:
        _index_jd(instance)


@receiver(post_delete, sender=Jd)
def jd_deleted(sender, instance, **kwargs):
    from agent.search_index_service import remove_document
    remove_document('jd', instance.pk)
