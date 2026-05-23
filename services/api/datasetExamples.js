const fs = require('fs');
const path = require('path');
const { cleanText } = require('./textClean');

const DATA_PATH = path.join(__dirname, '../../data/spam.csv');
const CURATED_PATH = path.join(__dirname, '../../data/curated-examples.json');

const HAM_DOMAINS = [
  'gmail.com',
  'outlook.com',
  'yahoo.com',
  'icloud.com',
  'proton.me',
  'university.edu',
  'company.co.uk',
];

const SPAM_DOMAINS = [
  'free-msg.com',
  'promo-winner.net',
  'prize-alert.biz',
  'txt-reward.co',
  'mob-offers.info',
  'claim-now.ru',
  'urgent-notify.xyz',
];

const HAM_USERS = ['alex.m', 'sam.k', 'maria.l', 'john.doe', 'team.updates', 'mom', 'office'];
const SPAM_USERS = ['winner', 'promo', 'freegift', 'alert', 'prize.claim', 'notify', 'urgent'];

function parseCsvLine(line) {
  const comma = line.indexOf(',');
  if (comma === -1) return null;

  const label = line.slice(0, comma).trim();
  if (label !== 'ham' && label !== 'spam') return null;

  let rest = line.slice(comma + 1);
  let text;

  if (rest.startsWith('"')) {
    let i = 1;
    let buf = '';
    while (i < rest.length) {
      if (rest[i] === '"') {
        if (rest[i + 1] === '"') {
          buf += '"';
          i += 2;
        } else {
          i += 1;
          break;
        }
      } else {
        buf += rest[i];
        i += 1;
      }
    }
    text = buf;
  } else {
    text = rest.split(',')[0];
  }

  text = cleanText(text);
  if (!text) return null;

  return { label, text };
}

function loadFromCsv() {
  const raw = fs.readFileSync(DATA_PATH, 'latin1');
  const ham = [];
  const spam = [];

  for (const line of raw.split('\n')) {
    const row = parseCsvLine(line);
    if (!row) continue;
    if (row.label === 'ham') ham.push(row.text);
    else spam.push(row.text);
  }

  if (!ham.length || !spam.length) {
    throw new Error(`Could not load examples from ${DATA_PATH}`);
  }

  return { ham, spam };
}

function loadMessages() {
  if (fs.existsSync(CURATED_PATH)) {
    const curated = JSON.parse(fs.readFileSync(CURATED_PATH, 'utf8'));
    if (curated.ham?.length && curated.spam?.length) {
      return { ham: curated.ham, spam: curated.spam, source: 'curated' };
    }
  }

  const pools = loadFromCsv();
  pools.source = 'csv';
  return pools;
}

function pick(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

function randomSender(type) {
  const users = type === 'ham' ? HAM_USERS : SPAM_USERS;
  const domains = type === 'ham' ? HAM_DOMAINS : SPAM_DOMAINS;
  return `${pick(users)}@${pick(domains)}`;
}

let cache = null;

function getPool() {
  if (!cache) cache = loadMessages();
  return cache;
}

function getRandomExample(type) {
  if (type !== 'ham' && type !== 'spam') {
    throw new Error('type must be ham or spam');
  }
  const pool = getPool();
  const messages = pool[type];
  return {
    text: pick(messages),
    domain: randomSender(type),
    label: type,
  };
}

function buildWebExamplesCache(countPerType = 120) {
  const pool = getPool();
  const build = (label) => {
    const messages = pool[label];
    const items = [];
    for (let i = 0; i < countPerType; i++) {
      items.push({
        text: pick(messages),
        domain: randomSender(label),
      });
    }
    return items;
  };
  return { ham: build('ham'), spam: build('spam') };
}

module.exports = {
  getRandomExample,
  getPool,
  buildWebExamplesCache,
  randomSender,
  pick,
  cleanText,
};
