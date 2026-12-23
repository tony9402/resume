// Both editions use the same section IDs. Preserve the case being read,
// including when the reader scrolled past the last link they followed.
const languageSwitch = document.querySelector('.language-switch');
const languageButton = languageSwitch.querySelector('summary');
const alternate = languageSwitch.querySelector('a:not([aria-current])');

function updateLanguageLink() {
  const sheets = document.querySelectorAll('main .sheet[id]');
  if (!sheets.length) {
    alternate.hash = location.hash;
    return;
  }
  const readingLine = document.querySelector('.bar').getBoundingClientRect().bottom + 80;
  let section = sheets[0];
  for (const sheet of sheets) {
    if (sheet.getBoundingClientRect().top > readingLine) break;
    section = sheet;
  }
  alternate.hash = section.id === 'overview' ? '' : section.id;
}

languageSwitch.addEventListener('toggle', () => {
  if (languageSwitch.open) updateLanguageLink();
});
alternate.addEventListener('click', updateLanguageLink);
languageSwitch.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    languageSwitch.open = false;
    languageButton.focus();
  }
});
document.addEventListener('click', event => {
  if (!languageSwitch.contains(event.target)) languageSwitch.open = false;
});
languageSwitch.addEventListener('focusout', event => {
  if (event.relatedTarget && !languageSwitch.contains(event.relatedTarget)) languageSwitch.open = false;
});
