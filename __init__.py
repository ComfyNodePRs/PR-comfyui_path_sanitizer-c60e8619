from .path_sanitizer import PathSanitizer

NODE_CLASS_MAPPINGS = {
    "PathSanitizer": PathSanitizer,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PathSanitizer": "Path Sanitizer",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
