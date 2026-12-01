class AdminController {
    Object listMembers(Database db) {
        return db.query("SELECT name, phone FROM members");
    }
}
