import awesomeLint from 'awesome-lint/index.js';
import defaults from 'awesome-lint/config.js';

// The weekly tables precede Contents and repeat links from the ranked lists.
// GitHub supplies names and descriptions verbatim, including bracketed text.
const exceptions = new Set([
  'awesome-toc', 'table-pipe-alignment', 'double-link',
  'awesome-list-item', 'awesome-spell-check', 'no-undefined-references',
  'awesome-github', 'awesome-badge', // Repository settings and branding
]);

const config = defaults.filter(entry =>
  !Array.isArray(entry) || !exceptions.has(entry[0].name.replace(/^remark-lint:/, ''))
);
await awesomeLint.report({filename: 'README.md', config});
