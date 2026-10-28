#!/usr/bin/env node
/**
 * Pair a WhatsApp account (Baileys) with an 8-character pairing code instead of a QR.
 * The QR rotates every ~20s and invalidates the previous one; the code stays valid for minutes.
 *
 * Placement: copy into <hermes-tree>/scripts/whatsapp-bridge/ so that the baileys import resolves
 * from that directory's node_modules, then run it from there.
 *
 * Usage: node whatsapp_pair_code.mjs <phone-digits> <session-dir>
 * Prints JSON lines, e.g. {"event":"pairing_code","code":"ABCD1234"}.
 * Leave the process running until connection opens (then it exits on its own).
 *
 * Launch it DETACHED (PowerShell Start-Process, output redirected to a file) and never kill or
 * restart it while the user is typing the code: a socket that dies mid-handshake makes WhatsApp
 * answer 401 Logged out, and the creds.json it already wrote (registered: true) is dead. Recovery
 * is wiping the session dir and pairing again with a fresh code.
 */
import { makeWASocket, useMultiFileAuthState, fetchLatestBaileysVersion, Browsers } from '@whiskeysockets/baileys';
import { Boom } from '@hapi/boom';
import pino from 'pino';

const phone = String(process.argv[2] || '').replace(/\D/g, '');
const sessionDir = process.argv[3];
if (!phone || !sessionDir) {
  console.error('usage: node whatsapp_pair_code.mjs <phone-digits> <session-dir>');
  process.exit(2);
}

const { state, saveCreds } = await useMultiFileAuthState(sessionDir);
if (state.creds.registered) {
  console.log(JSON.stringify({ event: 'already_registered' }));
  process.exit(0);
}
const { version } = await fetchLatestBaileysVersion();

const sock = makeWASocket({
  ...(version ? { version } : {}),
  auth: state,
  printQRInTerminal: false,
  logger: pino({ level: 'silent' }),
  browser: Browsers.ubuntu('Chrome'),
  syncFullHistory: false,
  markOnlineOnConnect: false,
  getMessage: async () => ({ conversation: '' }),
});

sock.ev.on('creds.update', saveCreds);

sock.ev.on('connection.update', (update) => {
  const { connection, lastDisconnect, qr } = update;
  if (qr) console.log(JSON.stringify({ event: 'qr_pending' }));
  if (connection === 'open') {
    console.log(JSON.stringify({ event: 'connected', user: sock.user?.id || null }));
    setTimeout(() => process.exit(0), 2500);
  } else if (connection === 'close') {
    const reason = new Boom(lastDisconnect?.error)?.output?.statusCode;
    console.log(JSON.stringify({ event: 'closed', reason: reason ?? null }));
    if (reason === 401 || reason === 403) process.exit(1);
  }
});

// Let the socket reach the registration RPC before asking for a code.
await new Promise((r) => setTimeout(r, 3000));
try {
  const code = await sock.requestPairingCode(phone);
  console.log(JSON.stringify({ event: 'pairing_code', code }));
} catch (err) {
  console.log(JSON.stringify({ event: 'error', error: err?.message || String(err) }));
  process.exit(1);
}
