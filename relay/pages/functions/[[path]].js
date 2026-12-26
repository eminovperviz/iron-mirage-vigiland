// Hands everything on to the Worker next door (../../worker.js), so both addresses lead to the same rooms.
export const onRequest = c => c.env.RELAY.fetch(c.request);
