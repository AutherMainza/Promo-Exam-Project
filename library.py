#!/usr/bin/env python3
"""
Simple School Library Management System (JSON file backend)
Features:
1. Add Book Record (Book ID, Title, Author, Year Published, Availability)
2. View All Books (formatted table)
3. Search Book by ID or Title
4. Borrow Book (change status to Borrowed + record borrower name & date)
5. Return Book (change status to Available + clear borrower details)
6. Bonus: Delete Book by ID or Title
Data stored persistently in 'books.json'.
"""
import json
import os
from datetime import date
DATA_FILE = "books.json"
def load_books():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if not isinstance(data, list):
                return []
            return data
        except json.JSONDecodeError:
            return []
def save_books(books):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=4, ensure_ascii=False)
def find_book_index_by_id(books, book_id):
    for i, b in enumerate(books):
        if b.get("book_id") == book_id:
            return i
    return None
def book_id_exists(books, book_id):
    return find_book_index_by_id(books, book_id) is not None
def pretty_print_books(books):
    if not books:
        print("\nNo books found.\n")
        return
    headers = ["Book ID |", "Title |", "Author |", "Year |", "Status |", "Borrower |", "Date Borrowed"]
    # compute column widths
    cols = [
        [str(b.get("book_id", "")) for b in books],
        [b.get("title", "") for b in books],
        [b.get("author", "") for b in books],
        [str(b.get("year_published", "")) for b in books],
        [b.get("availability", "") for b in books],
        [b.get("borrower", "") or "" for b in books],
        [b.get("date_borrowed", "") or "" for b in books],
    ]
    widths = []
    for h, col in zip(headers, cols):
        max_content = max([len(h)] + [len(str(x)) for x in col])
        widths.append(max_content + 2)
    # header row
    row = ""
    for h, w in zip(headers, widths):
        row += h.ljust(w)
    print("\n" + row)
    print("-" * len(row))
    # rows
    for b in books:
        row = ""
        values = [
            str(b.get("book_id", "")),
            b.get("title", ""),
            b.get("author", ""),
            str(b.get("year_published", "")),
            b.get("availability", ""),
            b.get("borrower", "") or "",
            b.get("date_borrowed", "") or "",
        ]
        for v, w in zip(values, widths):
            row += str(v).ljust(w)
        print(row)
    print()  # blank line
def add_book(books):
    print("\n=== Add New Book ===")
    while True:
        book_id = input("Enter Book ID (e.g., B001): ").strip()
        if not book_id:
            print("Book ID cannot be empty.")
            continue
        if book_id_exists(books, book_id):
            print("That Book ID already exists. Choose another.")
            continue
        break
    title = input("Enter Title: ").strip()
    author = input("Enter Author: ").strip()
    while True:
        year = input("Enter Year Published (e.g., 2020): ").strip()
        if not year.isdigit():
            print("Please enter a valid year.")
            continue
        year = int(year)
        break
    new_book = {
        "book_id": book_id,
        "title": title,
        "author": author,
        "year_published": year,
        "availability": "Available",  # Available or Borrowed
        "borrower": None,
        "date_borrowed": None
    }
    books.append(new_book)
    save_books(books)
    print(f"Book '{title}' added successfully.\n")
def view_all_books(books):
    print("\n==== All Books ====")
    pretty_print_books(books)
def search_books(books):
    print("\n==== Search Book ====")
    term = input("Enter Book ID or Title to search: ").strip()
    if not term:
        print("Search term cannot be empty.\n")
        return
    term_lower = term.lower()
    found = []
    for b in books:
        if b.get("book_id", "").lower() == term_lower:
            found = [b]
            break
        if term_lower in b.get("title", "").lower():
            found.append(b)
    if not found:
        print("No matching book found.\n")
        return
    print(f"\nFound {len(found)} result(s):")
    pretty_print_books(found)
