"""Email message builder utilities."""

from typing import Any, Iterable, Optional, Tuple

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


def render_email(
    template: Optional[str],
    context: Optional[dict]
) -> Tuple[Optional[str], Optional[str]]:
    """Renders email content from Django templates.

    Attempts to render both a text version (by replacing '.html' with '.txt')
    and an HTML version of the provided template.

    Args:
        template (str, optional): The base path of the template (e.g., 
            'emails/welcome.html'). If None, returns (None, None).
        context (dict, optional): A dictionary of variables to render 
            within the templates.

    Returns:
        Tuple[Optional[str], Optional[str]]: A tuple containing 
            (text_body, html_body). If a text template is not found,
            text_body will be None.
    """
    if not template:
        return None, None

    context = context or {}

    html_body = render_to_string(template, context)

    text_template = template.replace(".html", ".txt")

    try:
        text_body = render_to_string(text_template, context)
    except Exception:
        text_body = None

    return text_body, html_body


def build_email_message(
    subject: str,
    to: Iterable[str],
    body: Optional[str] = None,
    html: Optional[str] = None,
    template: Optional[str] = None,
    context: Optional[dict] = None,
    from_email: Optional[str] = None,
    cc: Optional[Iterable[str]] = None,
    bcc: Optional[Iterable[str]] = None,
    reply_to: Optional[Iterable[str]] = None,
    attachments: Optional[Iterable[Any]] = None,
    connection: Any = None,
) -> EmailMultiAlternatives:
    """Builds a Django EmailMultiAlternatives object.

    Constructs an email message with optional HTML alternatives and 
    attachments. If a template is provided, it automatically renders the
    content using :func:`render_email`.

    Args:
        subject (str): The subject line of the email.
        to (Iterable[str]): An iterable of recipient email addresses.
        body (str, optional): Plain text content. Overridden by template output.
        html (str, optional): HTML content. Overridden by template output.
        template (str, optional): Path to the template.
        context (dict, optional): Context data for template rendering.
        from_email (str, optional): Sender's email address.
        cc (Iterable[str], optional): List of CC recipients.
        bcc (Iterable[str], optional): List of BCC recipients.
        reply_to (Iterable[str], optional): List of reply-to addresses.
        attachments (Iterable[Any], optional): List of attachments. Items 
            can be strings (file paths) or tuples for `email.attach`.
        connection (Any, optional): A specific Django email connection instance.

    Returns:
        EmailMultiAlternatives: An initialized email message ready to be sent.
    """
    if template:
        text_body, html_body = render_email(template, context)
        body = body or text_body
        html = html or html_body

    email = EmailMultiAlternatives(
        subject=subject,
        body=body or "",
        from_email=from_email,
        to=list(to),
        cc=list(cc) if cc else None,
        bcc=list(bcc) if bcc else None,
        reply_to=list(reply_to) if reply_to else None,
        connection=connection,
    )

    if html:
        email.attach_alternative(html, "text/html")

    if attachments:
        for item in attachments:
            if isinstance(item, str):
                email.attach_file(item)
            else:
                email.attach(*item)

    return email
