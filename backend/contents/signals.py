import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from django.utils import timezone
from .models import Material

def run_indexing(material_id: int):
    """Background thread logic for indexing course material."""
    # We must re-fetch the material since we are in a new thread
    from .models import Material
    try:
        material = Material.objects.get(id=material_id)
    except Material.DoesNotExist:
        return

    # Set status to indexing
    material.indexing_status = Material.STATUS_INDEXING
    material.save(update_fields=['indexing_status'])

    try:
        from AI.RAG.build_index import build_course_index
        # Get absolute path for the PDF
        file_path = material.file.path
        
        # Trigger the AI module
        result = build_course_index(
            document_path=file_path, 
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
            
    except Exception as e:
        material.indexing_status = Material.STATUS_FAILED
        material.indexing_error = str(e)
        
    material.save(update_fields=['indexing_status', 'indexing_error', 'indexed_at'])

@receiver(post_save, sender=Material)
def auto_index_material(sender, instance, created, **kwargs):
    """Trigger background indexing when a new Material is uploaded."""
    import sys
    is_testing = 'test' in sys.argv or 'pytest' in sys.modules

    # Only auto-index if this is a newly created material
    # and the file actually exists
    if created and instance.file:
        if is_testing:
            # Skip spawning thread during tests to avoid DB connection leaks
            pass
        else:
            transaction.on_commit(
                lambda: threading.Thread(
                    target=run_indexing,
                    args=(instance.id,),
                    daemon=True,
                ).start()
            )
