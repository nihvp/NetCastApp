module.exports = {
  root: true,
  extends: '@react-native',
  ignorePatterns: ['webapp/public/vendor/'],
  overrides: [
    {
      // Plain browser script served by the webapp proxy
      files: ['webapp/public/**/*.js'],
      env: { browser: true, es2022: true },
    },
    {
      // Node.js proxy server
      files: ['webapp/server.js'],
      env: { node: true, es2022: true },
      globals: { AbortSignal: 'readonly' },
    },
  ],
};
