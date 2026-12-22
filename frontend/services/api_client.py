import requests

from config import API_BASE_URL


class HospitalAPI:

    def __init__(self):
        self.base_url = API_BASE_URL

    def health_check(self):

        try:
            response = requests.get(
                f"{self.base_url}/",
                timeout=10
            )

            response.raise_for_status()

            return response.json()

        except requests.RequestException as error:
            return {
                "error": str(error)
            }

    
    def ask_question(self, question, conversation_id, use_rag=True):

        endpoint = "/ask" if use_rag else "/chat"

        try:
            response = requests.post(
                f"{self.base_url}{endpoint}",
                json={
                    "question": question,
                    "conversation_id": conversation_id
                },
                timeout=180
            )

            response.raise_for_status()

            return response.json()

        except requests.RequestException as error:
            return {
                "error": str(error)
            }
