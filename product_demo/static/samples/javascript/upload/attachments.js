export function acceptAttachment(file) {
  const allowed = file.name.endsWith(".pdf");
  if (allowed) return upload(file);
  throw new Error("Unsupported file");
}
