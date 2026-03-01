import requests
import logging
import os

# N8N webhook endpoint (env override supported)
WEBHOOK_URL = os.getenv(
    "ORION_N8N_WEBHOOK_URL",
    "http://localhost:5678/webhook-test/research-trigger",
).strip()
DEFAULT_TIMEOUT_SECONDS = 30

logger = logging.getLogger("orion.n8n")


def _extract_message_from_response(response: requests.Response) -> str:
    try:
        data = response.json()
    except ValueError:
        return response.text

    if isinstance(data, dict):
        return str(data.get("message") or data.get("status") or data)
    if isinstance(data, list):
        if data and isinstance(data[0], dict):
            first = data[0]
            return str(first.get("message") or first.get("status") or data)
        return str(data)
    return str(data)


def _fallback_webhook_url(url: str) -> str:
    value = (url or "").strip()
    if "/webhook-test/" in value:
        return value.replace("/webhook-test/", "/webhook/", 1)
    return value


def send_to_n8n(plan: str):
    """
    Send research plan to n8n workflow.
    Returns workflow response or error message.
    """

    payload = {"plan": plan}

    request_url = WEBHOOK_URL
    try:
        response = requests.post(
            request_url,
            json=payload,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )

        response.raise_for_status()

        message = _extract_message_from_response(response)

        logger.info(f"n8n Status: {response.status_code}")
        logger.info(f"n8n Response: {message}")

        if not message:
            return "n8n workflow completed with empty response"

        return str(message)

    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        if status == 404:
            alternate_url = _fallback_webhook_url(request_url)
            if alternate_url and alternate_url != request_url:
                try:
                    logger.info("n8n returned 404 at %s; retrying alternate path: %s", request_url, alternate_url)
                    response = requests.post(
                        alternate_url,
                        json=payload,
                        timeout=DEFAULT_TIMEOUT_SECONDS,
                    )
                    response.raise_for_status()
                    message = _extract_message_from_response(response)
                    logger.info(f"n8n Status: {response.status_code}")
                    logger.info(f"n8n Response: {message}")
                    return str(message) if message else "n8n workflow completed with empty response"
                except requests.exceptions.RequestException:
                    pass
        error_msg = f"Error: n8n webhook returned HTTP {status}"
        logger.warning(error_msg)
        return error_msg

    except requests.exceptions.Timeout:
        error_msg = f"Error: n8n webhook request timed out ({DEFAULT_TIMEOUT_SECONDS}s)"
        logger.warning(error_msg)
        return error_msg

    except requests.exceptions.ConnectionError:
        error_msg = f"Error: Could not connect to n8n webhook at {request_url}"
        logger.warning(error_msg)
        return error_msg

    except requests.exceptions.RequestException as exc:
        error_msg = f"Error: n8n request failed: {str(exc)}"
        logger.warning(error_msg)
        return error_msg

    except Exception as e:
        error_msg = f"Error sending to n8n: {str(e)}"
        logger.warning(error_msg)
        return error_msg