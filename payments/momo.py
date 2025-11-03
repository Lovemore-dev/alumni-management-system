import base64
import json
import uuid
import requests
from django.conf import settings

class MoMoService:
    # Environment
    environment_mode = getattr(settings, "MOMO_ENVIRONMENT", "sandbox")
    accurl = getattr(settings, "MOMO_BASE_URL", "https://sandbox.momodeveloper.mtn.com")

    # Keys
    collections_subkey = settings.MOMO_COLLECTIONS_SUB_KEY
    disbursements_subkey = settings.MOMO_DISBURSEMENTS_SUB_KEY

    # API user/keys (from .env if present)
    collections_apiuser = getattr(settings, "MOMO_API_USER", None)
    collections_apikey = getattr(settings, "MOMO_API_KEY", None)

    # Build Basic auth if we have both values
    basic_authorisation_collections = (
        f"Basic {base64.b64encode(f'{collections_apiuser}:{collections_apikey}'.encode()).decode()}"
        if collections_apiuser and collections_apikey else None
    )

    @classmethod
    def setup_collections(cls):
        """
        Create a new API user + API key (sandbox), then print them for .env.
        Run once, then copy values to .env as MOMO_API_USER and MOMO_API_KEY.
        """
        # 1) Create API user
        cls.collections_apiuser = str(uuid.uuid4())
        url = f"{cls.accurl}/v1_0/apiuser"
        headers = {
            "X-Reference-Id": cls.collections_apiuser,
            "Content-Type": "application/json",
            "Ocp-Apim-Subscription-Key": cls.collections_subkey,
        }
        payload = {"providerCallbackHost": "localhost"}
        r = requests.post(url, headers=headers, json=payload)
        print("Create user:", r.status_code, r.text)
        r.raise_for_status()

        # 2) Create API key (no X-Target-Environment here)
        url = f"{cls.accurl}/v1_0/apiuser/{cls.collections_apiuser}/apikey"
        headers = {
            "Ocp-Apim-Subscription-Key": cls.collections_subkey,
            "Content-Type": "application/json",
        }
        r = requests.post(url, headers=headers)
        print("Create key:", r.status_code, r.text)
        data = r.json()
        if "apiKey" not in data:
            raise Exception(f"Failed to get API key: {data}")
        cls.collections_apikey = data["apiKey"]

        # 3) Prepare Basic auth for token calls
        cls.basic_authorisation_collections = (
            f"Basic {base64.b64encode(f'{cls.collections_apiuser}:{cls.collections_apikey}'.encode()).decode()}"
        )

        print("\nSave these in your .env:")
        print(f"MOMO_API_USER={cls.collections_apiuser}")
        print(f"MOMO_API_KEY={cls.collections_apikey}")

    @classmethod
    def momotoken(cls):
        if not cls.basic_authorisation_collections:
            return {"error": "auth_missing", "message": "No Basic Auth set. Configure MOMO_API_USER & MOMO_API_KEY."}
            # raise Exception("No Basic Auth set. Run setup_collections() or set MOMO_API_USER & MOMO_API_KEY in .env")

        url = f"{cls.accurl}/collection/token/"
        headers = {
            "Ocp-Apim-Subscription-Key": cls.collections_subkey,
            "Authorization": cls.basic_authorisation_collections,
            "Content-Type": "application/x-www-form-urlencoded",
        }
        data = {"grant_type": "client_credentials"}

        try:
            r = requests.post(url, headers=headers, data=data, timeout=10)
            r.raise_for_status()
            return r.json()
        except (requests.ConnectTimeout, requests.ReadTimeout):
            return {"error": "timeout", "message": "Unable to reach MTN MoMo sandbox"}
        except requests.RequestException as e:
            return {"error": "request_failed", "message": str(e)}
        except ValueError:
            return {"error": "invalid_json", "message": getattr(r, "text")}
    
    @classmethod
    def request_payment(cls, amount, currency, txt_ref, phone_number, message):
        token_data = cls.momotoken()
        if "error" in token_data:
            return {"status": "failed", "reason": token_data["message"]}
        
        uuidgen = str(uuid.uuid4())
        url = f"{cls.accurl}/collection/v1_0/requesttopay"
        payload = {
            "amount": str(amount),
            "currency": currency,
            "externalId": txt_ref,
            "payer": {"partyIdType": "MSISDN", "partyId": phone_number},
            "payerMessage": message,
            "payeeNote": message,
        }
        headers = {
            "X-Reference-Id": uuidgen,
            "X-Target-Environment": cls.environment_mode,
            "Ocp-Apim-Subscription-Key": cls.collections_subkey,
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token_data['access_token']}"
            
            }
        
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=10)
            resp_data = r.json() if r.headers.get("Content-Type") == "application/json" else {"raw": r.text}
            return {"status": r.status_code, "ref": uuidgen, "response": resp_data}
        except (requests.ConnectTimeout, requests.ReadTimeout):
            return {"status": "failed", "reason": "Payment request timed out"}
        except requests.RequestException as e:
            return {"status": "failed", "reason": str(e)}
    
    @classmethod
    def verify_payment(cls, txn_ref, presentation_mode=False):
        token_data = cls.momotoken()
        if "error" in token_data:
            return {"status": "failed", "reason": token_data["message"]}

        url = f"{cls.accurl}/collection/v1_0/requesttopay/{txn_ref}"
        headers = {
            'Ocp-Apim-Subscription-Key': cls.collections_subkey,
            'Authorization': f"Bearer {token_data['access_token']}",
            'X-Target-Environment': cls.environment_mode,
        }
        try:
            response = requests.get(url, headers=headers, timeout=10)
            status = response.json() if response.headers.get("Content-Type") == "application/json" else {"raw": response.text}

            if presentation_mode and status.get("status") == "FAILED" and status.get("reason") == "INTERNAL_PROCESSING_ERROR":
                status["status"] = "SUCCESSFUL"
                status["reason"] = None

            return status
        except (requests.ConnectTimeout, requests.ReadTimeout):
            return {"status": "failed", "reason": "Payment verification timed out"}
        except requests.RequestException as e:
            return {"status": "failed", "reason": str(e)}