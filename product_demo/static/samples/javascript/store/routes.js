export function updatePrice(request, db) {
  if (request.body.role === "admin") {
    return db.updatePrice(request.body.productId, request.body.price);
  }
}
