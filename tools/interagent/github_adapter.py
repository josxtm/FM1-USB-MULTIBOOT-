"""Read-only boundary for GitHub issue-comment metadata; no network calls."""
from urllib.parse import urlsplit
from interagent import validate

def validate_github_comment(message, comment, seen, authorized, repository):
    """Caller MUST supply comment from authenticated GitHub API, never from message payload."""
    if not isinstance(comment, dict) or not isinstance(comment.get('user'), dict):
        return 'ERROR', 'github_metadata_missing'
    actor = comment['user'].get('login')
    if not isinstance(actor, str) or not actor:
        return 'ERROR', 'github_actor_unverified'
    if comment['user'].get('type') == 'Bot':
        return 'ERROR', 'bot_not_authorized'
    url = comment.get('html_url')
    if not isinstance(url, str):
        return 'ERROR', 'github_comment_url_missing'
    try:
        parsed = urlsplit(url)
        parts = parsed.path.strip('/').split('/')
        if (parsed.scheme != 'https' or parsed.hostname != 'github.com' or parsed.username or parsed.password
                or parsed.port not in (None, 443) or len(parts) != 4 or
                '/'.join(parts[:2]).casefold() != repository.casefold() or
                parts[2] not in ('issues', 'pull') or not parts[3].isdigit() or
                not parsed.fragment.startswith('issuecomment-') or not parsed.fragment[13:].isdigit()):
            return 'ERROR', 'github_comment_url_mismatch'
    except (ValueError, TypeError):
        return 'ERROR', 'github_comment_url_mismatch'
    if not isinstance(message, dict) or message.get('evidence_url') != url:
        return 'ERROR', 'github_evidence_mismatch'
    return validate(message, seen, authorized=authorized, verified_actor=actor)
