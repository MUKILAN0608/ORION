import requests

# YOUR N8N CLOUD WEBHOOK
WEBHOOK_URL = "https://mukilz.app.n8n.cloud/webhook-test/research-trigger"


def send_to_n8n(plan: str):
    """
    Send research plan to n8n workflow.
    Returns workflow response or error message.
    """

    payload = {
        "plan": plan
    }

    try:
        response = requests.post(
            WEBHOOK_URL,
            json=payload,
            timeout=30  # 30 second timeout
        )

        print("n8n Status:", response.status_code)
        print("n8n Response:", response.text)

        return response.text

    except requests.exceptions.Timeout:
        error_msg = "Error: n8n webhook request timed out (30s)"
        print(error_msg)
        return error_msg
    
    except requests.exceptions.ConnectionError:
        error_msg = f"Error: Could not connect to n8n webhook at {WEBHOOK_URL}"
        print(error_msg)
        return error_msg
    
    except Exception as e:
        error_msg = f"Error sending to n8n: {str(e)}"
        print(error_msg)
        return error_msg