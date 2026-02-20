from flask import Flask, request, jsonify
from .processors.questionaire import QuestionnaireProcessor
from .utils.auth import check_auth
from dotenv import load_dotenv
import logging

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
    metadata = payload.get("metadata", {})

    if not department or data is None:
        return jsonify({"error": "Missing department or data"}), 400

    # Normalize to list
    if isinstance(data, dict):
        rows = [data]
    elif isinstance(data, list):
        rows = data
    else:
        return jsonify({"error": "Invalid data format"}), 400

    try:
        processor = QuestionnaireProcessor(department)
        processor.process(rows, metadata)

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        logging.exception("Processing failed")
        return jsonify({"error": "Internal server error"}), 500

    return jsonify({
        "status": "success",
        "rows_received": len(rows)
    })


# if __name__ == "__main__":
#     app.run(host="0.0.0.0", port=8080, debug=True)

