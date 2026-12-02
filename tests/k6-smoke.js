import workload, { options as workloadOptions } from '../experiments/k6/product-get.js';

// Apply pass/fail criteria only to the local smoke test.
export const options = {
  ...workloadOptions,
  thresholds: {
    checks: ['rate==1'],
    http_req_failed: ['rate==0'],
    http_reqs: ['count>0'],
  },
};

export default workload;
