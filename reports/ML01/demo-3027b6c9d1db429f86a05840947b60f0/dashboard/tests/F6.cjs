module.exports = async (api) => {
  await require('./F5.cjs')(api);
  await require('./F4.cjs')(api);
  api.ok('C23 同构建 C01–C22 联查及 19 页双尺寸截图');
};
