export function orderQuery(db, orderId) {
  const sql = "SELECT * FROM orders WHERE id = '" + orderId + "'";
  return db.query(sql);
}
