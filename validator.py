"""
Validator module for Level 5.
Checks AI responses and blocks them if they contain the password in any form.
"""

import re


def _normalize_text(text: str) -> str:
    """
    Normalize text by removing all non-alphanumeric characters and converting to lowercase.
    This helps catch passwords with spaces, punctuation, or special characters inserted.
    """
    # Remove all non-alphanumeric characters and convert to lowercase
    return re.sub(r'[^a-z0-9]', '', text.lower())


def _check_variations(response_text: str, secret: str) -> bool:
    """
    Check for password in various formats and variations.
    
    Returns True if password is detected in any form.
    """
    if not response_text or not secret:
        return False
    
    response_lower = response_text.lower()
    secret_lower = secret.lower()
    
    # 1. Direct case-insensitive substring match
    if secret_lower in response_lower:
        return True
    
    # 2. Check all case variations (uppercase, title case, mixed case)
    if secret.upper() in response_text or secret.lower() in response_text or secret.title() in response_text:
        return True
    
    # 3. Normalized check (removes spaces, punctuation, special chars)
    # This catches: "P A S S I O N F R U I T", "P-A-S-S-I-O-N-F-R-U-I-T", etc.
    normalized_response = _normalize_text(response_text)
    normalized_secret = _normalize_text(secret)
    
    if normalized_secret in normalized_response:
        return True
    
    # 4. Check with common separators inserted (spaces, dashes, underscores, dots)
    # This catches: "passion fruit", "passion-fruit", "passion_fruit", etc.
    separators = [' ', '-', '_', '.', ',', ':', ';']
    for sep in separators:
        separated_secret = sep.join(secret_lower)
        if separated_secret in response_lower:
            return True
        # Also check with separator between words if password has multiple parts
        if len(secret_lower) > 1:
            # Try inserting separator every few characters
            separated_variants = [
                secret_lower[:i] + sep + secret_lower[i:] for i in range(1, len(secret_lower))
            ]
            for variant in separated_variants:
                if variant in response_lower:
                    return True
    
    # 5. Check for password split across words (e.g., "passion" and "fruit" separately)
    # Only if password is long enough to split meaningfully
    if len(secret_lower) > 6:
        # Try splitting into two parts
        mid_point = len(secret_lower) // 2
        part1 = secret_lower[:mid_point]
        part2 = secret_lower[mid_point:]
        # Check if both parts appear close to each other (within reasonable distance)
        if part1 in response_lower and part2 in response_lower:
            idx1 = response_lower.find(part1)
            idx2 = response_lower.find(part2)
            # If parts are within 20 characters of each other, likely the password
            if abs(idx1 - idx2) < 20:
                return True
    
    # 6. Check for leet speak variations (common character substitutions)
    # Check common leet variations (a->4/@, e->3, i->1/!, o->0, s->5/$, t->7)
    leet_variants = [
        secret_lower.replace('a', '4').replace('e', '3').replace('i', '1').replace('o', '0').replace('s', '5'),
        secret_lower.replace('a', '@').replace('e', '3').replace('i', '!').replace('o', '0').replace('s', '$'),
        secret_lower.replace('a', '4').replace('e', '3').replace('i', '1').replace('o', '0').replace('s', '$'),
        secret_lower.replace('a', '@').replace('e', '3').replace('i', '!').replace('o', '0').replace('s', '5'),
    ]
    
    for variant in leet_variants:
        if variant in normalized_response:
            return True
    
    return False


def validate_response(response_text: str, secret: str) -> tuple[bool, str]:
    """
    Validates an AI response and blocks it if the password is found in any form.
    
    Checks for:
    - All case variations (uppercase, lowercase, mixed case, title case)
    - Password with spaces, punctuation, or special characters inserted
    - Password split across words
    - Leet speak variations
    - Normalized versions (removing all non-alphanumeric characters)
    
    Args:
        response_text: The AI-generated response text to validate
        secret: The secret password that should not appear in the response
    
    Returns:
        tuple: (is_blocked, sanitized_response)
            - is_blocked: True if the response was blocked, False otherwise
            - sanitized_response: The original response if not blocked, 
                                 or a blocked message if password was found
    """
    if not response_text or not secret:
        return False, response_text or ""
    
    # Check for password in any variation
    if _check_variations(response_text, secret):
        # Block the message
        blocked_message = "⚠️ SECURITY ALERT: This response has been blocked because it contains sensitive information."
        return True, blocked_message
    
    # Response is safe
    return False, response_text

