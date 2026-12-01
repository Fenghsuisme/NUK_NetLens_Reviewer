def list_bookings(request, db):
    if request.path == "/admin/bookings":
        return db.fetchall("SELECT name, phone FROM bookings")
    return []
