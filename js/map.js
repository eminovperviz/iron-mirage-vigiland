// Which arena this is: picked once, before anything of it is built. Another arena means a new page. What an arena brings along is listed at the end of its file.
import boneyard from './maps/boneyard.js';

export let map = boneyard;
export async function pick(id) { if (id === 'whiteout') map = (await import('./maps/whiteout.js')).default; }
