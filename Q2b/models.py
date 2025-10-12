import pymongo
from books import all_books  # Assumes your initial data is in books.py

# --- Database Connection ---
# Establishes a connection to your local MongoDB server.
try:
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["sg_library"]  # Database named 'sg_library'
    print("SUCCESS: MongoDB connection established.")
except pymongo.errors.ConnectionFailure as e:
    print(f"ERROR: Could not connect to MongoDB: {e}")
    db = None

class Book:
    """
    Represents a Book and handles all interactions with the 'books' collection in MongoDB.
    """
    # Use the 'books' collection. This check prevents errors if the DB connection failed.
    collection = db["books"] if db else None

    @staticmethod
    def initialize_database():
        """
        Checks if the Book collection is empty. If it is, this method
        populates it with data from the global 'all_books' variable.
        """
        if Book.collection is None:
            print("ERROR: Cannot initialize database. No MongoDB connection.")
            return

        # 1. Check if the collection is empty
        if Book.collection.count_documents({}) == 0:
            print("INFO: 'books' collection is empty. Populating from source file...")
            
            books_to_insert = []
            # 2. Read from all_books and prepare documents
            for book_data in all_books:
                # Prepare a dictionary that matches the class diagram fields
                document = {
                    "title": book_data.get("title"),
                    "genres": book_data.get("genres", []),
                    "category": book_data.get("category"),
                    "url": book_data.get("cover_image"),
                    "description": book_data.get("description"),
                    "authors": [book_data.get("author")], # Convert single author to a list
                    "pages": book_data.get("pages"),
                    "available": book_data.get("copies_available"),
                    "copies": book_data.get("copies_available")
                }
                books_to_insert.append(document)
            
            # 3. Insert all documents into MongoDB at once
            if books_to_insert:
                Book.collection.insert_many(books_to_insert)
                print(f"SUCCESS: Populated {len(books_to_insert)} books into the database.")
        else:
            print("INFO: 'books' collection already contains data. No action taken.")

    # --- Methods to Fetch Data from MongoDB ---
    
    @staticmethod
    def find_all():
        """Returns a cursor for all books from the database, sorted by title."""
        if Book.collection is None: 
            return []
        # Sort by title alphabetically
        return list(Book.collection.find({}).sort("title", 1))

    @staticmethod
    def find_by_category(category):
        """Returns books matching a specific category, sorted by title."""
        if Book.collection is None:
            return []
        return list(Book.collection.find({"category": category}).sort("title", 1))

    @staticmethod
    def find_by_id(book_id):
        """Finds a single book by its MongoDB _id."""
        from bson.objectid import ObjectId
        
        if Book.collection is None: 
            return None
        
        # Ensure the ID is a valid ObjectId before querying
        try:
            return Book.collection.find_one({"_id": ObjectId(book_id)})
        except Exception:
            return None
