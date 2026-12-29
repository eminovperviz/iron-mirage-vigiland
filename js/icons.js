// The line drawings of the main menu and of the player's page. They take the colour of the text beside them.
const D = {
  go: '<path d="M6 5l7 7-7 7M13 5l7 7-7 7"/>',
  online: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3.600 6 3.600 9s-.600 6-3.600 9c-3-3-3.600-6-3.600-9s.600-6 3.600-9Z"/>',
  two: '<circle cx="8" cy="8" r="3.500"/><path d="M2 20c0-4 2.500-6.500 6-6.500s6 2.500 6 6.500M15.500 4.800a3.500 3.500 0 0 1 0 6.400M17.500 14c2.700.700 4.500 2.900 4.500 6"/>',
  phone: '<rect x="6.500" y="2.500" width="11" height="19" rx="2.500"/><path d="M10.500 18.500h3"/>',
  custom: '<path d="M14.500 6.500a4.500 4.500 0 0 1 5.800-4.300l-2.900 2.900.6 2.900 2.900.6 2.900-2.900a4.500 4.500 0 0 1-6.200 4.900L8.500 19.700a2.500 2.500 0 0 1-3.600-3.600l9.100-9.100Z" transform="translate(-1.200 .5)"/>',
  skills: '<circle cx="12" cy="12" r="6.500"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5"/>',
  settings: '<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.600"/><circle cx="8" cy="17" r="2.600"/>',
  wheel: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.400"/><path d="M3.300 10.500l6.500.600M20.700 10.500l-6.500.600M12 14.400V21"/>',
  back: '<path d="M15 5l-7 7 7 7"/>', check: '<path d="M5 12.500l4.500 4.500L19 7.500"/>',
  copy: '<rect x="8.500" y="8.500" width="12" height="12" rx="2"/><path d="M15.500 8.500v-3a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h3"/>',
  pc: '<rect x="2.500" y="4" width="19" height="12.500" rx="1.500"/><path d="M8.500 20.500h7M12 16.500v4"/>', tv: '<rect x="2.500" y="6.500" width="19" height="13" rx="1.500"/><path d="M8 2.500l4 4 4-4"/>',
};
export const pic = k => `<svg class="ln" viewBox="0 0 24 24" aria-hidden="true">${D[k]}</svg>`;