def borrow_book(books):
    print("\n=== Borrow Book ===")
    book_id = input("Enter Book ID to borrow: ").strip()
    idx = find_book_index_by_id(books, book_id)
    if idx is None:
        print("Book ID not found.\n")
        return
    book = books[idx]
    if book.get("availability") == "Borrowed":
        print(f"Book '{book.get('title')}' is already borrowed by {book.get('borrower')} on {book.get('date_borrowed')}.\n")
        return
    borrower = input("Enter borrower's name: ").strip()
    if not borrower:
        print("Borrower name cannot be empty.\n")
        return
    today = date.today().isoformat()
    book["availability"] = "Borrowed"
    book["borrower"] = borrower
    book["date_borrowed"] = today
    save_books(books)
    print(f"Book '{book.get('title')}' borrowed successfully by {borrower} on {today}.\n")
def return_book(books):
    print("\n=== Return Book ===")
    book_id = input("Enter Book ID to return: ").strip()
    idx = find_book_index_by_id(books, book_id)
    if idx is None:
        print("Book ID not found.\n")
        return
    book = books[idx]
    if book.get("availability") == "Available":
        print(f"Book '{book.get('title')}' is already available (not borrowed).\n")
        return
    # confirm return
    book["availability"] = "Available"
    book["borrower"] = None
    book["date_borrowed"] = None
    save_books(books)
    print(f"Book '{book.get('title')}' has been marked as returned and is now Available.\n")
def delete_book(books):
    print("\n=== Delete Book ===")
    term = input("Enter Book ID or Title to delete: ").strip().lower()
    if not term:
        print("Input cannot be empty.\n")
        return
    
    # try exact ID first
    idx = find_book_index_by_id(books, term.upper()) if term else None
    if idx is not None:
        book = books.pop(idx)
        save_books(books)
        print(f"Book '{book.get('title')}' (ID: {book.get('book_id')}) deleted successfully.\n")
        return
    
    # otherwise delete by title match (first match)
    for i, b in enumerate(books):
        if term in b.get("title", "").lower():
            confirm = input(f"Delete '{b.get('title')}' (ID: {b.get('book_id')})? [y/N]: ").strip().lower()
            if confirm == "y":
                removed = books.pop(i)
                save_books(books)
                print(f"Book '{removed.get('title')}' deleted.\n")
                return
            else:
                print("Delete cancelled.\n")
                return
    print("No matching book found to delete.\n")
def seed_sample_data(books):
    
    # optional helper to bootstrap sample data if file empty
    if books:
        return
    sample = [
        {
            "book_id": "B001",
            "title": "Introduction to Computers",
            "author": "A. Mainza",
            "year_published": 2017,
            "availability": "Available",
            "borrower": None,
            "date_borrowed": None
        },
        {
            "book_id": "B002",
            "title": "Data Structures and Algorithms",
            "author": "Algo Master",
            "year_published": 2019,
            "availability": "Available",
            "borrower": None,
            "date_borrowed": None
        }
    ]
    books.extend(sample)
    save_books(books)
def main_menu():
    books = load_books()
    # Optional: add sample data the first time
    if not books:
        print("No books.json found or file empty. Creating new data store.")
        seed_choice = input("Would you like sample data added? (y/N): ").strip().lower()
        if seed_choice == "y":
            seed_sample_data(books)
            books = load_books()
    while True:
        print("=== School Library Management System ===")
        print("1. Add Book Record")
        print("2. View All Books")
        print("3. Search Book by ID or Title")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. Delete Book")
        print("7. Exit")
        choice = input("Select an option (1-7): ").strip()
        if choice == "1":
            add_book(books)
        elif choice == "2":
            view_all_books(books)
        elif choice == "3":
            search_books(books)
        elif choice == "4":
            borrow_book(books)
        elif choice == "5":
            return_book(books)
        elif choice == "6":
            delete_book(books)
        elif choice == "7":
            print("Goodbye !!")
            break
        else:
            print("Invalid choice. Please select 1-7.\n")
if __name__ == " __main__":
    main_menu() 