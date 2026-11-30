import http from 'k6/http';
import { check } from 'k6';

function positiveInteger(name, fallback) {
  const value = Number(__ENV[name] ?? fallback);
  if (!Number.isSafeInteger(value) || value <= 0) {
    throw new Error(`${name} must be a positive integer`);
  }
  return value;
}

const baseUrl = (__ENV.BASE_URL || '').trim().replace(/\/+$/, '');
if (!/^https?:\/\/[^/\s?#]+$/i.test(baseUrl)) {
  throw new Error('BASE_URL must be an HTTP(S) origin, without an endpoint path');
}

const rate = positiveInteger('RATE', 30);
const preAllocatedVUs = positiveInteger('PRE_ALLOCATED_VUS', 100);
const maxVUs = positiveInteger('MAX_VUS', 300);
if (maxVUs < preAllocatedVUs) {
  throw new Error('MAX_VUS must be at least PRE_ALLOCATED_VUS');
}

export const options = {
  scenarios: {
    product_get: {
      executor: 'constant-arrival-rate',
      rate,
      timeUnit: '1s',
      duration: __ENV.DURATION || '2m',
      preAllocatedVUs,
      maxVUs,
    },
  },
};

export default function () {
  const response = http.get(`${baseUrl}/productapi/products`);

  check(response, {
    'HTTP status is 200': (r) => r.status === 200,
  });
}
