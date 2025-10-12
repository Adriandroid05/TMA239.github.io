import pymongo
from books import all_books

# --- 1. SET UP THE DATABASE CONNECTION ---
try:
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["sg_library"]
    print("SUCCESS: MongoDB connection established.")
except pymongo.errors.ConnectionFailure as e:
    print(f"ERROR: Could not connect to MongoDB: {e}")
    db = None

class Book:
    collection = db["books"] if db else None

    # --- 2. IMPLEMENT DATABASE INITIALIZATION ---
    @staticmethod
    def initialize_database():
        if Book.collection is None:
            return
        # If the collection is empty, populate it.
        if Book.collection.count_documents({}) == 0:
            print("INFO: 'books' collection is empty. Populating from source file...")
            books_to_insert = []
            for book_data in all_books:
                document = {
                    "title": book_data.get("title"),
                    "genres": book_data.get("genres", []),
                    "category": book_data.get("category"),
                    "url": book_data.get("cover_image"),
                    "description": book_data.get("description"),
                    "authors": [book_data.get("author")],
                    "pages": book_data.get("pages"),
                    "available": book_data.get("copies_available"),
                    "copies": book_data.get("copies_available")
                }
                books_to_insert.append(document)
            
            if books_to_insert:
                Book.collection.insert_many(books_to_insert)
                print(f"SUCCESS: Populated {len(books_to_insert)} books into the database.")
        else:
            print("INFO: 'books' collection already contains data.")

    # --- 3. CREATE METHODS TO QUERY THE DATABASE ---
    @staticmethod
    def find_all():
        if Book.collection is None: return []
        return list(Book.collection.find({}).sort("title", 1))

    @staticmethod
    def find_by_category(category):
        if Book.collection is None: return []
        return list(Book.collection.find({"category": category.capitalize()}).sort("title", 1))

    @staticmethod
    def find_by_id(book_id):
        from bson.objectid import ObjectId
        if Book.collection is None: return None
        try:
            return Book.collection.find_one({"_id": ObjectId(book_id)})
        except Exception:
            return None