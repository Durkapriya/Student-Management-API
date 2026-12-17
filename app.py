
from flask import Flask, request, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
from bson import ObjectId
import os
import certifi

load_dotenv()

app = Flask(__name__)

# MongoDB Atlas connection
MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(
    MONGO_URI,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=10000
)

db = client["student_db"]
students = db["students"]


# Home route
@app.route("/")
def home():
    return "Student Management API is Running!"


# Test MongoDB connection
@app.route("/test-db")
def test_db():
    try:
        client.admin.command("ping")
        return "MongoDB Connected Successfully!"
    except Exception as e:
        return jsonify({
            "message": "MongoDB Connection Failed",
            "error": str(e)
        }), 500


# Add student
@app.route("/students", methods=["POST"])
def add_student():
    data = request.json

    if not data or not data.get("name") or not data.get("email"):
        return jsonify({"error": "Name and email are required"}), 400

    student = {
        "name": data["name"],
        "email": data["email"],
        "course": data.get("course", "")
    }

    result = students.insert_one(student)

    return jsonify({
        "message": "Student added successfully",
        "student_id": str(result.inserted_id)
    }), 201


# Get all students
@app.route("/students", methods=["GET"])
def get_students():
    result = []

    for student in students.find():
        student["_id"] = str(student["_id"])
        result.append(student)

    return jsonify(result), 200


# Get one student
@app.route("/students/<id>", methods=["GET"])
def get_student(id):
    try:
        student = students.find_one({"_id": ObjectId(id)})

        if student:
            student["_id"] = str(student["_id"])
            return jsonify(student), 200

        return jsonify({"error": "Student not found"}), 404

    except Exception:
        return jsonify({"error": "Invalid student ID"}), 400


# Update student
@app.route("/students/<id>", methods=["PUT"])
def update_student(id):
    try:
        data = request.json or {}

        result = students.update_one(
            {"_id": ObjectId(id)},
            {"$set": data}
        )

        if result.matched_count == 0:
            return jsonify({"error": "Student not found"}), 404

        return jsonify({"message": "Student updated successfully"}), 200

    except Exception:
        return jsonify({"error": "Invalid student ID"}), 400


# Delete student
@app.route("/students/<id>", methods=["DELETE"])
def delete_student(id):
    try:
        result = students.delete_one({"_id": ObjectId(id)})

        if result.deleted_count == 0:
            return jsonify({"error": "Student not found"}), 404

        return jsonify({"message": "Student deleted successfully"}), 200

    except Exception:
        return jsonify({"error": "Invalid student ID"}), 400


if __name__ == "__main__":
    app.run(debug=True)
