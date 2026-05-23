/** Normalize SMS text from the Kaggle CSV (encoding + broken rows). */

function cleanText(text) {
  if (!text || typeof text !== 'string') return null;

  let s = text.replace(/\x00/g, '');
  const replacements = {
    'å£': '£',
    'Ã‚Â£': '£',
    'Ã£': '£',
    'â‚¬': '€',
  };
  for (const [old, val] of Object.entries(replacements)) {
    s = s.split(old).join(val);
  }

  s = s.replace(/\\/g, '');
  s = s.replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g, '');
  s = s.replace(/\s+/g, ' ').trim();

  if (s.length < 20 || s.length > 280) return null;
  if (s.startsWith('0A$')) return null;
  if ((s.match(/"/g) || []).length > 2) return null;
  if (/[^\x20-\x7E£€]/.test(s)) return null;

  return s;
}

module.exports = { cleanText };
