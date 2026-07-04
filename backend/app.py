import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

import boto3
from botocore.exceptions import ClientError
from flask import Flask, jsonify, request


app = Flask(__name__)


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _s3_client() -> Any:
    endpoint_url = os.getenv("S3_ENDPOINT_URL")
    region_name = os.getenv("S3_REGION")

    aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_session_token = os.getenv("AWS_SESSION_TOKEN")

    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        region_name=region_name,
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key,
        aws_session_token=aws_session_token,
    )


def _bucket_name() -> str:
    return _required_env("S3_BUCKET_NAME")


def _object_key() -> str:
    return os.getenv("S3_OBJECT_KEY", "ranking.json")


def _load_ranking() -> Tuple[List[Dict[str, Any]], str]:
    s3 = _s3_client()
    bucket = _bucket_name()
    key = _object_key()

    try:
        response = s3.get_object(Bucket=bucket, Key=key)
        body = response["Body"].read().decode("utf-8")
        etag = response.get("ETag", "")

        data = json.loads(body) if body else []
        if not isinstance(data, list):
            raise ValueError("Ranking JSON must be a list")

        return data, etag
    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")
        if error_code in {"NoSuchKey", "404"}:
            return [], ""
        raise


def _save_ranking(ranking: List[Dict[str, Any]], etag: str) -> None:
    s3 = _s3_client()
    bucket = _bucket_name()
    key = _object_key()

    payload = json.dumps(ranking, ensure_ascii=True, indent=2).encode("utf-8")

    if etag:
        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=payload,
            ContentType="application/json",
            IfMatch=etag,
        )
        return

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=payload,
        ContentType="application/json",
    )


def _build_entry(username: str, score: int) -> Dict[str, Any]:
    timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return {
        "username": username,
        "score": score,
        "date": timestamp,
    }


def _validate_payload(payload: Dict[str, Any]) -> Tuple[str, int]:
    username = payload.get("username")
    score = payload.get("score")

    if not isinstance(username, str) or not username.strip():
        raise ValueError("'username' must be a non-empty string")

    if not isinstance(score, int):
        raise ValueError("'score' must be an integer")

    return username.strip(), score


@app.get("/health")
def health() -> Any:
    return jsonify({"status": "ok"}), 200


@app.get("/ranking")
def get_ranking() -> Any:
    try:
        ranking, _ = _load_ranking()
    except Exception as error:  # pylint: disable=broad-except
        return jsonify({"error": str(error)}), 500

    return jsonify(ranking), 200


@app.post("/ranking")
def post_ranking_entry() -> Any:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Body must be a JSON object"}), 400

    try:
        username, score = _validate_payload(payload)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    max_retries = int(os.getenv("S3_WRITE_RETRIES", "3"))

    for _ in range(max_retries):
        try:
            ranking, etag = _load_ranking()
            entry = _build_entry(username=username, score=score)
            ranking.append(entry)
            _save_ranking(ranking, etag)
            return jsonify(entry), 201
        except ClientError as error:
            if error.response.get("Error", {}).get("Code") == "PreconditionFailed":
                continue
            return jsonify({"error": str(error)}), 500
        except Exception as error:  # pylint: disable=broad-except
            return jsonify({"error": str(error)}), 500

    return jsonify({"error": "Could not store entry due to concurrent writes"}), 409


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    app.run(host=host, port=port)
