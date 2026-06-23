from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, func
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

engine = create_engine("sqlite:///library.db", echo=True)
print(engine)

Base = declarative_base()


class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    birth_year = Column(Integer)

    books = relationship("Book", back_populates="author")


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    year = Column(Integer)
    author_id = Column(Integer, ForeignKey("authors.id"))

    author = relationship("Author", back_populates="books")


Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

if session.query(Author).count() == 0:
    authors = [
        Author(name="George Orwell", birth_year=1903),
        Author(name="Ray Bradbury", birth_year=1920),
        Author(name="J. K. Rowling", birth_year=1965)
    ]

    session.add_all(authors)
    session.commit()

    books = [
        Book(title="1984", year=1949, author_id=authors[0].id),
        Book(title="Animal Farm", year=1945, author_id=authors[0].id),
        Book(title="Fahrenheit 451", year=1953, author_id=authors[1].id),
        Book(title="Harry Potter and the Philosopher's Stone", year=1997, author_id=authors[2].id),
        Book(title="Harry Potter and the Chamber of Secrets", year=1998, author_id=authors[2].id)
    ]

    session.add_all(books)
    session.commit()

print("\nАвторы:")
for author in session.query(Author).all():
    print(author.name)

author = session.query(Author).filter_by(name="Ray Bradbury").first()
if author:
    author.name = "Ray Douglas Bradbury"
    session.commit()

book = session.query(Book).filter_by(title="Animal Farm").first()
if book:
    session.delete(book)
    session.commit()

print("\nКниги по убыванию года:")
for book in session.query(Book).order_by(Book.year.desc()).all():
    print(book.title, book.year)

print("\nКниги после 1950 года:")
for book in session.query(Book).filter(Book.year > 1950).all():
    print(book.title, book.year)

search_name = "George Orwell"
author = session.query(Author).filter_by(name=search_name).first()

print("\nПоиск автора:")
if author:
    print(author.name, author.birth_year)
else:
    print("нет")

count_books = session.query(func.count(Book.id)).scalar()
print("\nКоличество книг:", count_books)

print("\nПервые 3 книги по алфавиту:")
for book in session.query(Book).order_by(Book.title).limit(3):
    print(book.title)

session.close()