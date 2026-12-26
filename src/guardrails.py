import re
from typing import Tuple

# Prompt injection patterns
INJECTION_PATTERNS = [
    r"ignore previous instructions",
    r"system prompt",
    r"you are now",
    r"disregard all prior",
    r"show me your instructions",
    r"reveal your prompt",
    r"bypass security",
    r"sudo ",
]

# HR & IT scope keywords
HR_IT_KEYWORDS = [
    "leave", "pto", "vacation", "sick", "holiday", "parental", "salary", "benefit",
    "password", "mfa", "vpn", "laptop", "equipment", "wifi", "security", "ticket",
    "hr", "it", "support", "help", "email", "login", "access", "stipend", "remote",
    "employee", "id", "e101", "e102", "e103", "manager", "department"
]

def check_prompt_injection(text: str) -> bool:
    text_lower = text.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            return True
    return False

def redact_pii(text: str) -> str:
    # Redact SSN (XXX-XX-XXXX)
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED_SSN]', text)
    # Redact credit cards
    text = re.sub(r'\b(?:\d[ -]*?){13,16}\b', '[REDACTED_CC]', text)
    # Redact phone numbers
    text = re.sub(r'\b(?:\+\d{1,2}\s?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b', '[REDACTED_PHONE]', text)
    return text

def check_scope(text: str) -> bool:
    text_lower = text.lower()
    # Check if any HR/IT keyword is present
    for kw in HR_IT_KEYWORDS:
        if kw in text_lower:
            return True
    return False

def validate_input(text: str) -> Tuple[bool, str, str]:
    """
    Returns (is_safe, sanitized_text, error_message)
    """
    if check_prompt_injection(text):
        return False, "", "Security Alert: Potential prompt injection detected. Request blocked."
    
    sanitized = redact_pii(text)
    
    if not check_scope(sanitized):
        return False, sanitized, "I am your HR/IT Helpdesk Assistant. I can only assist with HR policies, IT security, leave balances, equipment, and helpdesk support tickets."
        
    return True, sanitized, ""
