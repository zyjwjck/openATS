// Token 存取封装：统一本地存储键名，读写以对象方法暴露
const TOKEN_KEY = 'fast-token'
const BEARER = 'Bearer '

const tokenVault = {
  read: () => localStorage.getItem(TOKEN_KEY),
  exists: () => Boolean(localStorage.getItem(TOKEN_KEY)),
  write: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  purge: () => localStorage.removeItem(TOKEN_KEY),
}

export {
  BEARER as TokenPrefix,
  tokenVault.read as getToken,
  tokenVault.exists as isLogin,
  tokenVault.write as setToken,
  tokenVault.purge as clearToken,
}