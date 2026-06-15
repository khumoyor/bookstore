"""Populate the database with sample data for development and demos.

Usage:
    python manage.py seed_data
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from catalogue.models import Author, Book, Category

User = get_user_model()

REAL_BOOKS = [
    ("The Hobbit", "Fantasy", "J.R.R. Tolkien", "A comfortingly adventurous journey through Middle-earth.", "9780547928227", "18.50", 18),
    ("Dune", "Science Fiction", "Frank Herbert", "Politics, ecology and prophecy on the desert planet Arrakis.", "9780441172719", "22.00", 14),
    ("Pride and Prejudice", "Classics", "Jane Austen", "A sharp, warm comedy of manners and mistaken first impressions.", "9780141439518", "12.50", 20),
    ("1984", "Classics", "George Orwell", "A dystopian classic about surveillance, truth and power.", "9780451524935", "13.00", 16),
    ("The Great Gatsby", "Classics", "F. Scott Fitzgerald", "A glittering portrait of ambition, longing and the Jazz Age.", "9780743273565", "14.25", 12),
    ("To Kill a Mockingbird", "Classics", "Harper Lee", "A humane courtroom novel about justice and childhood.", "9780061120084", "15.00", 15),
    ("The Catcher in the Rye", "Classics", "J.D. Salinger", "A restless coming-of-age novel told with unforgettable voice.", "9780316769488", "13.75", 9),
    ("Murder on the Orient Express", "Mystery", "Agatha Christie", "Hercule Poirot faces a locked-room puzzle aboard a train.", "9780062693662", "11.99", 13),
    ("The Hound of the Baskervilles", "Mystery", "Arthur Conan Doyle", "Sherlock Holmes investigates a legend on the moors.", "9780141034324", "10.50", 11),
    ("The Girl with the Dragon Tattoo", "Mystery", "Stieg Larsson", "A dark investigation tangled with family secrets.", "9780307454546", "16.00", 10),
    ("The Name of the Wind", "Fantasy", "Patrick Rothfuss", "A legendary magician tells the story behind his reputation.", "9780756404741", "19.50", 8),
    ("A Game of Thrones", "Fantasy", "George R.R. Martin", "Noble houses clash in a brutal, intricate fantasy realm.", "9780553593716", "20.00", 17),
    ("The Fellowship of the Ring", "Fantasy", "J.R.R. Tolkien", "The first step of a perilous quest to destroy the One Ring.", "9780547928210", "17.50", 13),
    ("Neuromancer", "Science Fiction", "William Gibson", "A cyberpunk landmark of hackers, AI and neon futures.", "9780441569595", "15.50", 12),
    ("The Left Hand of Darkness", "Science Fiction", "Ursula K. Le Guin", "A thoughtful journey through culture, politics and identity.", "9780441478125", "15.00", 10),
    ("Foundation", "Science Fiction", "Isaac Asimov", "The fall of empire predicted through psychohistory.", "9780553293357", "14.99", 19),
    ("The Martian", "Science Fiction", "Andy Weir", "A stranded astronaut survives with wit, science and potatoes.", "9780553418026", "16.50", 15),
    ("The Lean Startup", "Business", "Eric Ries", "A practical method for building products through fast learning.", "9780307887894", "24.00", 18),
    ("Atomic Habits", "Psychology", "James Clear", "Small behavior changes that compound into meaningful results.", "9780735211292", "21.00", 16),
    ("Thinking, Fast and Slow", "Psychology", "Daniel Kahneman", "A tour of human judgment, bias and decision making.", "9780374533557", "19.00", 14),
    ("Deep Work", "Business", "Cal Newport", "A focused guide to concentration in a distracted world.", "9781455586691", "18.00", 12),
    ("Sapiens", "History", "Yuval Noah Harari", "A broad history of humankind from early humans to modernity.", "9780062316097", "23.50", 20),
    ("The Wright Brothers", "History", "David McCullough", "The story of the brothers who changed flight forever.", "9781476728759", "18.75", 8),
    ("Clean Code", "Technology", "Robert C. Martin", "Principles and patterns for writing maintainable software.", "9780132350884", "34.00", 15),
    ("The Pragmatic Programmer", "Technology", "Andrew Hunt", "Practical habits for thoughtful, flexible software developers.", "9780201616224", "36.00", 11),
    ("Design Patterns", "Technology", "Erich Gamma", "Reusable object-oriented design patterns from the Gang of Four.", "9780201633610", "42.00", 9),
    ("Fluent Python", "Technology", "Luciano Ramalho", "A deep dive into expressive and idiomatic Python.", "9781492056355", "44.00", 10),
    ("Salt, Fat, Acid, Heat", "Cooking", "Samin Nosrat", "A joyful framework for understanding great cooking.", "9781476753836", "28.00", 12),
    ("The Joy of Cooking", "Cooking", "Irma S. Rombauer", "A classic kitchen reference for everyday cooking.", "9781501169717", "30.00", 7),
    ("The Very Hungry Caterpillar", "Children", "Eric Carle", "A bright picture book about a small caterpillar's big appetite.", "9780399226908", "8.99", 21),
    ("Charlotte's Web", "Children", "E.B. White", "A tender story of friendship, kindness and courage.", "9780064400558", "9.99", 18),
    ("Where the Wild Things Are", "Children", "Maurice Sendak", "A classic dreamlike adventure into wild imagination.", "9780060254926", "10.99", 16),
    ("The Notebook", "Romance", "Nicholas Sparks", "A sweeping romance about memory, devotion and second chances.", "9780446605236", "11.50", 12),
    ("Me Before You", "Romance", "Jojo Moyes", "A moving love story about choice and unexpected connection.", "9780143124542", "12.50", 10),
    ("Outlander", "Romance", "Diana Gabaldon", "A time-travel romance across history, war and loyalty.", "9780440212560", "14.50", 13),
]

GENERATED_BOOK_COUNT = 1000


def cover_url(isbn):
    return f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg"


class Command(BaseCommand):
    help = "Seed the database with sample catalogue data and demo users."

    def handle(self, *args, **options):
        self._create_users()
        created = self._create_books()
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} books."))

    def _create_users(self):
        if not User.objects.filter(email="admin@example.com").exists():
            User.objects.create_superuser(
                email="admin@example.com",
                password="admin-pw-12345",
                full_name="Demo Admin",
            )
        if not User.objects.filter(email="customer@example.com").exists():
            User.objects.create_user(
                email="customer@example.com",
                password="customer-pw-123",
                full_name="Demo Customer",
            )
        if not User.objects.filter(email="user@example.com").exists():
            User.objects.create_user(
                email="user@example.com",
                password="user-pw-12345",
                full_name="Mock User",
            )

    def _create_books(self):
        count = 0
        for index, (
            title,
            cat_name,
            author_name,
            desc,
            cover_isbn,
            price,
            stock,
        ) in enumerate(
            REAL_BOOKS
        ):
            category, _ = Category.objects.get_or_create(name=cat_name)
            author, _ = Author.objects.get_or_create(name=author_name)
            book, created = Book.objects.update_or_create(
                isbn=f"978000000{index:04d}",
                defaults={
                    "title": title,
                    "description": desc,
                    "price": price,
                    "stock": stock,
                    "cover_image_url": cover_url(cover_isbn),
                    "category": category,
                },
            )
            book.authors.set([author])
            count += int(created)
        count += self._create_generated_books()
        return count

    def _create_generated_books(self):
        count = 0
        for index in range(GENERATED_BOOK_COUNT):
            (
                title,
                cat_name,
                author_name,
                desc,
                cover_isbn,
                price,
                stock,
            ) = REAL_BOOKS[index % len(REAL_BOOKS)]
            category, _ = Category.objects.get_or_create(name=cat_name)
            author, _ = Author.objects.get_or_create(name=author_name)
            book, created = Book.objects.update_or_create(
                isbn=str(9789000000000 + index),
                defaults={
                    "title": f"{index + 1:04d} - {title}",
                    "description": desc,
                    "price": price,
                    "stock": stock,
                    "published_year": None,
                    "cover_image_url": cover_url(cover_isbn),
                    "category": category,
                },
            )
            book.authors.set([author])
            count += int(created)
        return count
