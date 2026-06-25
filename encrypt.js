// Szyfruje data.json -> data.enc.json (AES-256-GCM, klucz z hasla przez PBKDF2-SHA256).
// Format zgodny z Web Crypto w przegladarce (ct = ciphertext || tag GCM).
// Uzycie:  MAP_PW="twoje-haslo" node encrypt.js
const crypto = require("crypto"), fs = require("fs");

const pw = process.env.MAP_PW;
if (!pw) { console.error("Ustaw haslo:  MAP_PW=twoje-haslo node encrypt.js"); process.exit(1); }

const plain = fs.readFileSync("data.json");
const salt = crypto.randomBytes(16), iv = crypto.randomBytes(12), iter = 250000;
const key = crypto.pbkdf2Sync(pw, salt, iter, 32, "sha256");
const c = crypto.createCipheriv("aes-256-gcm", key, iv);
const ct = Buffer.concat([c.update(plain), c.final()]);
const tag = c.getAuthTag();
fs.writeFileSync("data.enc.json", JSON.stringify({
  v: 1, iter,
  salt: salt.toString("base64"), iv: iv.toString("base64"),
  ct: Buffer.concat([ct, tag]).toString("base64"),
}));
console.log("Zaszyfrowano -> data.enc.json (" + fs.statSync("data.enc.json").size + " B)");
