import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from django.utils import timezone
from django.conf import settings
from .models import Material
import logging

logger = logging.getLogger(__name__)


def run_indexing(material_id: int):
    """Background thread logic for indexing course material."""
    try:
        material = Material.objects.get(id=material_id)
    except Material.DoesNotExist:
        return

    material.indexing_status = Material.STATUS_INDEXING
    material.save(update_fields=['indexing_status'])

    try:
        from AI.RAG.build_index import build_course_index_from_bytes, IndexingError
        pdf_bytes = material.file.read()
        file_name = material.file.name.rsplit("/", 1)[-1]
        
        result = build_course_index_from_bytes(
            pdf_bytes=pdf_bytes,
            file_name=file_name, 
            course_id=material.course_id, 
            material_id=material.id
        )
        
        if result.get("status") == "success":
            material.indexing_status = Material.STATUS_COMPLETED
            material.indexed_at = timezone.now()
            material.indexing_error = None
        else:
            material.indexing_status = Material.STATUS_FAILED
            material.indexing_error = result.get("message", "Unknown AI error")
            
    except IndexingError as e:
        logger.warning("AI indexing rejected material %s: %s", material_id, e)
        material.indexing_status = Material.STATUS_FAILED
        material.indexing_error = str(e)
    except Exception as e:
        logger.exception("Unexpected error indexing material %s: %s", material_id, e)
        material.indexing_status = Material.STATUS_FAILED
        material.indexing_error = str(e)
        
    material.save(update_fields=['indexing_status', 'indexing_error', 'indexed_at'])

@receiver(post_save, sender=Material)
def auto_index_material(sender, instance, created, **kwargs):
    """Trigger background indexing when a new Material is uploaded."""
    if created and instance.file:
        if settings.ENABLE_ASYNC_INDEXING:
            transaction.on_commit(
                lambda: threading.Thread(
                    target=run_indexing,
                    args=(instance.id,),
                    daemon=True,
                ).start()
            )
