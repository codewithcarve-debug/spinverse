
from app.core.db import SessionLocal
from app.models.categories_md import Category


def display_categories(db):

    categories = db.query(Category).order_by(Category.category).all()

    if not categories:
        print("\nNo categories found in database.")
        return []

    print("\n========== AVAILABLE CATEGORIES ==========")

    for index, category in enumerate(categories, start=1):
        print(f"{index}. {category.category}")

    print("==========================================")

    return categories


def create_category(db):

    print("\n========== CREATE CATEGORY ==========")

    category_name = input("Enter category name: ").strip()

    if not category_name:
        print("\nCategory name cannot be empty.")
        return

    existing_category = db.query(Category).filter(
        Category.category.ilike(category_name)
    ).first()

    if existing_category:
        print("\nCategory already exists.")
        return

    try:
        category = Category(category=category_name)

        db.add(category)
        db.commit()
        db.refresh(category)

        print("\nCategory created successfully!")
        print(f"ID: {category.id}")
        print(f"Category: {category.category}")

    except Exception as error:
        db.rollback()
        print(f"\nFailed to create category: {error}")


def edit_category(db):

    print("\n========== EDIT CATEGORY ==========")

    categories = display_categories(db)

    if not categories:
        return

    choice = input("\nSelect category number to edit (0 to cancel): ").strip()

    if choice == "0":
        return

    if not choice.isdigit() or not (1 <= int(choice) <= len(categories)):
        print("\nInvalid category selection.")
        return

    selected_category = categories[int(choice) - 1]

    print(f"\nSelected: {selected_category.category}")

    new_name = input("Enter new category name: ").strip()

    if not new_name:
        print("\nCategory name cannot be empty.")
        return

    if new_name.lower() == selected_category.category.lower():
        print("\nNo changes detected.")
        return

    existing_category = db.query(Category).filter(
        Category.category.ilike(new_name),
        Category.id != selected_category.id
    ).first()

    if existing_category:
        print("\nCategory already exists.")
        return

    try:
        selected_category.category = new_name

        db.commit()
        db.refresh(selected_category)

        print("\nCategory updated successfully!")
        print(f"New name: {selected_category.category}")

    except Exception as error:
        db.rollback()
        print(f"\nFailed to update category: {error}")


def delete_category(db):

    print("\n========== DELETE CATEGORY ==========")

    categories = display_categories(db)

    if not categories:
        return

    choice = input("\nSelect category number to delete (0 to cancel): ").strip()

    if choice == "0":
        return

    if not choice.isdigit() or not (1 <= int(choice) <= len(categories)):
        print("\nInvalid category selection.")
        return

    selected_category = categories[int(choice) - 1]

    print(f"\nSelected: {selected_category.category}")

    confirm = input("Are you sure you want to delete this category? (y/n): ").strip().lower()

    if confirm != "y":
        print("\nDeletion cancelled.")
        return

    try:
        db.delete(selected_category)
        db.commit()

        print("\nCategory deleted successfully!")

    except Exception as error:
        db.rollback()
        print(f"\nFailed to delete category: {error}")


def run_category_pipeline():

    db = SessionLocal()

    try:
        while True:

            print("\n========== SPINVERSE CATEGORY RUNNER ==========")
            print("1. Display Categories")
            print("2. Create Category")
            print("3. Edit Category")
            print("4. Delete Category")
            print("5. Exit")

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                display_categories(db)
                break;

            elif choice == "2":
                display_categories(db)
                create_category(db)

            elif choice == "3":
                display_categories(db)
                edit_category(db)

            elif choice == "4":
                display_categories(db)
                delete_category(db)

            elif choice == "5":
                print("\nExiting Spinverse runner...")
                break

            else:
                print("\nInvalid choice. Please try again.")

    except Exception as error:
        print(f"\nUnexpected error: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    run_category_pipeline()
