import mysql.connector
from datetime import datetime, timedelta

# ---------------- MySQL connection ----------------

MYSQL_CONFIG = {"host": "localhost", "user": "root", "password": "Your password", "database": "library"}

def get_conn():
    """ This function connects python with the MySQL database """
    return mysql.connector.connect(**MYSQL_CONFIG)

def run_sql(statements):
    """ This function runs insert/update/delete queries (one or many together) and saves them """
    if isinstance(statements, tuple):
        statements = [statements]
    conn = get_conn()
    try:
        cur = conn.cursor()
        first = None
        for sql, params in statements:
            cur.execute(sql, params)
            if first is None:
                first = cur.rowcount
        conn.commit()
        return first
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def print_table(records):
    """ This function shows the records in table format """
    if not records:
        return
    columns = list(records[0].keys())
    rows = []
    for rec in records:
        row = []
        for c in columns:
            v = rec[c]
            if v is None:
                v = "Not returned" if c == "return_date" else ""
            elif hasattr(v, "strftime"):
                v = v.strftime("%d %m %Y")
            row.append(str(v))
        rows.append(row)
    widths = [max(len(c), *(len(r[i]) for r in rows)) for i, c in enumerate(columns)]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print(line)
    print("| " + " | ".join(c.upper().ljust(w) for c, w in zip(columns, widths)) + " |")
    print(line)
    for r in rows:
        print("| " + " | ".join(v.ljust(w) for v, w in zip(r, widths)) + " |")
    print(line)

def load_all(table):
    """ This functions load the data of a table , and helps to read in other functions """
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM " + table + " ORDER BY 1")
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]
    finally:
        conn.close()

field_member = ["name", "member_id", "grade", "section", "rollno"]

def add_members():
    """ This funtion add the new members in the library, """
    a = 0
    while True:
        try:
            No_of_members = int(input("Enter No of members you want to add : ").strip())
            break
        except ValueError:
            print("Please enter a valid number,")


    data = load_all("members")
    while a < No_of_members:
        members = {}
        for i in field_member :
            try:
                if i == "member_id":
                    while True:
                        try:
                            memb_id = int(input(f"Enter Your {i} : "))
                            for memb in data:
                                if memb["member_id"] == memb_id:
                                    print("Id With This Member Already Exists, Please Make New One,,")
                                    return
                            break
                        except ValueError:
                            print ("Please Enter A Valid Member Id ,,")

                    members[i] = memb_id
                else:
                    members[i] = input(f"Enter Your {i} : ").lower().strip()
            except ValueError:
                print ("Please Enter valid id,")

        run_sql(("INSERT INTO members (member_id, name, grade, section, rollno) VALUES (%s, %s, %s, %s, %s)",
                 (members["member_id"], members["name"], members["grade"], members["section"], members["rollno"])))
        data.append(members)   #  it updates the data list, so second member can't have same id
        a += 1

def show_members():
    """ This function show the members, registered in library,, """
    data = load_all("members")
    print_table(data)

    if not data:
        print ("There is no Member Registered in Library,")

field_book = ["book_id", "title", "author", "category", "total_copies", "available_copies"]

def add_books():
    """ This function adds new books to the library """
    b = 0
    while True:
        try:
            No_of_books = int(input("Enter No of books you want to add : ").strip())
            break
        except ValueError:
            print("Please Enter No of books you want to add ,,")

    data = load_all("books")

    while b < No_of_books:
        books = {}

        for i in field_book:
            if i == "available_copies":
                pass
            else:
                if i == "total_copies" :
                    while True:
                        try:
                            books[i] = int(input(f"Enter Your {i} : "))
                            break
                        except ValueError:
                            print (f"Please enter a valid {i}")

                elif i == "book_id":
                    while True:
                        try:
                            ids = int(input("Enter Your Id : "))
                            break
                        except ValueError:
                            print ("Please enter a valid ID,,")
                    for book in data:
                        if book["book_id"] == ids:
                            print("THIS ID ALREADY EXISTS , PLEASE MAKE ANOTHER ID,,")
                            return
                    books[i] = ids

                else:
                    books[i] = input(f"Enter Your {i} : ").lower().strip()

        books["available_copies"] = books["total_copies"]
        run_sql(("INSERT INTO books (book_id, title, author, category, total_copies, available_copies) "
                 "VALUES (%s, %s, %s, %s, %s, %s)",
                 (books["book_id"], books["title"], books["author"], books["category"],
                  books["total_copies"], books["available_copies"])))
        data.append(books)
        b += 1

def show_books():
    """ It shows the book registered in library,, """
    data = load_all("books")
    found = False
    if data:
        found = True
        print_table(data)
    if found is False :
        print ("No Book Found")
        return

def show_issue():
    """ This function show the issue record, who has issued the books """
    data = load_all("issues")

    print_table(data)
    if not data:
        print ("There is no issue")

