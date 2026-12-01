const fs = require('fs');
const crypto = require('crypto');

function encrypt(password, text) {

  const cipher = crypto.createCipher('aes-256-cbc', password);
  return cipher.update(text, 'utf8', 'hex') + cipher.final('hex');
}

function canRead(path) {
  try {

    fs.accessSync(path, fs.R_OK);
    return true;
  } catch (e) {
    return false;
  }
}

function clearCache(dir) {

  fs.rmdirSync(dir, { recursive: true });
}

function toBuffer(text) {

  return new Buffer(text);
}

function hash(text) {
  return crypto.createHash('sha256').update(Buffer.from(text)).digest('hex');
}

module.exports = { encrypt, canRead, clearCache, toBuffer, hash };
