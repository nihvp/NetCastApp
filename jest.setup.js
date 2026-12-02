/* eslint-env jest */

// AsyncStorage v3 ships ESM only and no Jest mock, so provide an in-memory one
jest.mock('@react-native-async-storage/async-storage', () => {
  let store = {};
  return {
    __esModule: true,
    default: {
      getItem: jest.fn(async key => (key in store ? store[key] : null)),
      setItem: jest.fn(async (key, value) => {
        store[key] = String(value);
      }),
      removeItem: jest.fn(async key => {
        delete store[key];
      }),
      clear: jest.fn(async () => {
        store = {};
      }),
    },
  };
});

jest.mock('react-native-haptic-feedback', () => ({
  __esModule: true,
  default: { trigger: jest.fn() },
}));

// lucide-react-native ships .mjs files that the RN Jest preset doesn't transform;
// icons aren't under test, so render them as nothing
jest.mock('lucide-react-native', () => new Proxy({ __esModule: true }, {
  get: (target, prop) => (prop in target ? target[prop] : () => null),
}));
