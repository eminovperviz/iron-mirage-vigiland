// What the big screen (net.js) and a phone (pad.js) have to agree on.
export const ROOM = 'iron-mirage-', ABC = 'CDFHJKMNPQRTVWXY34679', PROTO = 1; // a room is this and six signs of these: no look-alikes and no vowels, so no words either
export const ICE = { iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }] }; // they tell a device its public address; the relays that PeerJS names by itself no longer exist
// Our own small server (relay/worker.js), for a Wi-Fi that keeps the two apart and for a TV without WebRTC. It is slower than the straight way, so it is taken only when that one is
// closed. Without an address the game does without it. The server hands out the game as well, so it is where the page came from; GitHub Pages and the apps have none of their own.
export const RELAY = /^http/.test(location.origin) && !location.hostname.endsWith('.github.io') ? location.origin.replace('http', 'ws') : 'wss://iron-mirage-relay.eminovperviz-903.workers.dev';
