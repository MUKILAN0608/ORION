import requests
import logging

# YOUR N8N CLOUD WEBHOOK
WEBHOOK_URL = "https://mukilz.app.n8n.cloud/webhook-test/research-trigger"
DEFAULT_TIMEOUT_SECONDS = 30

logger = logging.getLogger("orion.n8n")


def send_to_n8n(plan: str):
    """
    Send research plan to n8n workflow.
    Returns workflow response or error message.
    """

    payload = {"plan": plan}

    try:
        response = requests.post(
            WEBHOOK_URL,
            json=payload,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )

        response.raise_for_status()

        try:
            data = response.json()
            message = data.get("message") or data.get("status") or str(data)
        except ValueError:
            message = response.text

        logger.info(f"n8n Status: {response.status_code}")
        logger.info(f"n8n Response: {message}")

        if not message:
            return "n8n workflow completed with empty response"

        return str(message)

    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        error_msg = f"Error: n8n webhook returned HTTP {status}"
        logger.warning(error_msg)
        return error_msg

    except requests.exceptions.Timeout:
        error_msg = f"Error: n8n webhook request timed out ({DEFAULT_TIMEOUT_SECONDS}s)"
        logger.warning(error_msg)
        return error_msg

    except requests.exceptions.ConnectionError:
        error_msg = f"Error: Could not connect to n8n webhook at {WEBHOOK_URL}"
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