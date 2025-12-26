import re
import unicodedata


class PathSanitizer:
    """
    A ComfyUI node that sanitizes strings for use as filesystem paths.
    Removes or replaces characters that are invalid in file/directory names.
    """

    CATEGORY = "utils/string"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "input_string": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "The string to sanitize for filesystem use"
                }),
            },
            "optional": {
                "replacement_char": ("STRING", {
                    "default": "_",
                    "multiline": False,
                    "tooltip": "Character to replace invalid characters with"
                }),
                "max_length": ("INT", {
                    "default": 255,
                    "min": 1,
                    "max": 255,
                    "step": 1,
                    "tooltip": "Maximum length of the sanitized path component"
                }),
                "lowercase": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Convert the result to lowercase"
                }),
                "strip_spaces": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Remove all spaces from the result"
                }),
                "collapse_replacement": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "Collapse consecutive replacement characters into one"
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("sanitized_path",)
    FUNCTION = "sanitize"

    # Characters that are invalid in Windows filenames
    # These are also problematic on most other systems
    INVALID_CHARS = r'[<>:"/\\|?*\x00-\x1f]'
    
    # Reserved Windows filenames
    RESERVED_NAMES = {
        "CON", "PRN", "AUX", "NUL",
        "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
        "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9"
    }

    def sanitize(
        self,
        input_string: str,
        replacement_char: str = "_",
        max_length: int = 255,
        lowercase: bool = False,
        strip_spaces: bool = False,
        collapse_replacement: bool = True
    ) -> tuple[str]:
        """
        Sanitize a string for use as a filesystem path component.
        
        Args:
            input_string: The string to sanitize
            replacement_char: Character to replace invalid chars with
            max_length: Maximum length of output string
            lowercase: Whether to convert to lowercase
            strip_spaces: Whether to remove all spaces
            collapse_replacement: Whether to collapse consecutive replacement chars
            
        Returns:
            A tuple containing the sanitized string
        """
        if not input_string:
            return ("",)
        
        # Normalize unicode characters
        result = unicodedata.normalize("NFKC", input_string)
        
        # Ensure replacement char is safe (use only first char, default to underscore if invalid)
        if not replacement_char or re.match(self.INVALID_CHARS, replacement_char[0]):
            replacement_char = "_"
        else:
            replacement_char = replacement_char[0]
        
        # Replace invalid characters
        result = re.sub(self.INVALID_CHARS, replacement_char, result)
        
        # Handle spaces
        if strip_spaces:
            result = result.replace(" ", "")
        
        # Collapse consecutive replacement characters if enabled
        if collapse_replacement and replacement_char:
            pattern = re.escape(replacement_char) + "+"
            result = re.sub(pattern, replacement_char, result)
        
        # Convert to lowercase if requested
        if lowercase:
            result = result.lower()
        
        # Strip leading/trailing whitespace and replacement characters
        result = result.strip()
        result = result.strip(replacement_char)
        
        # Handle reserved Windows filenames
        name_upper = result.upper()
        base_name = name_upper.split(".")[0] if "." in name_upper else name_upper
        if base_name in self.RESERVED_NAMES:
            result = replacement_char + result
        
        # Ensure the path doesn't end with a period or space (Windows restriction)
        result = result.rstrip(". ")
        
        # Truncate to max length while trying to preserve file extension
        if len(result) > max_length:
            if "." in result:
                name, ext = result.rsplit(".", 1)
                ext = "." + ext
                if len(ext) < max_length:
                    name = name[:max_length - len(ext)]
                    result = name + ext
                else:
                    result = result[:max_length]
            else:
                result = result[:max_length]
        
        # Final cleanup - remove trailing periods/spaces after truncation
        result = result.rstrip(". ")
        
        # If result is empty after all processing, return a default
        if not result:
            result = "unnamed"
        
        return (result,)
