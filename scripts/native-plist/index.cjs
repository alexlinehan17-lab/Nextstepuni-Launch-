// native-run 2 reads iOS pair records as Node Buffers (including .toString()
// for embedded XML). Preserve that API when using the updated plist parser.
const { parse, build } = require('plist-parser');

exports.build = build;
exports.parse = (input) =>
  parse(input, { bigint: false, operations: { createData: (bytes) => Buffer.from(bytes) } });