def show_overdue():
    """ This function shows the issues, which are overdue and books not returned"""
    data = load_all("issues")
    overdue = []
    today_date = datetime.now().date()

    for pending in data:
        if pending["return_date"] is None:
            due_date_obj = pending["due_date"]
            if due_date_obj < today_date :
                overdue.append(pending)

    if overdue == []:
        print ("No Overdue,")
        return

    print ("There Is Overdue : ")
    print_table(overdue)

def search_books():
    """ This function shows the searched book, if not available tells the user about non availability """
    books = load_all("books")
    searched_book = input("Enter the Title of your Book or Author : ").strip().lower()
    found = False
    result = []
    for book in books:
        if searched_book in book["title"] or searched_book in book["author"] :
            found = True
            result.append(book)
    if found:
        print ("Found Matching")
        print_table(result)
    if found is False:
        print (f"No Book Found With {searched_book} Identity,")

def update_books():
    """ This function updates the book in the library """
    content = load_all("books")
    while True:
        try:
            upd_file = int(input("Enter the Id of your book : "))
            break
        except ValueError :
            print("Please enter your id")

    found = False
    for book in content:
        if upd_file == book["book_id"]:
            found = True
            title = input("Enter title : ").lower().strip()
            author = input("Enter author : ").lower().strip()
            category = input("Enter Category : ").lower().strip()
            available = int(input("Enter available copies : "))
            total = int(input("Enter total copies : "))
            run_sql(("UPDATE books SET title=%s, author=%s, category=%s, available_copies=%s, total_copies=%s "
                     "WHERE book_id=%s", (title, author, category, available, total, upd_file)))

    if not found:
        print("There is no Book with this id")

def delete_books():
    """ This fuction delete the book which user want """
    try:
        del_id = int(input("Enter The Id of Book you want to remove : "))
    except ValueError:
        print ("Please enter a valid id,")
        return
    content = load_all("books")
    found = False
    for book in content:
        if book["book_id"] == del_id:
            found = True

    if not found :
        print ("There is no Book with this id")
        return

    try:
        run_sql(("DELETE FROM books WHERE book_id = %s", (del_id,)))
    except mysql.connector.Error:
        print ("This book has issue history, so it can't be deleted,")
        return
    print("Your Book is Deleted Successfully")

def search_members():
    """ This function allow to find members through their id,, """
    memb = load_all("members")
    while True:
        try:
            searched_members = int(input("Enter the Member ID : "))
            break
        except ValueError:
            print("Please Enter A Valid Member Id")

    found = False
    result = []
    for member in memb:
        if member["member_id"] == searched_members :
            found = True
            result.append(member)
    if found:
        print("Found ")
        print_table(result)
    if not found:
            print(f"No Member with {searched_members} identity")

def delete_members():
    """ This function remove the members through their id """
    memb = load_all("members")
    found = False
    while True:
        try:
            searched_members = int(input("Enter the Id of member : "))
            break
        except ValueError:
            print ("Please Enter A Valid Member Id ,, ")
    for member in memb:
        if member["member_id"] == searched_members :
            found = True

    if not found:
        print (f"No Member with such {searched_members} id")
        return

    try:
        run_sql(("DELETE FROM members WHERE member_id = %s", (searched_members,)))
    except mysql.connector.Error:
        print ("This member has issue history, so can't be deleted,")
        return
    print("Member Deleted Successfully")

def update_members():
    """ These function updates the member detail through their id """
    content = load_all("members")
    while True:
        try:
            searched_member = int(input("Please Enter Id of member : "))
            break
        except ValueError:
            print ("Please Enter A Valid Member Id,,")
    found = False
    for memb in content:
        if memb["member_id"] == searched_member:
            found = True
            name = input("Please Enter name : ")
            grade = input("Please Enter grade : ")
            section = input("Please Enter section : ")
            rollno = input("Please Enter roll no : ")
            run_sql(("UPDATE members SET name=%s, grade=%s, section=%s, rollno=%s WHERE member_id=%s",
                     (name, grade, section, rollno, searched_member)))
    if not found:
        print (f"No member with {searched_member} id")
        return

    print("Your details updated successfully")

field_issue = ["issue_id", "book_id", "issue_date", "return_date", "due_date", "fine", "member_id"]
issued_days = 14
fine_perday = 2

