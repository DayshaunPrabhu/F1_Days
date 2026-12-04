# FormulaDays Django CRUD Add-on

This project adds two Django ORM CRUD features to the existing FormulaDays site:

1. Go-kart bookings: create, read/list, update and delete your own bookings.
2. F1 T-shirt orders: create, read/list, update and delete your own orders.

The features require a logged-in user. Each user sees only their own bookings/orders. Admin users can inspect all records at `/admin/`. T-shirt prices are sample values and the project does not process real payments.

## Run in VS Code (Windows PowerShell)

1. Extract this ZIP. Open the `f1` folder in VS Code (the folder containing `manage.py`).
2. Open Terminal → New Terminal in that `f1` folder.
3. Install the listed dependency in your current Python environment:

   ```powershell
   py -m pip install -r requirements.txt
   ```
4. Run these commands in order:

   ```powershell
   py manage.py makemigrations ff1
   py manage.py migrate
   py manage.py check
   py manage.py runserver
   ```

5. Open `http://127.0.0.1:8000/`. Register a normal user through the site's Register button, then log in.
6. Use the **Go-Kart** and **F1 T-Shirts** links in the top navigation.
7. To access the administrator, open `http://127.0.0.1:8000/admin/` and sign in with your superuser.

If you do not have an administrator account, stop the server with Ctrl+C and run `python manage.py createsuperuser`, then follow the prompts.

## CRUD mapping

| Operation | Go-kart bookings | F1 T-shirt orders |
|---|---|---|
| Create | Book a Session form | Buy a T-Shirt form |
| Read | Go-Kart Bookings list | F1 T-Shirt Shop list |
| Update | Edit button | Edit button |
| Delete | Delete button + confirmation | Delete button + confirmation |

## Important

- The main FormulaDays website and its login/register views are retained.
- New database tables are created by `makemigrations` and `migrate`. Do not delete `db.sqlite3` if you want to keep your existing local accounts. Back up the database before making major changes.
- T-shirt prices are sample prices in `ff1/views.py`. This is a learning project only: there is no stock management, payment gateway, or real booking confirmation from a track.
