'use strict';

const { randomUUID } = require('crypto');

const MESSAGES = [
  'Hey, are we still on for lunch tomorrow at noon?',
  'WINNER!! You have been selected to receive a $900 prize! Call 09061701461 now!',
  'Your package has been delivered. Track your order at example.com',
  'Free entry in 2 a wkly comp to win FA Cup final tkts 21st May 2005',
  'Mom called, she will be home in about 30 minutes',
  'URGENT! Your account has been suspended. Verify now at fake-bank.com',
  'Can you pick up milk on the way home?',
  'Click here to claim your free iPhone!!! Limited time offer',
];

function randomMessage(context, _events, done) {
  context.vars.text =
    MESSAGES[Math.floor(Math.random() * MESSAGES.length)];
  context.vars.requestId = randomUUID();
  context.vars.domain = 'artillery.stress.test';
  return done();
}

function randomLogOffset(context, _events, done) {
  context.vars.requestId = randomUUID();
  return done();
}

module.exports = {
  randomMessage,
  randomLogOffset,
};