def issue_book():
    """ This function issues the book to the member """
    print ("NOTE : A BOOK CAN BE ISSUED FOR ONLY ", issued_days ," DAYS TO A PARTICULAR MEMBER, AFTER ", issued_days,"DAYS, YOU WILL BE CHARGED OF ₹", fine_perday ," PER DAY")

    while True:
        try:
            book_to_be_issued = int(input("Enter the Book Id : "))
            break
        except ValueError:
            print("Please Enter the Book Id,")

    while True:
        try:
            issued_to_member = int(input("Enter Member Id : "))
            break
        except ValueError:
            print("Please Enter the Member Id,")

    member_data = load_all("members")
    book_data = load_all("books")

    found_book = None
    for book in book_data:
        if book["book_id"] == book_to_be_issued:
            found_book = book

    if found_book is None:
        print(f"No Book Found with {book_to_be_issued} id")
        return

    if not found_book["available_copies"] > 0:     #  "available_copies"
        print ("Book is not available,")
        return


    found_member = None
    for memb in member_data:
        if memb["member_id"] == issued_to_member:
            found_member = memb

    if found_member is None:
        print (f"There is no member with {issued_to_member} id")
        return

    while True:
        try:
            issue_date = input("Enter the Issuing Date in format (dd mm yyyy) : ")
            issue_date_obj = datetime.strptime(issue_date, "%d %m %Y")
            break
        except ValueError:
            print("Please Enter the correct issuing date,")

    duedate = timedelta(days = issued_days) + issue_date_obj

    x = load_all("issues")
    try:
        gen_issueid = x[-1]
    except IndexError:
        pass

    if x == []:
        Issue_id = 1001
    else:
        Issue_id = gen_issueid["issue_id"] + 1

    issue = {}
    for i in field_issue:
        if i == "issue_id":
            issue[i] = Issue_id
        elif i == "book_id":
            issue[i] = book_to_be_issued
        elif i == "issue_date":
            issue[i] = issue_date_obj.strftime("%Y-%m-%d")
        elif i == "member_id":
            issue[i] = issued_to_member
        elif i == "due_date":
            issue[i] = duedate.strftime("%Y-%m-%d")
        elif i == "return_date":
            issue[i] = None
        elif i == "fine":
            issue[i] = 0

    # issue record and available copies are saved together
    run_sql([
        ("INSERT INTO issues (issue_id, book_id, member_id, issue_date, due_date, return_date, fine) "
         "VALUES (%s, %s, %s, %s, %s, %s, %s)",
         (issue["issue_id"], issue["book_id"], issue["member_id"], issue["issue_date"],
          issue["due_date"], issue["return_date"], issue["fine"])),
        ("UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s", (book_to_be_issued,)),
    ])
    print(f"Your book has been issued to member with id: {issued_to_member} ")
    print(f"Your Issue Id is : {Issue_id}")

def return_book():
    """ This function returns the book to library and tells the fine on late return """
    while True:
        try:
            issue_id = int(input("Enter your issued Id : "))
            break
        except ValueError:
            print("Please enter a valid Issue Id,")

    while True:
        try:
            return_date = input("Enter the Return- Date in format (dd mm yyyy) : ")
            return_date_obj = datetime.strptime(return_date, "%d %m %Y")
            break
        except ValueError:
            print("Please Enter the correct issuing date,")


    data = load_all("issues")
    found_id = None
    for record in data:

        if issue_id == record["issue_id"]:

            found_id = record

    if found_id is None:
        print(f"No book was issued with {issue_id} id")
        return
    if found_id["return_date"] is not None:
        print("Book Was Already Returned on : ", found_id["return_date"].strftime("%d %m %Y"))
        return

    due_date = datetime.combine(found_id["due_date"], datetime.min.time())
    delay = (return_date_obj - due_date).days
    fine = delay*fine_perday
    if delay <= 0:
        fine = 0

    # return date, fine and available copies are saved together
    run_sql([
        ("UPDATE issues SET return_date = %s, fine = %s WHERE issue_id = %s",
         (return_date_obj.strftime("%Y-%m-%d"), fine, issue_id)),
        ("UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s", (found_id["book_id"],)),
    ])
    print("Your Book Is Returned Successfully,")
    if fine > 0:
        print(f"Fine to pay : ₹{fine}")

def main():
    """ This is the menu function which allows user to move forward and access the different functions """
    actions = {
        "1" : add_members,
        "2" : show_members,
        "3" : add_books,
        "4" : show_books,
        "5" : issue_book,
        "6" : show_issue,
        "7" : search_books,
        "8" : update_books,
        "9" : delete_books,
        "10" : search_members,
        "11" : delete_members,
        "12" : update_members,
        "13" : return_book,
        "14" : show_overdue,
    }

    # check the connection once at the start
    try:
        get_conn().close()
    except mysql.connector.Error as e:
        print("Could not connect to MySQL. Check that MySQL is running and the password at the top of this file is correct.")
        print("Details :", e)
        return

    print ("\n=== Welcome to Akshay's Library ====\n")
    print ("1 : Add Members")
    print ("2 : Show Members")
    print ("3 : Add Books")
    print ("4 : Show Books")
    print ("5 : Issue Book")
    print ("6 : Show Issues")
    print ("7 : Search Books")
    print ("8 : Update Books")
    print ("9 : Delete Books")
    print ("10 : Search Members")
    print ("11 : Delete Members")
    print ("12 : Update Members")
    print ("13 : Return Book")
    print ("14 : Show Overdue")
    print ("15 : Exit")

    while True:
        choice = input ("Please enter the task you want to perform : ")
        if choice == "15":
            print("Thanks for coming library,")
            break
        else:
            if choice in actions:
                actions[choice]()
            else:
                print ("Please Try Again,")

main ()
