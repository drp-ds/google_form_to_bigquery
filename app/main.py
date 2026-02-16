from flask import Flask, request, jsonify
from app.processors.questionaire import QuestionnaireProcessor
from app.utils.auth import check_auth
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route("/ingest", methods=["POST"])
def ingest():

    if not check_auth(request):
        return jsonify({"error": "Unauthorized"}), 403

    payload = request.get_json(silent=True)

    if not payload:
        return jsonify({"error": "Invalid JSON"}), 400

    department = payload.get("department")
    data = payload.get("data")

    if not department or data is None:
        return jsonify({"error": "Missing department or data"}), 400

    # Normalize to list
    if isinstance(data, dict):
        rows = [data]          # single row
    elif isinstance(data, list):
        rows = data            # batch
    else:
        return jsonify({"error": "Invalid data format"}), 400

    try:
        processor = QuestionnaireProcessor(department)
        processor.process(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({
        "status": "success",
        "rows_processed": len(rows)
    })

