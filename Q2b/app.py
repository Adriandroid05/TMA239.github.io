from flask import Flask, render_template, request, redirect, url_for
from models import Book  # Import the Book class from models.py

app = Flask(__name__)

# --- Initialize the Database on App Startup ---
# This ensures the database is checked and populated once when the app starts.
with app.app_context():
    Book.initialize_database()

def process_books_for_display(book_list):
    """Processes book descriptions for the main page summary view."""
    for book in book_list:
        description_value = book.get('description', '')
        paragraphs = []

        if isinstance(description_value, str):
            paragraphs = [p.strip() for p in description_value.strip().split('\n\n') if p.strip()]
        elif isinstance(description_value, list):
            paragraphs = [p.strip() for p in description_value if isinstance(p, str) and p.strip()]
        
        # Create a new key for display to avoid modifying original data
        if not paragraphs:
            book['display_paragraphs'] = []
        elif len(paragraphs) <= 2:
            book['display_paragraphs'] = paragraphs
        else:
            # Show the first and last paragraphs for a summary
            book['display_paragraphs'] = [paragraphs[0], paragraphs[-1]]
            
    return book_list

@app.route('/')
@app.route('/book_titles')
def book_titles():
    """Renders the main page, fetching books from MongoDB."""
    selected_category = request.args.get('category', 'all')

    if selected_category == 'all':
        # Fetch all books from the database
        books_from_db = Book.find_all()
    else:
        # Fetch books of a specific category from the database
        books_from_db = Book.find_by_category(selected_category.capitalize())
    
    # Process descriptions for the summary view
    processed_book_list = process_books_for_display(books_from_db)
    
    return render_template(
        'book_titles.html', 
        books=processed_book_list,
        current_category=selected_category
    )

@app.route('/book/<string:book_id>')
def book_detail(book_id):
    """Renders the details page for a single book using its unique MongoDB _id."""
    book_found = Book.find_by_id(book_id)

    if book_found:
        return render_template('book_detail.html', book=book_found)
    else:
        # If no book with that ID is found, redirect to the main page
        return redirect(url_for('book_titles'))

if __name__ == '__main__':
    app.run(debug=True)
