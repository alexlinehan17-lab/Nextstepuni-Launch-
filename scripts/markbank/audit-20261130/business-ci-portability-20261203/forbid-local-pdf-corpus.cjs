const fs = require('node:fs');
const moduleApi = require('node:module');
const original = fs.readFileSync;
fs.readFileSync = function (path, ...args) {
  if (/paper-trail-corpus|\.pdf$/i.test(String(path))) {
    throw new Error('PORTABILITY_CHECK_FORBIDS_LOCAL_CORPUS: ' + path);
  }
  return original.call(this, path, ...args);
};
moduleApi.syncBuiltinESMExports();
