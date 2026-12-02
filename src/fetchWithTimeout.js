// fetch() in React Native has no default timeout; when the TV is off a request
// can hang until the OS gives up (~75s on iOS). Abort after `timeout` ms instead.
export const fetchWithTimeout = async (url, options = {}, timeout = 5000) => {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timeoutId);
  }
};
