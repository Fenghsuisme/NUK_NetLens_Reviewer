const http = require('http');
const url = require('url');
const util = require('util');

function route(req, res) {

  const { pathname, query } = url.parse(req.url, true);

  const ids = util.isArray(query.id) ? query.id : [query.id];
  res.setHeader('Content-Type', 'application/json');
  res.end(JSON.stringify({ pathname, ids }));
}

function logHeaders(res) {

  return Object.keys(res._headers);
}

function isName(v) {

  return util.isString(v) && v.length > 0;
}

http.createServer(route).listen(3000);
module.exports = { route, logHeaders, isName };
