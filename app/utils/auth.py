import os

API_SECRET = os.environ.get("API_SECRET")

def check_auth(request):
    return request.headers.get("x-api-key") == API_SECRET
