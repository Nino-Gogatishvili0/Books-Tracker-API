from flask import Flask, jsonify, request
import os
import json

app = Flask(__name__)

DATA_FILE ="books.json"

def load_books():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as books:
        return json.load(books)

def save_books(books):
    with open(DATA_FILE, "w", encoding="utf-8") as books_file:
        json.dump(books, books_file, ensure_ascii=False, indent=4)

# ეძებს წიგნს ID-ით
def find_book_by_id(books, book_id):
    return next((book for book in books if book['id'] == book_id), None)

# მთავარი გვერდი
@app.route("/")
def home():
    return jsonify({"message": "ეს არის ჩვენი წიგნების API გზამკვლევი"})

# ყველა წიგნის დაბრუნება
@app.route("/books", methods=["GET"])
def get_all_books():
    books = load_books()
    if not books:
        return jsonify({"message": "წიგნები არ არსებობს"}), 404
    return jsonify(books), 200

# კონკრეტული წიგნის დაბრუნება ID-ით
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    books = load_books()
    book = find_book_by_id(books, book_id)
    if not book:
        return jsonify({"error": "წიგნი არ მოიძებნა"}), 404
    return jsonify(book), 200

# ახალი წიგნის დამატება
@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json()
    books = load_books()

    required_fields = ("title", "author", "rate", "status", "genre")
    if not all(field in data for field in required_fields):
        return jsonify({"error": "გთხოვთ შეიყვანოთ ყველა აუცილებელი ველი (სათაური, ავტორი, შეფასება, სტატუსი, ჟანრი)"}), 400

    new_id = max([book["id"] for book in books], default=0) + 1

    new_book = {
        "id": new_id,
        "title": data["title"],
        "author": data["author"],
        "rate": data["rate"],
        "status": data["status"],
        "genre": data["genre"]
    }

    books.append(new_book)
    save_books(books)

    return jsonify({"message": "წიგნი წარმატებით დაემატა!", "book": new_book}), 201

# წიგნის განახლება
@app.route("/books/<int:book_id>", methods=["PUT"])
def edit_book(book_id):
    data = request.get_json()
    books = load_books()
    book = find_book_by_id(books, book_id)

    if not book:
        return jsonify({"error": "წიგნი არ მოიძებნა"}), 404

    book["title"] = data.get("title", book["title"])
    book["author"] = data.get("author", book["author"])
    book["rate"] = data.get("rate", book["rate"])
    book["status"] = data.get("status", book["status"])
    book["genre"] = data.get("genre", book["genre"])

    save_books(books)
    return jsonify({"message": "წიგნი წარმატებით განახლდა!", "book": book}), 200

# წიგნის წაშლა
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    books = load_books()
    book = find_book_by_id(books, book_id)

    if not book:
        return jsonify({"error": "წიგნი არ მოიძებნა"}), 404

    books.remove(book)
    save_books(books)
    return jsonify({"message": "წიგნი წარმატებით წაიშალა"}), 200

# წიგნების დაბრუნება კონკრეტული ჟანრის მიხედვით
@app.route("/books/genre/<genre_name>", methods=["GET"])
def get_books_by_genre(genre_name):
    books = load_books()
    # ვეძებთ წიგნებს, რომელთა ჟანრებიც შეიცავს მოთხოვნილ ჟანრს
    genre_books = [
        book for book in books
        if genre_name.lower() in [g.strip().lower() for g in book.get("genre", "").split(",")]
    ]
    if not genre_books:
        return jsonify({"message": f"ჟანრის მიხედვით '{genre_name}' წიგნები ვერ მოიძებნა"}), 404
    return jsonify(genre_books), 200

if __name__ == "__main__":
    app.run(debug=True)