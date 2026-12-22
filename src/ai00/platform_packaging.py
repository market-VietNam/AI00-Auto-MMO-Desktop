"""Offline metadata checks against explicit local policy, never publication authority."""

def validate(metadata, policy):
    errors = []
    def positive(value):
        return type(value) is int and value > 0
    if not isinstance(policy, dict) or not all(positive(policy.get(k)) for k in ('width', 'height', 'max_duration_ms', 'max_title_chars')):
        errors.append('invalid_policy')
    elif not isinstance(metadata, dict):
        errors.append('invalid_metadata')
    else:
        for key in ('width', 'height'):
            if not positive(metadata.get(key)) or metadata[key] != policy[key]:
                errors.append(key)
        duration = metadata.get('duration_ms')
        if not positive(duration) or duration > policy['max_duration_ms']:
            errors.append('duration_ms')
        title = metadata.get('title')
        if not isinstance(title, str) or not title.strip() or len(title) > policy['max_title_chars'] or any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in title):
            errors.append('title')
        disclosure = metadata.get('disclosure')
        if not isinstance(disclosure, str) or not disclosure.strip() or any(ord(c) < 32 and c != "\n" or 127 <= ord(c) <= 159 for c in disclosure.replace("\r\n", "\n")):
            errors.append('disclosure')
    return {'metadata_valid': not errors, 'errors': errors, 'status': 'pending_human', 'publish_allowed': False, 'external_action_allowed': False}
