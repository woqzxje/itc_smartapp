from django.core.exceptions import ValidationError


def validate_max_size(file_obj):
    max_bytes = 2 * 1024 * 1024
    if file_obj.size > max_bytes:
        raise ValidationError("Ảnh tối đa 2 MB")

